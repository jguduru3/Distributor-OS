package com.distributoros.infrastructure.whatsapp;

import com.distributoros.application.inbox.InboxService;
import com.distributoros.application.port.BlobStorage;
import com.distributoros.application.port.WhatsAppClient;
import com.distributoros.infrastructure.media.MediaReader;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.UUID;
import java.util.concurrent.Executor;

/**
 * Inbound WhatsApp queue. The webhook only verifies the signature and stores the raw payload ({@link #accept}),
 * so Meta gets its 200 in milliseconds and never times out or drops a message because Azure AI or a media
 * download was slow. Processing (media download, transcription, photo reading, draft order) happens here,
 * right away on the integration executor, with retries and backoff from {@link #drain()}.
 * Reprocessing is safe: messages are de-duplicated by WhatsApp message id in {@link InboxService#receive}.
 */
@Component
public class WhatsAppInboundProcessor {
    private static final Logger log = LoggerFactory.getLogger(WhatsAppInboundProcessor.class);
    static final int MAX_ATTEMPTS = 6;

    private final JdbcClient db;
    private final ObjectMapper json;
    private final InboxService inbox;
    private final WhatsAppClient wa;
    private final BlobStorage blobs;
    private final MediaReader reader;
    private final Executor executor;

    public WhatsAppInboundProcessor(JdbcClient db, ObjectMapper json, InboxService inbox, WhatsAppClient wa, BlobStorage blobs,
                                    MediaReader reader, @Qualifier("integrationExecutor") Executor executor) {
        this.db = db; this.json = json; this.inbox = inbox; this.wa = wa; this.blobs = blobs; this.reader = reader;
        this.executor = executor;
    }

    /** Stores a verified payload (autocommit) and schedules processing. Throws if it could not be stored. */
    public long accept(String payload) {
        long id = db.sql("INSERT INTO wa_inbound (payload) VALUES (:p) RETURNING id").param("p", payload)
                .query(Long.class).single();
        executor.execute(() -> process(id));
        return id;
    }

    /** Claims and processes one stored payload. Only one replica's claim wins. */
    public void process(long id) {
        var claimed = db.sql("""
                UPDATE wa_inbound SET status = 'PROCESSING', attempts = attempts + 1, locked_until = now() + interval '5 minutes'
                WHERE id = :id AND status = 'PENDING' AND next_attempt_at <= now()
                RETURNING payload, attempts
                """).param("id", id).query().listOfRows();
        if (claimed.isEmpty()) return;
        int attempts = ((Number) claimed.get(0).get("attempts")).intValue();
        try {
            handle(json.readTree((String) claimed.get(0).get("payload")));
            db.sql("UPDATE wa_inbound SET status = 'DONE', processed_at = now(), locked_until = NULL, last_error = NULL WHERE id = :id")
                    .param("id", id).update();
        } catch (Exception e) {
            String msg = e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
            boolean last = attempts >= MAX_ATTEMPTS;
            db.sql("""
                    UPDATE wa_inbound SET status = :s, locked_until = NULL, last_error = :e,
                           next_attempt_at = now() + make_interval(secs => :delay)
                    WHERE id = :id
                    """).param("s", last ? "FAILED" : "PENDING").param("e", msg.length() > 500 ? msg.substring(0, 500) : msg)
                    .param("delay", Math.min(30L << Math.min(attempts - 1, 6), 1800L)).param("id", id).update();
            if (last) log.error("WhatsApp webhook payload {} failed permanently after {} attempts", id, attempts, e);
            else log.warn("WhatsApp webhook payload {} failed (attempt {}), will retry: {}", id, attempts, msg);
        }
    }

    private void handle(JsonNode root) {
        for (JsonNode entry : root.path("entry")) {
            for (JsonNode change : entry.path("changes")) {
                JsonNode value = change.path("value");
                String phoneId = value.path("metadata").path("phone_number_id").asText("");
                Long tenantId = db.sql("SELECT id FROM tenants WHERE wa_phone_number_id = :p").param("p", phoneId)
                        .query(Long.class).optional().orElse(null);
                if (tenantId == null) {
                    log.warn("Webhook for unknown phone_number_id {}", phoneId);
                    continue;
                }
                for (JsonNode m : value.path("messages")) {
                    try {
                        handleMessage(tenantId, m);
                    } catch (com.distributoros.application.shared.ApiException e) {
                        // invalid input (e.g. a malformed phone) will never succeed: skip it, keep the rest of the payload
                        log.warn("Skipped WhatsApp message {}: {}", m.path("id").asText(""), e.getMessage());
                    }
                }
            }
        }
    }

    private void handleMessage(long tenantId, JsonNode m) {
        String type = m.path("type").asText("");
        String from = m.path("from").asText("");
        String id = m.path("id").asText(null);
        String text;
        String kind = "TEXT";
        String blob = null;
        String mediaText = null;
        switch (type) {
            case "text" -> text = m.path("text").path("body").asText("");
            case "audio" -> {
                kind = "VOICE";
                Saved s = saveMedia(tenantId, m.path("audio").path("id").asText(null), "ogg");
                blob = s == null ? null : s.path();
                mediaText = s == null ? null : safely(() -> reader.transcribe(s.data()));
                text = InboxService.mediaBody("VOICE", mediaText, null);
            }
            case "image" -> {
                kind = "IMAGE";
                String caption = m.path("image").path("caption").asText("");
                Saved s = saveMedia(tenantId, m.path("image").path("id").asText(null), "jpg");
                blob = s == null ? null : s.path();
                mediaText = s == null ? null : safely(() -> reader.readImage(s.data()));
                text = InboxService.mediaBody("IMAGE", mediaText, caption);
            }
            default -> { return; }
        }
        inbox.receive(tenantId, new InboxService.Inbound(id, from, text, kind, blob, mediaText));
    }

    record Saved(String path, byte[] data) {}

    /** Media that cannot be fetched is still recorded as a message (staff can ask the customer to resend). */
    private Saved saveMedia(long tenantId, String mediaId, String ext) {
        if (mediaId == null) return null;
        try {
            byte[] data = wa.downloadMedia(mediaId);
            if (data == null) return null;
            String path = "tenants/" + tenantId + "/media/" + UUID.randomUUID() + "." + ext;
            blobs.put(path, data, "ogg".equals(ext) ? "audio/ogg" : "image/jpeg");
            return new Saved(path, data);
        } catch (Exception e) {
            log.warn("Could not store media {}", mediaId, e);
            return null;
        }
    }

    private static String safely(java.util.function.Supplier<String> f) {
        try {
            return f.get();
        } catch (Exception e) {
            log.warn("Media reading failed: {}", e.getMessage());
            return null;
        }
    }

    /** Retries failed payloads and reclaims ones whose worker stopped mid-way. */
    @Scheduled(fixedDelayString = "PT10S", initialDelayString = "PT15S")
    public void drain() {
        int reclaimed = db.sql("UPDATE wa_inbound SET status = 'PENDING' WHERE status = 'PROCESSING' AND locked_until < now()").update();
        if (reclaimed > 0) log.warn("Reclaimed {} webhook payloads from a stopped worker", reclaimed);
        db.sql("SELECT id FROM wa_inbound WHERE status = 'PENDING' AND next_attempt_at <= now() ORDER BY id LIMIT 100")
                .query(Long.class).list().forEach(this::process);
    }

    /** Raw payloads hold customer phone numbers and message text: keep processed ones 30 days. */
    @Scheduled(cron = "0 15 3 * * *")
    public void purge() {
        db.sql("DELETE FROM wa_inbound WHERE status = 'DONE' AND received_at < now() - interval '30 days'").update();
    }

}

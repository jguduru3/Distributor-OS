package com.distributoros.application.messaging;

import com.distributoros.application.config.AppProperties;
import com.distributoros.application.port.OutboundMessage;
import com.distributoros.application.port.WhatsAppClient;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.MDC;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.context.event.EventListener;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionPhase;
import org.springframework.transaction.event.TransactionalEventListener;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.Executor;

/**
 * Transactional outbox for WhatsApp sends.
 * <ol>
 *   <li>An {@link OutboundMessage} published inside a business transaction is written to {@code wa_outbox} in that
 *       same transaction, so the send is recorded if and only if the business change commits.</li>
 *   <li>After commit the row is sent right away on the integration executor (the request does not wait for Meta).</li>
 *   <li>Failures are retried with exponential backoff by {@link #drain()}; a crashed send is reclaimed when its
 *       claim expires. Delivery is at-least-once: a crash between Meta accepting and the row being marked can
 *       resend one message.</li>
 * </ol>
 */
@Component
public class OutboundMessageSender {
    private static final Logger log = LoggerFactory.getLogger(OutboundMessageSender.class);
    static final int MAX_ATTEMPTS = 8;
    private static final TypeReference<List<String>> STRINGS = new TypeReference<>() {};

    /** Published once the outbox row is written; handled after commit. */
    public record Queued(long outboxId) {}

    private final WhatsAppClient client;
    private final JdbcClient db;
    private final ObjectMapper json;
    private final ApplicationEventPublisher events;
    private final Executor executor;
    private final String lang;

    public OutboundMessageSender(WhatsAppClient client, JdbcClient db, AppProperties props, ObjectMapper json,
                                 ApplicationEventPublisher events, @Qualifier("integrationExecutor") Executor executor) {
        this.client = client; this.db = db; this.json = json; this.events = events; this.executor = executor;
        String l = props.whatsapp().templateLanguage();
        this.lang = l == null || l.isBlank() ? "en" : l;
    }

    /** Runs synchronously inside the publisher's transaction. */
    @EventListener
    public void enqueue(OutboundMessage m) {
        String params;
        try {
            params = m.templateParams() == null ? null : json.writeValueAsString(m.templateParams());
        } catch (Exception e) {
            throw new IllegalArgumentException("Template parameters are not serialisable", e);
        }
        long id = db.sql("""
                INSERT INTO wa_outbox (tenant_id, message_id, to_phone, body, template, template_params)
                VALUES (:t, :m, :p, :b, :tpl, :params) RETURNING id
                """).param("t", m.tenantId()).param("m", m.messageId() > 0 ? m.messageId() : null)
                .param("p", m.toPhone()).param("b", m.body()).param("tpl", m.template()).param("params", params)
                .query(Long.class).single();
        events.publishEvent(new Queued(id));
    }

    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT, fallbackExecution = true)
    public void afterCommit(Queued q) {
        executor.execute(() -> dispatch(q.outboxId()));
    }

    /** Claims one due row and sends it. Safe to call concurrently from any replica: only one claim wins. */
    public void dispatch(long outboxId) {
        var claimed = db.sql("""
                UPDATE wa_outbox SET status = 'SENDING', attempts = attempts + 1, locked_until = now() + interval '2 minutes'
                WHERE id = :id AND status = 'PENDING' AND next_attempt_at <= now()
                RETURNING tenant_id, message_id, to_phone, body, template, template_params, attempts
                """).param("id", outboxId).query().listOfRows();
        if (claimed.isEmpty()) return;
        var r = claimed.get(0);
        long tenantId = ((Number) r.get("tenant_id")).longValue();
        int attempts = ((Number) r.get("attempts")).intValue();
        MDC.put("tid", Long.toString(tenantId));
        try {
            String phoneId = db.sql("SELECT wa_phone_number_id FROM tenants WHERE id = :t")
                    .param("t", tenantId).query(String.class).optional().orElse(null);
            if (phoneId == null || phoneId.isBlank()) {
                finish(outboxId, "SKIPPED", null, "Business has no WhatsApp number configured");
                return;
            }
            String template = (String) r.get("template");
            String waId = template != null
                    ? client.sendTemplate(phoneId, (String) r.get("to_phone"), template, lang,
                        r.get("template_params") == null ? List.of() : json.readValue((String) r.get("template_params"), STRINGS))
                    : client.sendText(phoneId, (String) r.get("to_phone"), (String) r.get("body"));
            finish(outboxId, "SENT", waId, null);
            if (waId != null && r.get("message_id") != null) {
                db.sql("UPDATE messages SET wa_message_id = :w WHERE id = :id AND wa_message_id IS NULL")
                        .param("w", waId).param("id", r.get("message_id")).update();
            }
        } catch (Exception e) {
            String msg = e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
            boolean last = attempts >= MAX_ATTEMPTS;
            db.sql("""
                    UPDATE wa_outbox SET status = :s, locked_until = NULL, last_error = :e,
                           next_attempt_at = now() + make_interval(secs => :delay)
                    WHERE id = :id
                    """).param("s", last ? "FAILED" : "PENDING").param("e", msg.length() > 500 ? msg.substring(0, 500) : msg)
                    .param("delay", backoff(attempts).toSeconds()).param("id", outboxId).update();
            if (last) log.error("WhatsApp send {} failed permanently after {} attempts: {}", outboxId, attempts, msg);
            else log.warn("WhatsApp send {} failed (attempt {}), will retry: {}", outboxId, attempts, msg);
        } finally {
            MDC.remove("tid");
        }
    }

    private void finish(long id, String status, String waId, String note) {
        db.sql("""
                UPDATE wa_outbox SET status = :s, wa_message_id = :w, last_error = :n, locked_until = NULL,
                       sent_at = CASE WHEN :s = 'SENT' THEN now() END
                WHERE id = :id
                """).param("s", status).param("w", waId).param("n", note).param("id", id).update();
    }

    /** 30 s, 1 min, 2 min ... capped at 1 hour. */
    static Duration backoff(int attempts) {
        long secs = 30L << Math.min(Math.max(attempts - 1, 0), 7);
        return Duration.ofSeconds(Math.min(secs, 3600));
    }

    /** Puts a failed or skipped send of this business back in the queue and sends it now. */
    public boolean retry(long tenantId, long outboxId) {
        int n = db.sql("""
                UPDATE wa_outbox SET status = 'PENDING', attempts = 0, next_attempt_at = now(), last_error = NULL
                WHERE id = :id AND tenant_id = :t AND status IN ('FAILED','SKIPPED','PENDING')
                """).param("id", outboxId).param("t", tenantId).update();
        if (n == 0) return false;
        executor.execute(() -> dispatch(outboxId));
        return true;
    }

    /** Retries due sends and reclaims sends whose worker died mid-call. */
    @Scheduled(fixedDelayString = "PT15S", initialDelayString = "PT20S")
    public void drain() {
        int reclaimed = db.sql("UPDATE wa_outbox SET status = 'PENDING' WHERE status = 'SENDING' AND locked_until < now()").update();
        if (reclaimed > 0) log.warn("Reclaimed {} WhatsApp sends from a stopped worker", reclaimed);
        db.sql("SELECT id FROM wa_outbox WHERE status = 'PENDING' AND next_attempt_at <= now() ORDER BY id LIMIT 100")
                .query(Long.class).list().forEach(this::dispatch);
    }

    /** Sent rows are kept 90 days for support, then removed. */
    @Scheduled(cron = "0 30 3 * * *")
    public void purge() {
        db.sql("DELETE FROM wa_outbox WHERE status IN ('SENT','SKIPPED') AND created_at < now() - interval '90 days'").update();
    }
}

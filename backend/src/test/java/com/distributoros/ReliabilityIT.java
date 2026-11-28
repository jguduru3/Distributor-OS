package com.distributoros;

import com.distributoros.application.messaging.OutboundMessageSender;
import com.distributoros.application.port.TallyClient;
import com.distributoros.application.port.WhatsAppClient;
import com.distributoros.application.tally.TallySyncService;
import com.distributoros.infrastructure.whatsapp.WhatsAppInboundProcessor;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.SpyBean;
import org.springframework.http.*;
import org.springframework.jdbc.core.simple.JdbcClient;

import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.CompletableFuture;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.*;

/** Durable queues around WhatsApp and Tally: nothing is lost when a provider is down or a worker dies. */
class ReliabilityIT extends IntegrationTestBase {
    @SpyBean WhatsAppClient wa;
    @SpyBean TallyClient tally;
    @Autowired JdbcClient db;
    @Autowired OutboundMessageSender sender;
    @Autowired WhatsAppInboundProcessor inbound;
    @Autowired TallySyncService tallySync;

    private long conversationWithMessage() {
        var c = newCustomer("A", 100000);
        String phone = (String) c.get("phone");
        post(owner, "/api/inbox/simulate", Map.of("phone", phone, "text", "16A MCB 2 pcs"));
        return conversationFor(phone);
    }

    private Map<String, Object> outboxFor(long messageId) {
        return db.sql("SELECT status, attempts, last_error, wa_message_id FROM wa_outbox WHERE message_id = :m")
                .param("m", messageId).query().singleRow();
    }

    private long lastOutgoingMessage(long conv) {
        return db.sql("SELECT max(id) FROM messages WHERE conversation_id = :c AND direction = 'OUT'").param("c", conv)
                .query(Long.class).single();
    }

    @Test
    void whatsAppSendIsRetriedAfterAnOutage() {
        doThrow(new IllegalStateException("Meta is down")).doCallRealMethod().when(wa).sendText(anyString(), anyString(), anyString());
        long conv = conversationWithMessage();

        // the reply is saved and the request succeeds even though WhatsApp fails
        assertThat(post(owner, "/api/inbox/" + conv + "/reply", Map.of("body", "Checking stock")).getStatusCode()).isEqualTo(HttpStatus.OK);
        long msg = lastOutgoingMessage(conv);
        var failed = eventually(() -> "Meta is down".equals(outboxFor(msg).get("last_error")) ? outboxFor(msg) : null);
        assertThat(failed.get("status")).isEqualTo("PENDING");
        assertThat(failed.get("attempts")).isEqualTo(1);

        // backoff elapses, the worker retries and the message goes out once
        db.sql("UPDATE wa_outbox SET next_attempt_at = now() WHERE message_id = :m").param("m", msg).update();
        sender.drain();
        var sent = outboxFor(msg);
        assertThat(sent.get("status")).isEqualTo("SENT");
        assertThat(sent.get("wa_message_id")).isNotNull();
        assertThat(db.sql("SELECT wa_message_id FROM messages WHERE id = :m").param("m", msg).query(String.class).single())
                .isEqualTo(sent.get("wa_message_id"));
        verify(wa, times(2)).sendText(anyString(), anyString(), eq("Checking stock"));
    }

    @Test
    void aClaimedSendCannotBeSentTwice() {
        long conv = conversationWithMessage();
        post(owner, "/api/inbox/" + conv + "/reply", Map.of("body", "Only once please"));
        long msg = lastOutgoingMessage(conv);
        eventually(() -> "SENT".equals(outboxFor(msg).get("status")));
        long id = db.sql("SELECT id FROM wa_outbox WHERE message_id = :m").param("m", msg).query(Long.class).single();
        sender.dispatch(id); // a late duplicate dispatch (other replica, worker) finds nothing to claim
        verify(wa, times(1)).sendText(anyString(), anyString(), eq("Only once please"));
    }

    @Test
    void webhookPayloadIsStoredThenRetriedAndRecovered() throws Exception {
        // a payload that cannot be processed is acknowledged, kept, and scheduled for retry
        byte[] bad = "{not json".getBytes(StandardCharsets.UTF_8);
        assertThat(sendWebhook(bad).getStatusCode()).isEqualTo(HttpStatus.OK);
        var row = eventually(() -> db.sql("SELECT status, attempts FROM wa_inbound WHERE payload = '{not json'")
                .query().listOfRows().stream().filter(r -> ((Number) r.get("attempts")).intValue() == 1).findFirst().orElse(null));
        assertThat(row.get("status")).isEqualTo("PENDING");

        // a worker that died mid-processing: its lease expires and the payload is processed
        String phone = newPhone();
        String json = """
                {"entry":[{"changes":[{"value":{"metadata":{"phone_number_id":"demo-phone-id"},
                 "messages":[{"from":"%s","id":"wamid.r%s","type":"text","text":{"body":"2.5 wire 1 coil"}}]}}]}]}
                """.formatted(phone, phone);
        long id = db.sql("""
                INSERT INTO wa_inbound (payload, status, attempts, locked_until) VALUES (:p, 'PROCESSING', 1, now() - interval '1 minute')
                RETURNING id
                """).param("p", json).query(Long.class).single();
        inbound.drain();
        assertThat(db.sql("SELECT status FROM wa_inbound WHERE id = :id").param("id", id).query(String.class).single()).isEqualTo("DONE");
        assertThat(conversationFor(phone)).isPositive();
    }

    private ResponseEntity<String> sendWebhook(byte[] body) throws Exception {
        HttpHeaders h = new HttpHeaders();
        h.setContentType(MediaType.APPLICATION_JSON);
        h.set("X-Hub-Signature-256", WebhookIT.sign(body));
        return rest.exchange("/api/webhooks/whatsapp", HttpMethod.POST, new HttpEntity<>(body, h), String.class);
    }

    @Test
    void tallyVouchersArePostedOnceWithoutHoldingLocks() throws Exception {
        String email = "tally" + newPhone() + "@new.example";
        rest.postForEntity("/api/signup", Map.of("businessName", "Queue Traders", "ownerName", "Q", "email", email,
                "password", "Start@2026"), Map.class);
        long t = db.sql("SELECT tenant_id FROM users WHERE email = :e").param("e", email).query(Long.class).single();
        for (int i = 0; i < 30; i++) {
            db.sql("""
                    INSERT INTO tally_outbox (tenant_id, voucher_type, ref, party, amount, payload)
                    VALUES (:t, 'RECEIPT', :r, 'Party', 100, '<ENVELOPE/>')
                    """).param("t", t).param("r", "RC-" + i).update();
        }
        // slow Tally: each post takes a while, two syncs race for the same queue
        doAnswer(inv -> { Thread.sleep(20); return inv.callRealMethod(); }).when(tally).post(any(), anyString(), anyString());
        var a = CompletableFuture.supplyAsync(() -> tallySync.sync(t, null));
        var b = CompletableFuture.supplyAsync(() -> tallySync.sync(t, null));
        int posted = a.get().posted() + b.get().posted();
        assertThat(posted).isEqualTo(30);
        verify(tally, times(30)).post(any(), anyString(), anyString());
        assertThat(db.sql("SELECT count(*) FROM tally_outbox WHERE tenant_id = :t AND status = 'POSTED'").param("t", t)
                .query(Integer.class).single()).isEqualTo(30);

        // a voucher whose worker died while posting goes back to the queue when its lease expires
        db.sql("""
                INSERT INTO tally_outbox (tenant_id, voucher_type, ref, party, amount, payload, status, locked_until)
                VALUES (:t, 'RECEIPT', 'RC-stuck', 'Party', 100, '<ENVELOPE/>', 'POSTING', now() - interval '1 minute')
                """).param("t", t).update();
        tallySync.scheduled();
        assertThat(db.sql("SELECT status FROM tally_outbox WHERE tenant_id = :t AND ref = 'RC-stuck'").param("t", t)
                .query(String.class).single()).isEqualTo("PENDING");
    }
}

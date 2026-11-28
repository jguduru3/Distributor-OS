package com.distributoros.web.inbox;

import com.distributoros.application.messaging.OutboundMessageSender;
import com.distributoros.application.shared.ApiException;
import com.distributoros.application.shared.AuthUser;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.LinkedHashMap;
import java.util.Map;

/** Outgoing WhatsApp delivery for this business: what is waiting, what failed, and a way to try again. */
@RestController
@RequestMapping("/api/whatsapp/outbox")
@PreAuthorize("hasAnyRole('OWNER','ACCOUNTANT')")
public class DeliveryController {
    private final JdbcClient db;
    private final OutboundMessageSender sender;

    public DeliveryController(JdbcClient db, OutboundMessageSender sender) { this.db = db; this.sender = sender; }

    @GetMapping
    public Map<String, Object> status(@AuthenticationPrincipal AuthUser u) {
        Map<String, Object> counts = new LinkedHashMap<>();
        db.sql("""
                SELECT status, count(*) AS n FROM wa_outbox
                WHERE tenant_id = :t AND (status IN ('PENDING','SENDING','FAILED') OR created_at > now() - interval '7 days')
                GROUP BY status
                """).param("t", u.tenantId()).query().listOfRows()
                .forEach(r -> counts.put((String) r.get("status"), ((Number) r.get("n")).longValue()));
        var problems = db.sql("""
                SELECT o.id, o.to_phone AS "toPhone", left(o.body, 160) AS preview, o.status, o.attempts,
                       o.last_error AS "lastError", o.created_at AS "createdAt", o.next_attempt_at AS "nextAttemptAt",
                       c.name AS customer
                FROM wa_outbox o
                LEFT JOIN messages m ON m.id = o.message_id
                LEFT JOIN conversations cv ON cv.id = m.conversation_id
                LEFT JOIN customers c ON c.id = cv.customer_id
                WHERE o.tenant_id = :t AND (o.status IN ('FAILED','SKIPPED') OR (o.status = 'PENDING' AND o.attempts > 0))
                  AND o.created_at > now() - interval '30 days'
                ORDER BY o.id DESC LIMIT 50
                """).param("t", u.tenantId()).query().listOfRows();
        return Map.of("counts", counts, "problems", problems);
    }

    @PostMapping("/{id}/retry")
    public Map<String, Object> retry(@AuthenticationPrincipal AuthUser u, @PathVariable long id) {
        if (!sender.retry(u.tenantId(), id)) throw ApiException.notFound("Failed message");
        return Map.of("ok", true);
    }
}

package com.distributoros.application.tally;

import com.distributoros.application.config.AppProperties;
import com.distributoros.application.port.TallyClient;
import com.distributoros.application.shared.Activity;
import com.distributoros.application.shared.DocNumbers;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.util.Map;

/**
 * Posts queued vouchers to Tally without holding a database transaction or row lock during the HTTP calls
 * (each can take up to 30 s). A batch is claimed in one statement (PENDING -> POSTING with a lease), posted,
 * and each result recorded on its own. A manual sync, the scheduled worker and other replicas never claim the
 * same voucher; a claim left by a crashed worker expires and the voucher is retried.
 */
@Service
public class TallySyncService {
    private static final Logger log = LoggerFactory.getLogger(TallySyncService.class);
    static final int BATCH = 50;

    private final JdbcClient db;
    private final TallyClient tally;
    private final DocNumbers numbers;
    private final Activity activity;
    private final AppProperties props;
    private final TallyAccess access;
    private final TallySettings settings;

    public TallySyncService(JdbcClient db, TallyClient tally, DocNumbers numbers, Activity activity, AppProperties props,
                            TallyAccess access, TallySettings settings) {
        this.db = db; this.tally = tally; this.numbers = numbers; this.activity = activity; this.props = props;
        this.access = access; this.settings = settings;
    }

    public record Result(int posted, int failed) {}

    public Result sync(long tenantId, Long userId) {
        access.require(tenantId);
        // lease covers the worst case of BATCH posts at the client's 30 s read timeout, plus margin
        var batch = db.sql("""
                UPDATE tally_outbox SET status = 'POSTING', locked_until = now() + interval '30 minutes'
                WHERE id IN (SELECT id FROM tally_outbox WHERE tenant_id = :t AND status = 'PENDING'
                             ORDER BY id LIMIT :n FOR UPDATE SKIP LOCKED)
                RETURNING id, voucher_type, payload, attempts
                """).param("t", tenantId).param("n", BATCH).query().listOfRows();
        int posted = 0, failed = 0;
        String url = settings.forTenant(tenantId).url();
        for (Map<String, Object> row : batch.stream().sorted((a, b) -> Long.compare(id(a), id(b))).toList()) {
            if (post(tenantId, url, row)) posted++; else failed++;
        }
        if (posted + failed > 0) {
            activity.log(tenantId, userId, "TALLY_SYNC",
                    posted + " voucher" + (posted == 1 ? "" : "s") + " posted to Tally" + (failed > 0 ? ", " + failed + " failed" : ""),
                    null, null);
        }
        return new Result(posted, failed);
    }

    private static long id(Map<String, Object> row) { return ((Number) row.get("id")).longValue(); }

    private boolean post(long tenantId, String url, Map<String, Object> row) {
        long id = id(row);
        String prefix = switch (String.valueOf(row.get("voucher_type"))) {
            case "SALES" -> "SL/";
            case "PURCHASE" -> "PU/";
            default -> "RC/";
        };
        try {
            String vch = tally.post(url, (String) row.get("payload"), prefix + numbers.next(tenantId, "VCH"));
            db.sql("""
                    UPDATE tally_outbox SET status = 'POSTED', tally_voucher_no = :v, posted_at = now(), attempts = attempts + 1,
                           last_error = NULL, locked_until = NULL
                    WHERE id = :id AND status = 'POSTING'
                    """).param("v", vch).param("id", id).update();
            return true;
        } catch (Exception e) {
            int attempts = ((Number) row.get("attempts")).intValue() + 1;
            String status = attempts >= props.tally().maxAttempts() ? "FAILED" : "PENDING";
            String msg = e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
            db.sql("UPDATE tally_outbox SET attempts = :a, status = :s, last_error = :e, locked_until = NULL WHERE id = :id AND status = 'POSTING'")
                    .param("a", attempts).param("s", status).param("e", msg.length() > 500 ? msg.substring(0, 500) : msg)
                    .param("id", id).update();
            if ("FAILED".equals(status)) log.error("Tally voucher {} failed permanently after {} attempts: {}", id, attempts, msg);
            else log.warn("Tally post failed for outbox {}: {}", id, msg);
            return false;
        }
    }

    @Scheduled(fixedDelayString = "PT60S", initialDelayString = "PT30S")
    public void scheduled() {
        int reclaimed = db.sql("UPDATE tally_outbox SET status = 'PENDING', locked_until = NULL WHERE status = 'POSTING' AND locked_until < now()")
                .update();
        if (reclaimed > 0) log.warn("Reclaimed {} Tally vouchers from a stopped worker", reclaimed);
        if (!props.tally().autoSync()) return;
        var tenants = db.sql("SELECT DISTINCT tenant_id FROM tally_outbox WHERE status = 'PENDING'").query(Long.class).list();
        for (Long t : tenants) {
            if (!access.allowed(t)) continue; // stays queued until this business is connected
            try {
                sync(t, null);
            } catch (Exception e) {
                log.error("Scheduled Tally sync failed for tenant {}", t, e);
            }
        }
    }
}

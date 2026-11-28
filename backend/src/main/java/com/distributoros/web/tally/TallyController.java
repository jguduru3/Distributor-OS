package com.distributoros.web.tally;

import com.distributoros.application.tally.TallyPullService;
import com.distributoros.application.tally.TallySyncService;
import com.distributoros.application.tally.TallySettings;
import com.distributoros.application.port.TallyClient;
import com.distributoros.application.shared.Activity;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Size;
import com.distributoros.application.shared.ApiException;
import com.distributoros.application.config.AppProperties;
import com.distributoros.application.shared.AuthUser;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/tally")
@PreAuthorize("hasAnyRole('OWNER','ACCOUNTANT')")
public class TallyController {
    private final JdbcClient db;
    private final TallySyncService sync;
    private final AppProperties props;
    private final TallyPullService pull;

    private final com.distributoros.application.tally.TallyAccess access;
    private final TallySettings settings;
    private final TallyClient tally;
    private final Activity activity;

    public TallyController(JdbcClient db, TallySyncService sync, AppProperties props, TallyPullService pull,
                           com.distributoros.application.tally.TallyAccess access, TallySettings settings, TallyClient tally,
                           Activity activity) {
        this.db = db; this.sync = sync; this.props = props; this.pull = pull; this.access = access;
        this.settings = settings; this.tally = tally; this.activity = activity;
    }

    /** Blank values fall back to the deployment defaults; a blank URL disconnects live Tally for this business. */
    public record Settings(@Size(max = 300) String url, @Size(max = 200) String company,
                           @Size(max = 200) String salesLedger, @Size(max = 200) String cgstLedger,
                           @Size(max = 200) String sgstLedger, @Size(max = 200) String bankLedger,
                           @Size(max = 200) String purchaseLedger, @Size(max = 200) String inputCgstLedger,
                           @Size(max = 200) String inputSgstLedger, @Size(max = 200) String debtorsGroup) {}

    @GetMapping("/settings")
    public Map<String, Object> settings(@AuthenticationPrincipal AuthUser u) {
        Map<String, Object> own = db.sql("""
                SELECT tally_url AS url, tally_company AS company, tally_sales_ledger AS "salesLedger",
                       tally_cgst_ledger AS "cgstLedger", tally_sgst_ledger AS "sgstLedger", tally_bank_ledger AS "bankLedger",
                       tally_purchase_ledger AS "purchaseLedger", tally_input_cgst_ledger AS "inputCgstLedger",
                       tally_input_sgst_ledger AS "inputSgstLedger", tally_debtors_group AS "debtorsGroup",
                       tally_updated_at AS "updatedAt"
                FROM tenants WHERE id = :t
                """).param("t", u.tenantId()).query().singleRow();
        var d = props.tally();
        Map<String, Object> defaults = new LinkedHashMap<>();
        defaults.put("company", d.company());
        defaults.put("salesLedger", d.salesLedger());
        defaults.put("cgstLedger", d.cgstLedger());
        defaults.put("sgstLedger", d.sgstLedger());
        defaults.put("bankLedger", d.bankLedger());
        defaults.put("purchaseLedger", d.purchaseLedger());
        defaults.put("inputCgstLedger", d.inputCgstLedger());
        defaults.put("inputSgstLedger", d.inputSgstLedger());
        defaults.put("debtorsGroup", d.debtorsGroup());
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("settings", own);
        m.put("defaults", defaults);
        m.put("sharedConnection", settings.usesSharedUrl(u.tenantId()));
        return m;
    }

    @PutMapping("/settings")
    @PreAuthorize("hasRole('OWNER')")
    public Map<String, Object> saveSettings(@AuthenticationPrincipal AuthUser u, @Valid @RequestBody Settings in) {
        String url = blankToNull(in.url());
        if (url != null) {
            try {
                tally.checkUrl(url);
            } catch (IllegalArgumentException e) {
                throw ApiException.badRequest("BAD_TALLY_URL", e.getMessage());
            }
        }
        db.sql("""
                UPDATE tenants SET tally_url = :url, tally_company = :co, tally_sales_ledger = :sl, tally_cgst_ledger = :cg,
                       tally_sgst_ledger = :sg, tally_bank_ledger = :bl, tally_purchase_ledger = :pl,
                       tally_input_cgst_ledger = :icg, tally_input_sgst_ledger = :isg, tally_debtors_group = :dg,
                       tally_updated_at = now()
                WHERE id = :t
                """).param("url", url).param("co", blankToNull(in.company())).param("sl", blankToNull(in.salesLedger()))
                .param("cg", blankToNull(in.cgstLedger())).param("sg", blankToNull(in.sgstLedger()))
                .param("bl", blankToNull(in.bankLedger())).param("pl", blankToNull(in.purchaseLedger()))
                .param("icg", blankToNull(in.inputCgstLedger())).param("isg", blankToNull(in.inputSgstLedger()))
                .param("dg", blankToNull(in.debtorsGroup())).param("t", u.tenantId()).update();
        activity.log(u.tenantId(), u.userId(), "TALLY_SETTINGS", "Tally connection settings updated", null, null);
        return Map.of("ok", true, "connected", access.allowed(u.tenantId()));
    }

    private static String blankToNull(String s) { return s == null || s.isBlank() ? null : s.trim(); }

    public record Pull(boolean applyStock) {}

    @PostMapping("/pull")
    public Map<String, Object> pull(@AuthenticationPrincipal AuthUser u, @RequestBody(required = false) Pull in) {
        return pull.pull(u.tenantId(), u.userId(), in != null && in.applyStock());
    }

    @GetMapping
    public Map<String, Object> status(@AuthenticationPrincipal AuthUser u) {
        Map<String, Object> m = new LinkedHashMap<>();
        var tc = settings.forTenant(u.tenantId());
        m.put("mode", tc.mode());
        if (tc.company() != null) m.put("company", tc.company());
        m.put("autoSync", tc.autoSync());
        m.put("connected", access.allowed(u.tenantId()));
        m.put("mapping", Map.of("salesLedger", tc.salesLedger(), "cgstLedger", tc.cgstLedger(),
                "sgstLedger", tc.sgstLedger(), "bankLedger", tc.bankLedger()));
        m.put("queue", db.sql("""
                SELECT id, voucher_type AS type, ref, party, amount, attempts, last_error AS "lastError", created_at AS "createdAt"
                FROM tally_outbox WHERE tenant_id = :t AND status IN ('PENDING','POSTING') ORDER BY id
                """).param("t", u.tenantId()).query().listOfRows());
        m.put("failed", db.sql("""
                SELECT id, voucher_type AS type, ref, party, amount, attempts, last_error AS "lastError"
                FROM tally_outbox WHERE tenant_id = :t AND status = 'FAILED' ORDER BY id DESC LIMIT 50
                """).param("t", u.tenantId()).query().listOfRows());
        m.put("log", db.sql("""
                SELECT id, voucher_type AS type, ref, party, amount, tally_voucher_no AS "voucherNo", posted_at AS "postedAt"
                FROM tally_outbox WHERE tenant_id = :t AND status = 'POSTED' ORDER BY posted_at DESC LIMIT 50
                """).param("t", u.tenantId()).query().listOfRows());
        db.sql("SELECT tally_last_pull_at, tally_last_pull_summary FROM tenants WHERE id = :t").param("t", u.tenantId())
                .query().listOfRows().forEach(r -> {
                    if (r.get("tally_last_pull_at") != null) m.put("lastPullAt", r.get("tally_last_pull_at"));
                    if (r.get("tally_last_pull_summary") != null) m.put("lastPullSummary", r.get("tally_last_pull_summary"));
                });
        m.put("postedToday", db.sql("""
                SELECT count(*) FROM tally_outbox WHERE tenant_id = :t AND status = 'POSTED' AND posted_at >= date_trunc('day', now())
                """).param("t", u.tenantId()).query(Long.class).single());
        return m;
    }

    @PostMapping("/sync")
    public TallySyncService.Result syncNow(@AuthenticationPrincipal AuthUser u) {
        return sync.sync(u.tenantId(), u.userId());
    }

    @PostMapping("/failed/{id}/retry")
    public Map<String, Object> retry(@AuthenticationPrincipal AuthUser u, @PathVariable long id) {
        int n = db.sql("UPDATE tally_outbox SET status = 'PENDING', attempts = 0 WHERE id = :id AND tenant_id = :t AND status = 'FAILED'")
                .param("id", id).param("t", u.tenantId()).update();
        if (n == 0) throw ApiException.notFound("Failed voucher");
        return Map.of("ok", true);
    }
}

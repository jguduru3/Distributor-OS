package com.distributoros.application.tally;

import com.distributoros.application.config.AppProperties;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

import java.util.Arrays;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * Tally settings for one business: its own URL, company and ledger names (tenants.tally_*), each blank field
 * falling back to the deployment defaults. The deployment-wide TALLY_URL is used only by tenants listed in
 * TALLY_TENANT_IDS, so a business without its own connection can never reach another business's Tally.
 */
@Component
public class TallySettings {
    private final AppProperties props;
    private final JdbcClient db;
    private final Set<Long> sharedUrlTenants;

    public TallySettings(AppProperties props, JdbcClient db, @Value("${app.tally.tenant-ids:}") String tenantIds) {
        this.props = props;
        this.db = db;
        this.sharedUrlTenants = Arrays.stream(tenantIds.split(",")).map(String::trim).filter(s -> !s.isEmpty())
                .map(Long::valueOf).collect(Collectors.toUnmodifiableSet());
    }

    /** Resolved settings; {@code url()} is null when this business has no live Tally connection. */
    public AppProperties.Tally forTenant(long tenantId) {
        AppProperties.Tally d = props.tally();
        Map<String, Object> t = db.sql("""
                SELECT tally_url, tally_company, tally_sales_ledger, tally_cgst_ledger, tally_sgst_ledger, tally_bank_ledger,
                       tally_purchase_ledger, tally_input_cgst_ledger, tally_input_sgst_ledger, tally_debtors_group
                FROM tenants WHERE id = :t
                """).param("t", tenantId).query().listOfRows().stream().findFirst().orElse(Map.of());
        String url = or(t.get("tally_url"), sharedUrlTenants.contains(tenantId) ? d.url() : null);
        return new AppProperties.Tally(d.mode(), url, or(t.get("tally_company"), d.company()),
                or(t.get("tally_sales_ledger"), d.salesLedger()), or(t.get("tally_cgst_ledger"), d.cgstLedger()),
                or(t.get("tally_sgst_ledger"), d.sgstLedger()), or(t.get("tally_bank_ledger"), d.bankLedger()),
                d.autoSync(), d.maxAttempts(),
                or(t.get("tally_purchase_ledger"), d.purchaseLedger()), or(t.get("tally_input_cgst_ledger"), d.inputCgstLedger()),
                or(t.get("tally_input_sgst_ledger"), d.inputSgstLedger()), or(t.get("tally_debtors_group"), d.debtorsGroup()));
    }

    /** Whether vouchers may be posted / masters pulled for this business now. Mock mode is open to all. */
    public boolean connected(long tenantId) {
        if (!props.tally().isHttp()) return true;
        String url = forTenant(tenantId).url();
        return url != null && !url.isBlank();
    }

    public boolean usesSharedUrl(long tenantId) { return sharedUrlTenants.contains(tenantId); }

    private static String or(Object v, String fallback) {
        return v instanceof String s && !s.isBlank() ? s : fallback;
    }
}

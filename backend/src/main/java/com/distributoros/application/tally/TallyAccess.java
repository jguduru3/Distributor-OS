package com.distributoros.application.tally;

import com.distributoros.application.config.AppProperties;
import com.distributoros.application.shared.ApiException;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;

import java.util.Arrays;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * The Tally connection (URL, company, ledgers) is configured once per deployment, so a live connection belongs
 * to exactly one business. With TALLY_MODE=http only tenants listed in TALLY_TENANT_IDS may post vouchers to it
 * or pull masters from it; everyone else is refused (fail closed), so one tenant can never read another's books.
 * Mock mode is open to all tenants.
 */
@Component
public class TallyAccess {
    private final AppProperties props;
    private final Set<Long> tenants;

    public TallyAccess(AppProperties props, @Value("${app.tally.tenant-ids:}") String tenantIds) {
        this.props = props;
        this.tenants = Arrays.stream(tenantIds.split(",")).map(String::trim).filter(s -> !s.isEmpty())
                .map(Long::valueOf).collect(Collectors.toUnmodifiableSet());
    }

    public boolean allowed(long tenantId) {
        return !props.tally().isHttp() || tenants.contains(tenantId);
    }

    public void require(long tenantId) {
        if (!allowed(tenantId)) {
            throw new ApiException(HttpStatus.CONFLICT, "TALLY_NOT_CONNECTED",
                    "Tally is not connected for this business yet. Vouchers stay queued until it is.");
        }
    }

    public boolean liveWithoutTenants() { return props.tally().isHttp() && tenants.isEmpty(); }
}

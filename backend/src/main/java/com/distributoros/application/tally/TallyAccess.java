package com.distributoros.application.tally;

import com.distributoros.application.shared.ApiException;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;

/**
 * Gate for live Tally calls. With TALLY_MODE=http a business needs its own Tally URL (or to be listed in
 * TALLY_TENANT_IDS for the shared one); otherwise it is refused and its vouchers stay queued. Mock mode is open.
 */
@Component
public class TallyAccess {
    private final TallySettings settings;

    public TallyAccess(TallySettings settings) { this.settings = settings; }

    public boolean allowed(long tenantId) { return settings.connected(tenantId); }

    public void require(long tenantId) {
        if (!allowed(tenantId)) {
            throw new ApiException(HttpStatus.CONFLICT, "TALLY_NOT_CONNECTED",
                    "Tally is not connected for this business yet. Add your Tally address in Tally sync. Vouchers stay queued until then.");
        }
    }
}

package com.distributoros.infrastructure.tally;

import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/** IP literals only, so no DNS is needed. */
class TallyUrlPolicyTest {
    final TallyUrlPolicy strict = new TallyUrlPolicy(false);
    final TallyUrlPolicy vpn = new TallyUrlPolicy(true);

    @Test void publicAddressesAreAllowed() {
        assertThat(strict.check("https://8.8.8.8:9000").getPort()).isEqualTo(9000);
        assertThat(strict.check("http://[2001:4860:4860::8888]:9000")).isNotNull();
    }

    @Test void platformAndLocalAddressesAreAlwaysBlocked() {
        for (String u : new String[]{"http://127.0.0.1:9000", "http://169.254.169.254/metadata", "http://168.63.129.16",
                "http://0.0.0.0:9000", "http://[::1]:9000", "http://[fe80::1]:9000", "http://224.0.0.1"}) {
            assertThatThrownBy(() -> vpn.check(u)).as(u).isInstanceOf(IllegalArgumentException.class).hasMessageContaining("not allowed");
        }
    }

    @Test void privateRangesNeedTheVpnSwitch() {
        for (String u : new String[]{"http://10.1.2.3:9000", "http://172.20.0.5:9000", "http://192.168.1.10:9000",
                "http://100.64.0.7:9000", "http://[fd00::5]:9000"}) {
            assertThatThrownBy(() -> strict.check(u)).as(u).hasMessageContaining("Private network");
            assertThat(vpn.check(u)).as(u).isNotNull();
        }
    }

    @Test void malformedAddressesAreRejected() {
        assertThatThrownBy(() -> strict.check("ftp://8.8.8.8")).hasMessageContaining("http");
        assertThatThrownBy(() -> strict.check("https://user:pw@8.8.8.8")).hasMessageContaining("password");
        assertThatThrownBy(() -> strict.check(" ")).hasMessageContaining("Enter");
        assertThatThrownBy(() -> strict.check("http://")).isInstanceOf(IllegalArgumentException.class);
    }
}

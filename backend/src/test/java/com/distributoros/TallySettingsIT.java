package com.distributoros;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.*;
import org.springframework.jdbc.core.simple.JdbcClient;

import java.util.HashMap;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

/** Each business keeps its own Tally connection and ledger names. */
class TallySettingsIT extends IntegrationTestBase {
    @Autowired JdbcClient db;

    private ResponseEntity<Map<String, Object>> put(String token, Map<String, Object> body) {
        return rest.exchange("/api/tally/settings", HttpMethod.PUT, new HttpEntity<>(body, auth(token)), MAP);
    }

    @Test
    void ownerSetsLedgersUsedByNewVouchers() {
        String email = "books" + newPhone() + "@new.example";
        var s = rest.postForEntity("/api/signup", Map.of("businessName", "Own Books Traders", "ownerName", "B", "email", email,
                "password", "Start@2026"), Map.class);
        String own = (String) s.getBody().get("token");

        // defaults until set
        @SuppressWarnings("unchecked")
        var defaults = (Map<String, Object>) getMap(own, "/api/tally/settings").getBody().get("defaults");
        assertThat(defaults.get("bankLedger")).isEqualTo("HDFC Bank");

        Map<String, Object> body = new HashMap<>();
        body.put("url", "https://tally.owntraders.example:9000");
        body.put("company", "Own Books Traders FY27");
        body.put("bankLedger", "ICICI Current A/c");
        assertThat(put(own, body).getStatusCode()).isEqualTo(HttpStatus.OK);
        @SuppressWarnings("unchecked")
        var saved = (Map<String, Object>) getMap(own, "/api/tally/settings").getBody().get("settings");
        assertThat(saved.get("bankLedger")).isEqualTo("ICICI Current A/c");
        assertThat(getMap(own, "/api/tally").getBody().get("company")).isEqualTo("Own Books Traders FY27");

        // a receipt recorded now carries this business's company and bank ledger
        String phone = newPhone();
        var c = post(own, "/api/customers", Map.of("name", "Retailer " + phone, "town", "Pune", "phone", phone, "tierCode", "C", "creditLimit", 0));
        var pay = post(own, "/api/payments", Map.of("customerId", id(c.getBody().get("id")), "amount", 500, "mode", "UPI"));
        assertThat(pay.getStatusCode()).isEqualTo(HttpStatus.OK);
        long tenant = db.sql("SELECT tenant_id FROM users WHERE email = :e").param("e", email).query(Long.class).single();
        String xml = db.sql("SELECT payload FROM tally_outbox WHERE tenant_id = :t AND voucher_type = 'RECEIPT'")
                .param("t", tenant).query(String.class).single();
        assertThat(xml).contains("ICICI Current A/c").contains("Own Books Traders FY27");

        // another business's vouchers still use the defaults
        assertThat(getMap(owner, "/api/tally").getBody().get("company")).isNotEqualTo("Own Books Traders FY27");
    }

    @Test
    void onlyTheOwnerChangesSettingsAndBadAddressesAreRefused() {
        String accountant = login("accounts@demo.in");
        assertThat(getMap(accountant, "/api/tally/settings").getStatusCode()).isEqualTo(HttpStatus.OK);
        assertThat(put(accountant, Map.of("company", "X")).getStatusCode()).isEqualTo(HttpStatus.FORBIDDEN);
        var bad = put(owner, Map.of("url", "ftp://tally.example"));
        assertThat(bad.getStatusCode()).isEqualTo(HttpStatus.BAD_REQUEST);
        assertThat(bad.getBody().get("code")).isEqualTo("BAD_TALLY_URL");
    }
}

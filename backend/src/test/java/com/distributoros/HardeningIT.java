package com.distributoros;

import org.junit.jupiter.api.Test;
import org.springframework.http.*;

import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

/** Tenant isolation, role scope, token revocation and error mapping added for production. */
class HardeningIT extends IntegrationTestBase {

    @Test
    void deliveryStaffCannotReadMoneyOrStock() {
        String driver = login("raju@demo.in");
        for (String url : List.of("/api/dashboard", "/api/customers", "/api/inventory", "/api/godowns", "/api/inventory/expiring")) {
            assertThat(getStatus(driver, url)).as(url).isEqualTo(HttpStatus.FORBIDDEN);
        }
        assertThat(getStatus(driver, "/api/orders")).isEqualTo(HttpStatus.OK); // still does deliveries
    }

    @Test
    void batchFromAnotherTenantIsNotFound() {
        String pharma = login("owner@pharma.demo.in");
        long pcm = getList(pharma, "/api/inventory").getBody().stream().filter(p -> "PCM650".equals(p.get("sku")))
                .map(p -> id(p.get("id"))).findFirst().orElseThrow();
        @SuppressWarnings("unchecked")
        var batches = (List<Map<String, Object>>) getMap(pharma, "/api/inventory/" + pcm).getBody().get("batches");
        long foreignBatch = id(batches.get(0).get("id"));

        var r = post(owner, "/api/products/" + productId("W15") + "/stock", Map.of("delta", 1, "reason", "probe", "batchId", foreignBatch));
        assertThat(r.getStatusCode()).isEqualTo(HttpStatus.NOT_FOUND);
    }

    @Test
    void salespeopleOnlyOpenTheirOwnCustomersChats() {
        long neha = getList(owner, "/api/users").getBody().stream().filter(x -> "neha@demo.in".equals(x.get("email")))
                .map(x -> id(x.get("id"))).findFirst().orElseThrow();
        var c = newCustomer("A", 50000);
        long customerId = (Long) c.get("customerId");
        var upd = rest.exchange("/api/customers/" + customerId, HttpMethod.PUT,
                new HttpEntity<>(Map.of("name", "Neha's Retailer", "town", "Pune", "salespersonId", neha), auth(owner)), MAP);
        assertThat(upd.getStatusCode()).isEqualTo(HttpStatus.OK);
        assertThat(post(owner, "/api/inbox/simulate", Map.of("phone", c.get("phone"), "text", "16A MCB 5 pcs")).getStatusCode())
                .isEqualTo(HttpStatus.OK);
        long conv = conversationFor((String) c.get("phone"));

        String amit = login("amit@demo.in");
        assertThat(getStatus(amit, "/api/inbox/" + conv)).isEqualTo(HttpStatus.NOT_FOUND);
        assertThat(getStatus(amit, "/api/inbox/" + conv + "/draft")).isEqualTo(HttpStatus.NOT_FOUND);
        assertThat(post(amit, "/api/inbox/" + conv + "/reply", Map.of("body", "hi")).getStatusCode()).isEqualTo(HttpStatus.NOT_FOUND);
        assertThat(post(amit, "/api/inbox/" + conv + "/ignore", Map.of()).getStatusCode()).isEqualTo(HttpStatus.NOT_FOUND);
        assertThat(getStatus(login("neha@demo.in"), "/api/inbox/" + conv)).isEqualTo(HttpStatus.OK);
    }

    @Test
    void deactivatedUserLosesAccessImmediately() {
        String email = "temp" + newPhone() + "@demo.in";
        var created = post(owner, "/api/users", Map.of("email", email, "name", "Temp Person", "role", "SALES", "password", "Temp@12345"));
        assertThat(created.getStatusCode()).isEqualTo(HttpStatus.OK);
        var login = rest.postForEntity("/api/auth/login", Map.of("email", email, "password", "Temp@12345"), Map.class);
        String token = (String) login.getBody().get("token");
        assertThat(getStatus(token, "/api/orders")).isEqualTo(HttpStatus.OK);

        assertThat(post(owner, "/api/users/" + id(created.getBody().get("id")) + "/deactivate", Map.of()).getStatusCode())
                .isEqualTo(HttpStatus.OK);
        assertThat(getStatus(token, "/api/orders")).isEqualTo(HttpStatus.UNAUTHORIZED);
    }

    @Test
    void clientErrorsKeepTheirStatusAndRequestsAreTraceable() {
        var del = rest.exchange("/api/orders/summary", HttpMethod.DELETE, new HttpEntity<>(auth(owner)), String.class);
        assertThat(del.getStatusCode()).isEqualTo(HttpStatus.METHOD_NOT_ALLOWED);

        HttpHeaders h = auth(owner);
        h.set("X-Request-Id", "support-trace-123");
        var r = rest.exchange("/api/me", HttpMethod.GET, new HttpEntity<>(h), String.class);
        assertThat(r.getHeaders().getFirst("X-Request-Id")).isEqualTo("support-trace-123");
        h.set("X-Request-Id", "bad id with spaces\r\n");
        assertThat(rest.exchange("/api/me", HttpMethod.GET, new HttpEntity<>(h), String.class).getHeaders().getFirst("X-Request-Id"))
                .matches("[0-9a-f-]{36}");
    }

    @Test
    void readinessIncludesTheDatabase() {
        var r = rest.getForEntity("/actuator/health/readiness", String.class);
        assertThat(r.getStatusCode()).isEqualTo(HttpStatus.OK);
        assertThat(rest.getForEntity("/v3/api-docs", String.class).getStatusCode()).isIn(HttpStatus.NOT_FOUND, HttpStatus.UNAUTHORIZED);
    }
}

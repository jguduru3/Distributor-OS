package com.distributoros;

import org.junit.jupiter.api.BeforeEach;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.*;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.PostgreSQLContainer;

import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicLong;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
public abstract class IntegrationTestBase {
    /**
     * Uses Testcontainers by default. Set TEST_DATABASE_URL (plus TEST_DATABASE_USER / TEST_DATABASE_PASSWORD)
     * to run against an existing, empty Postgres 16 database instead (machines without Docker).
     */
    static final String EXTERNAL_URL = System.getenv("TEST_DATABASE_URL");
    static final PostgreSQLContainer<?> PG = EXTERNAL_URL == null ? new PostgreSQLContainer<>("postgres:16-alpine") : null;
    static { if (PG != null) PG.start(); }

    @DynamicPropertySource
    static void db(DynamicPropertyRegistry r) {
        if (PG == null) {
            r.add("spring.datasource.url", () -> EXTERNAL_URL);
            r.add("spring.datasource.username", () -> System.getenv().getOrDefault("TEST_DATABASE_USER", "postgres"));
            r.add("spring.datasource.password", () -> System.getenv().getOrDefault("TEST_DATABASE_PASSWORD", ""));
            return;
        }
        r.add("spring.datasource.url", PG::getJdbcUrl);
        r.add("spring.datasource.username", PG::getUsername);
        r.add("spring.datasource.password", PG::getPassword);
    }

    private static final AtomicLong PHONE = new AtomicLong(919700000000L);
    protected static final ParameterizedTypeReference<Map<String, Object>> MAP = new ParameterizedTypeReference<>() {};
    protected static final ParameterizedTypeReference<List<Map<String, Object>>> LIST = new ParameterizedTypeReference<>() {};

    @Autowired protected TestRestTemplate rest;
    protected String owner;

    @BeforeEach
    void loginOwner() { owner = login("owner@demo.in"); }

    protected String login(String email) {
        var res = rest.postForEntity("/api/auth/login", Map.of("email", email, "password", "Demo@1234"), Map.class);
        if (res.getStatusCode() != HttpStatus.OK) throw new IllegalStateException("login failed " + res.getStatusCode());
        return (String) res.getBody().get("token");
    }

    protected HttpHeaders auth(String token) {
        HttpHeaders h = new HttpHeaders();
        h.setBearerAuth(token);
        h.setContentType(MediaType.APPLICATION_JSON);
        return h;
    }

    protected ResponseEntity<Map<String, Object>> post(String token, String url, Object body) {
        return rest.exchange(url, HttpMethod.POST, new HttpEntity<>(body, auth(token)), MAP);
    }

    protected ResponseEntity<Map<String, Object>> getMap(String token, String url) {
        return rest.exchange(url, HttpMethod.GET, new HttpEntity<>(auth(token)), MAP);
    }

    protected ResponseEntity<List<Map<String, Object>>> getList(String token, String url) {
        return rest.exchange(url, HttpMethod.GET, new HttpEntity<>(auth(token)), LIST);
    }

    /** Status of a GET whose body is not needed (error responses are objects, not lists). */
    protected HttpStatusCode getStatus(String token, String url) {
        return rest.exchange(url, HttpMethod.GET, new HttpEntity<>(auth(token)), String.class).getStatusCode();
    }

    /** Waits for asynchronous work (webhook processing, WhatsApp sends) to show its effect. */
    protected static <T> T eventually(java.util.function.Supplier<T> probe) {
        long deadline = System.currentTimeMillis() + 15_000;
        RuntimeException last = null;
        while (System.currentTimeMillis() < deadline) {
            try {
                T v = probe.get();
                if (v != null && !Boolean.FALSE.equals(v)) return v;
            } catch (RuntimeException e) {
                last = e;
            }
            try { Thread.sleep(100); } catch (InterruptedException e) { Thread.currentThread().interrupt(); throw new IllegalStateException(e); }
        }
        throw new AssertionError("Condition not met within 15 s", last);
    }

    protected static long id(Object o) { return ((Number) o).longValue(); }

    protected String newPhone() { return Long.toString(PHONE.incrementAndGet()); }

    /** Creates a customer with its own phone and returns {customerId, phone}. */
    protected Map<String, Object> newCustomer(String tier, long limit) {
        String phone = newPhone();
        var r = post(owner, "/api/customers", Map.of("name", "Test Retailer " + phone, "town", "Pune", "phone", phone,
                "tierCode", tier, "creditLimit", limit));
        if (r.getStatusCode() != HttpStatus.OK) throw new IllegalStateException("customer create failed: " + r.getBody());
        return Map.of("customerId", id(r.getBody().get("id")), "phone", phone);
    }

    protected long productId(String sku) {
        return getList(owner, "/api/inventory").getBody().stream().filter(p -> sku.equals(p.get("sku")))
                .map(p -> id(p.get("id"))).findFirst().orElseThrow();
    }

    /** Stock of an item in the default godown (where orders reserve from unless told otherwise). */
    protected Map<String, Object> product(String sku) {
        return product(owner, sku);
    }

    protected Map<String, Object> product(String token, String sku) {
        long g = getList(token, "/api/godowns").getBody().stream().filter(x -> Boolean.TRUE.equals(x.get("isDefault")))
                .map(x -> id(x.get("id"))).findFirst().orElseThrow();
        return getList(token, "/api/inventory?godownId=" + g).getBody().stream().filter(p -> sku.equals(p.get("sku"))).findFirst().orElseThrow();
    }

    protected long conversationFor(String phone) {
        return getList(owner, "/api/inbox").getBody().stream().filter(c -> phone.equals(c.get("phone")))
                .map(c -> id(c.get("id"))).findFirst().orElseThrow();
    }

    protected void addStock(String sku, int delta) {
        var r = post(owner, "/api/products/" + productId(sku) + "/stock", Map.of("delta", delta, "reason", "test"));
        if (r.getStatusCode() != HttpStatus.OK) throw new IllegalStateException("stock adjust failed " + r.getBody());
    }
}

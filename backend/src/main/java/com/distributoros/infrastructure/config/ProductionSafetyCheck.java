package com.distributoros.infrastructure.config;

import com.distributoros.application.config.AppProperties;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.InitializingBean;
import org.springframework.core.env.Environment;
import org.springframework.stereotype.Component;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Refuses to start with development defaults when APP_ENV=production, so a missing secret or a forgotten
 * test switch fails the deploy (and its readiness probe) instead of silently running insecurely.
 */
@Component
public class ProductionSafetyCheck implements InitializingBean {
    private static final Logger log = LoggerFactory.getLogger(ProductionSafetyCheck.class);
    private static final List<String> WEAK_SECRET_MARKERS = List.of("dev-only", "local-dev", "change-me", "changeme", "secret-secret");

    private final AppProperties props;
    private final Environment env;

    public ProductionSafetyCheck(AppProperties props, Environment env) { this.props = props; this.env = env; }

    static boolean isProduction(String appEnv) {
        return appEnv != null && List.of("prod", "production").contains(appEnv.trim().toLowerCase(Locale.ROOT));
    }

    @Override
    public void afterPropertiesSet() {
        String appEnv = env.getProperty("app.env", "dev");
        List<String> problems = problems();
        if (!isProduction(appEnv)) {
            if (!problems.isEmpty()) log.warn("Not production-safe (allowed because APP_ENV={}): {}", appEnv, problems);
            return;
        }
        if (!problems.isEmpty()) {
            throw new IllegalStateException("Refusing to start with APP_ENV=" + appEnv + ": " + String.join("; ", problems));
        }
        log.info("Production safety check passed");
    }

    List<String> problems() {
        List<String> p = new ArrayList<>();
        String secret = props.jwt().secret() == null ? "" : props.jwt().secret();
        String lower = secret.toLowerCase(Locale.ROOT);
        if (secret.getBytes(StandardCharsets.UTF_8).length < 32 || WEAK_SECRET_MARKERS.stream().anyMatch(lower::contains)) {
            p.add("JWT_SECRET is missing, short or a development value");
        }
        if (props.jwt().ttlHours() > 24) p.add("JWT_TTL_HOURS above 24");
        if (props.simulateEnabled()) p.add("SIMULATE_ENABLED must be false (it lets users inject WhatsApp messages)");
        if (env.getProperty("springdoc.swagger-ui.enabled", Boolean.class, false)) p.add("SWAGGER_ENABLED must be false");
        String dbPass = env.getProperty("spring.datasource.password", "");
        if (dbPass.isBlank() || List.of("postgres", "password", "dos", "dos-local-only").contains(dbPass)) {
            p.add("DATABASE_PASSWORD is missing or a default value");
        }
        String dbUrl = env.getProperty("spring.datasource.url", "");
        if (!dbUrl.contains("sslmode=require") && !dbUrl.contains("sslmode=verify")) {
            p.add("DATABASE_URL must use sslmode=require or verify-full");
        }
        if (env.getProperty("spring.flyway.locations", "").contains("db/demo")) p.add("FLYWAY_LOCATIONS includes demo data");
        String appUser = env.getProperty("spring.flyway.placeholders.appDbUser", "");
        if (appUser.isBlank() || !appUser.equals(env.getProperty("spring.datasource.username", ""))) {
            p.add("The app must connect as its rows-only role: set DB_APP_USER (and DATABASE_USER to the same role)");
        }
        var wa = props.whatsapp();
        if (wa.isCloud() && (blank(wa.accessToken()) || blank(wa.appSecret()) || blank(wa.verifyToken()))) {
            p.add("WHATSAPP_MODE=cloud needs WHATSAPP_ACCESS_TOKEN, WHATSAPP_APP_SECRET and WHATSAPP_VERIFY_TOKEN");
        }
        if (!props.blob().isAzure()) p.add("BLOB_MODE must be azure (local disk is lost when a container restarts)");
        return p;
    }

    private static boolean blank(String s) { return s == null || s.isBlank() || "unset".equals(s); }
}

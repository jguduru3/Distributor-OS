package com.distributoros.infrastructure.config;

import com.distributoros.application.config.AppProperties;
import org.junit.jupiter.api.Test;
import org.springframework.mock.env.MockEnvironment;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class ProductionSafetyCheckTest {
    static final String STRONG = "k9P2vQ7xL4mN8rT1wY6zB3cF5hJ0aS2dG7kL9pQ4";

    static AppProperties props(String secret, boolean simulate, String waMode, String blobMode) {
        return new AppProperties(
                new AppProperties.Jwt(secret, 12),
                new AppProperties.WhatsApp(waMode, "", "unset", "unset", "unset", "", "en", "", ""),
                new AppProperties.Tally("mock", "", "", "", "", "", "", false, 5, "", "", "", ""),
                new AppProperties.Blob(blobMode, "", "", "https://x.blob.core.windows.net", "c"),
                new AppProperties.Ai("", "", "", "", ""),
                simulate, 10);
    }

    static MockEnvironment env(String appEnv) {
        return new MockEnvironment().withProperty("app.env", appEnv)
                .withProperty("spring.datasource.password", "Str0ng-Prod-Pass")
                .withProperty("spring.datasource.url", "jdbc:postgresql://db:5432/dos?sslmode=require")
                .withProperty("spring.flyway.locations", "classpath:db/migration")
                .withProperty("spring.datasource.username", "dos_app")
                .withProperty("spring.flyway.placeholders.appDbUser", "dos_app");
    }

    @Test void productionWithSafeSettingsStarts() {
        assertThatCode(() -> new ProductionSafetyCheck(props(STRONG, false, "mock", "azure"), env("production")).afterPropertiesSet())
                .doesNotThrowAnyException();
    }

    @Test void productionRefusesDevelopmentDefaults() {
        var e = env("production").withProperty("springdoc.swagger-ui.enabled", "true")
                .withProperty("spring.datasource.password", "postgres")
                .withProperty("spring.datasource.url", "jdbc:postgresql://db:5432/dos")
                .withProperty("spring.flyway.locations", "classpath:db/migration,classpath:db/demo")
                .withProperty("spring.datasource.username", "dosadmin");
        var check = new ProductionSafetyCheck(props("dev-only-secret-change-me-dev-only-secret-change-me", true, "cloud", "local"), e);
        assertThat(check.problems()).hasSize(9);
        assertThatThrownBy(check::afterPropertiesSet).isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("JWT_SECRET").hasMessageContaining("SIMULATE_ENABLED");
    }

    @Test void developmentOnlyWarns() {
        assertThatCode(() -> new ProductionSafetyCheck(props("dev-only-secret-change-me-dev-only-secret-change-me", true, "mock", "local"),
                env("dev")).afterPropertiesSet()).doesNotThrowAnyException();
        assertThat(ProductionSafetyCheck.isProduction("PROD")).isTrue();
        assertThat(ProductionSafetyCheck.isProduction("demo")).isFalse();
    }
}

package com.distributoros.infrastructure.config;

import com.distributoros.application.config.AppProperties;
import com.distributoros.application.port.TallyClient;
import com.distributoros.application.port.WhatsAppClient;
import com.distributoros.infrastructure.tally.HttpTallyClient;
import com.distributoros.infrastructure.tally.MockTallyClient;
import com.distributoros.infrastructure.whatsapp.CloudApiWhatsAppClient;
import com.distributoros.infrastructure.whatsapp.MockWhatsAppClient;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class IntegrationConfig {

    @Bean
    WhatsAppClient whatsAppClient(AppProperties props, ObjectMapper json) {
        AppProperties.WhatsApp w = props.whatsapp();
        if (w.isCloud()) {
            if (w.accessToken() == null || w.accessToken().isBlank() || w.appSecret() == null || w.appSecret().isBlank()) {
                throw new IllegalStateException("WHATSAPP_MODE=cloud needs WHATSAPP_ACCESS_TOKEN and WHATSAPP_APP_SECRET");
            }
            return new CloudApiWhatsAppClient(w, json);
        }
        return new MockWhatsAppClient();
    }

    /**
     * Runs WhatsApp sends and webhook processing right after commit, off the request thread. Bounded: when it
     * is full the work is simply left queued in the database and the scheduled workers pick it up.
     */
    @Bean(name = "integrationExecutor", destroyMethod = "shutdown")
    org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor integrationExecutor() {
        var ex = new org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor();
        ex.setCorePoolSize(2);
        ex.setMaxPoolSize(8);
        ex.setQueueCapacity(500);
        ex.setThreadNamePrefix("integration-");
        ex.setRejectedExecutionHandler(new java.util.concurrent.ThreadPoolExecutor.DiscardPolicy());
        ex.setWaitForTasksToCompleteOnShutdown(true);
        ex.setAwaitTerminationSeconds(20);
        return ex;
    }

    @Bean
    TallyClient tallyClient(AppProperties props,
                            @org.springframework.beans.factory.annotation.Value("${app.tally.allow-private-networks:false}") boolean allowPrivate) {
        return props.tally().isHttp()
                ? new HttpTallyClient(new com.distributoros.infrastructure.tally.TallyUrlPolicy(allowPrivate))
                : new MockTallyClient();
    }
}

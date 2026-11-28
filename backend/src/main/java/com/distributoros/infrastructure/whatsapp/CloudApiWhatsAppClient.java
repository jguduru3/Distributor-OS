package com.distributoros.infrastructure.whatsapp;

import com.distributoros.application.port.WhatsAppClient;
import com.distributoros.application.config.AppProperties;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.client.RestClient;

import java.util.Map;

/** Meta WhatsApp Cloud API. Docs: POST /{phone-number-id}/messages, GET /{media-id}. */
public class CloudApiWhatsAppClient implements WhatsAppClient {
    /** WhatsApp's own limit for audio and images is 16 MB. */
    static final int MAX_MEDIA_BYTES = 16 * 1024 * 1024;
    private final RestClient http;
    private final RestClient media;
    private final String token;
    private final ObjectMapper json;

    public CloudApiWhatsAppClient(AppProperties.WhatsApp cfg, ObjectMapper json) {
        SimpleClientHttpRequestFactory f = new SimpleClientHttpRequestFactory();
        f.setConnectTimeout(5_000);
        f.setReadTimeout(15_000);
        this.http = RestClient.builder().baseUrl(cfg.apiBase()).requestFactory(f).build();
        SimpleClientHttpRequestFactory mf = new SimpleClientHttpRequestFactory();
        mf.setConnectTimeout(5_000);
        mf.setReadTimeout(30_000);
        this.media = RestClient.builder().requestFactory(mf).build();
        this.token = cfg.accessToken();
        this.json = json;
    }

    @Override
    public String sendText(String phoneNumberId, String toPhone, String body) {
        Map<String, Object> payload = Map.of(
                "messaging_product", "whatsapp",
                "recipient_type", "individual",
                "to", toPhone,
                "type", "text",
                "text", Map.of("preview_url", false, "body", body.length() > 4000 ? body.substring(0, 4000) : body));
        String resp = http.post().uri("/{id}/messages", phoneNumberId)
                .header("Authorization", "Bearer " + token)
                .contentType(MediaType.APPLICATION_JSON)
                .body(payload)
                .retrieve().body(String.class);
        try {
            JsonNode n = json.readTree(resp);
            return n.path("messages").path(0).path("id").asText(null);
        } catch (Exception e) {
            return null;
        }
    }

    @Override
    public String sendTemplate(String phoneNumberId, String toPhone, String template, String language, java.util.List<String> params) {
        var parameters = params.stream().map(p -> Map.of("type", "text", "text", p)).toList();
        Map<String, Object> payload = Map.of(
                "messaging_product", "whatsapp",
                "to", toPhone,
                "type", "template",
                "template", Map.of("name", template, "language", Map.of("code", language),
                        "components", java.util.List.of(Map.of("type", "body", "parameters", parameters))));
        String resp = http.post().uri("/{id}/messages", phoneNumberId)
                .header("Authorization", "Bearer " + token)
                .contentType(MediaType.APPLICATION_JSON)
                .body(payload)
                .retrieve().body(String.class);
        try {
            return json.readTree(resp).path("messages").path(0).path("id").asText(null);
        } catch (Exception e) {
            return null;
        }
    }

    @Override
    public byte[] downloadMedia(String mediaId) {
        String meta = http.get().uri("/{id}", mediaId).header("Authorization", "Bearer " + token)
                .retrieve().body(String.class);
        try {
            java.net.URI url = java.net.URI.create(json.readTree(meta).path("url").asText());
            if (!"https".equals(url.getScheme())) throw new IllegalStateException("Media URL is not https");
            return media.get().uri(url).header("Authorization", "Bearer " + token).exchange((req, res) -> {
                if (!res.getStatusCode().is2xxSuccessful()) throw new IllegalStateException("Media HTTP " + res.getStatusCode());
                try (var in = res.getBody()) {
                    byte[] data = in.readNBytes(MAX_MEDIA_BYTES + 1);
                    if (data.length > MAX_MEDIA_BYTES) throw new IllegalStateException("Media larger than 16 MB");
                    return data;
                }
            });
        } catch (Exception e) {
            throw new IllegalStateException("Media download failed", e);
        }
    }
}

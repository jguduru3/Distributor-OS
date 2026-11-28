package com.distributoros.web.inbox;

import com.distributoros.application.config.AppProperties;
import com.distributoros.infrastructure.whatsapp.WhatsAppInboundProcessor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;

/**
 * Meta WhatsApp Cloud API webhook: GET for verification, POST for messages (HMAC-SHA256 signed).
 * POST only verifies and stores the payload; {@link WhatsAppInboundProcessor} does the work afterwards.
 */
@RestController
@RequestMapping("/api/webhooks/whatsapp")
public class WhatsAppWebhookController {
    private static final Logger log = LoggerFactory.getLogger(WhatsAppWebhookController.class);

    private final AppProperties props;
    private final WhatsAppInboundProcessor inbound;

    public WhatsAppWebhookController(AppProperties props, WhatsAppInboundProcessor inbound) {
        this.props = props; this.inbound = inbound;
    }

    @GetMapping
    public ResponseEntity<String> verify(@RequestParam(name = "hub.mode", required = false) String mode,
                                         @RequestParam(name = "hub.verify_token", required = false) String token,
                                         @RequestParam(name = "hub.challenge", required = false) String challenge) {
        String expected = props.whatsapp().verifyToken();
        if ("subscribe".equals(mode) && expected != null && !expected.isBlank() && expected.equals(token) && challenge != null) {
            return ResponseEntity.ok(challenge);
        }
        return ResponseEntity.status(HttpStatus.FORBIDDEN).build();
    }

    @PostMapping
    public ResponseEntity<Void> receive(@RequestHeader(name = "X-Hub-Signature-256", required = false) String signature,
                                        @RequestBody(required = false) byte[] body) {
        if (body == null || body.length > 1_000_000) return ResponseEntity.badRequest().build();
        if (!validSignature(props.whatsapp().appSecret(), body, signature)) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED).build();
        }
        // If storing fails the exception becomes a 500 and Meta retries; once stored, the message cannot be lost.
        long id = inbound.accept(new String(body, StandardCharsets.UTF_8));
        log.debug("Webhook payload {} queued", id);
        return ResponseEntity.ok().build();
    }

    static boolean validSignature(String secret, byte[] body, String header) {
        if (secret == null || secret.isBlank() || header == null || !header.startsWith("sha256=")) return false;
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            byte[] expected = mac.doFinal(body);
            byte[] given = HexFormat.of().parseHex(header.substring(7));
            return MessageDigest.isEqual(expected, given);
        } catch (Exception e) {
            return false;
        }
    }
}

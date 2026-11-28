package com.distributoros.infrastructure.tally;

import com.distributoros.application.port.TallyClient;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.client.RestClient;

import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.URI;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * TallyPrime XML over HTTP (Tally's built-in server, default port 9000). Each business sets its own address;
 * the Tally PC is usually behind NAT, reached through a small relay or VPN. Every call re-checks the address
 * ({@link TallyUrlPolicy}) and redirects are not followed, so a saved address cannot be turned into a way
 * to reach internal services.
 */
public class HttpTallyClient implements TallyClient {
    private static final Pattern CREATED = Pattern.compile("<CREATED>(\\d+)</CREATED>");
    private static final Pattern ERRORS = Pattern.compile("<ERRORS>(\\d+)</ERRORS>");
    private static final Pattern LASTVCH = Pattern.compile("<LASTVCHID>(\\d+)</LASTVCHID>");
    private static final Pattern LINEERROR = Pattern.compile("<LINEERROR>(.*?)</LINEERROR>", Pattern.DOTALL);
    static final int MAX_RESPONSE_CHARS = 20 * 1024 * 1024;

    private final RestClient http;
    private final TallyUrlPolicy policy;

    public HttpTallyClient(TallyUrlPolicy policy) {
        this.policy = policy;
        SimpleClientHttpRequestFactory f = new SimpleClientHttpRequestFactory() {
            @Override
            protected void prepareConnection(HttpURLConnection c, String method) throws IOException {
                super.prepareConnection(c, method);
                c.setInstanceFollowRedirects(false);
            }
        };
        f.setConnectTimeout(5_000);
        f.setReadTimeout(30_000);
        this.http = RestClient.builder().requestFactory(f).build();
    }

    @Override
    public void checkUrl(String url) { policy.check(url); }

    private String call(String url, String body) {
        URI target = policy.check(url);
        String resp = http.post().uri(target).contentType(MediaType.TEXT_XML).body(body).retrieve().body(String.class);
        if (resp == null || resp.isBlank()) throw new IllegalStateException("Empty response from Tally");
        if (resp.length() > MAX_RESPONSE_CHARS) throw new IllegalStateException("Tally response too large");
        return resp;
    }

    @Override
    public String export(String url, String xmlRequest) { return call(url, xmlRequest); }

    @Override
    public String post(String url, String xmlEnvelope, String fallbackNumber) {
        String resp = call(url, xmlEnvelope);
        Matcher err = ERRORS.matcher(resp);
        if (err.find() && Integer.parseInt(err.group(1)) > 0) {
            Matcher le = LINEERROR.matcher(resp);
            throw new IllegalStateException("Tally rejected voucher: " + (le.find() ? le.group(1).trim() : "unknown error"));
        }
        Matcher c = CREATED.matcher(resp);
        if (!c.find() || Integer.parseInt(c.group(1)) < 1) {
            throw new IllegalStateException("Tally did not create the voucher");
        }
        Matcher id = LASTVCH.matcher(resp);
        return id.find() ? fallbackNumber + " (id " + id.group(1) + ")" : fallbackNumber;
    }
}

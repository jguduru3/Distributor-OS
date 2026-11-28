package com.distributoros.application.port;

/** TallyPrime XML over HTTP. The URL is per business (see TallySettings); mock mode ignores it. */
public interface TallyClient {
    /** Posts one voucher import envelope. Returns the Tally voucher id/number; throws on failure. */
    String post(String url, String xmlEnvelope, String fallbackNumber);

    /** Sends an Export (collection) request and returns Tally's XML response. */
    String export(String url, String xmlRequest);

    /** Throws IllegalArgumentException with a user-facing reason when the server must not call this URL. */
    void checkUrl(String url);
}

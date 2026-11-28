package com.distributoros.infrastructure.tally;

import java.net.Inet6Address;
import java.net.InetAddress;
import java.net.URI;
import java.net.UnknownHostException;

/**
 * Business owners type their Tally address, and the server calls it: without limits that is a server-side
 * request forgery hole (cloud metadata, internal services). Checked when saved and again before every call,
 * against the addresses the name resolves to at that moment.
 * <ul>
 *   <li>http/https only, no credentials in the URL</li>
 *   <li>never loopback, link-local (incl. 169.254.169.254 metadata), wildcard, multicast or Azure's 168.63.129.16</li>
 *   <li>private ranges (10/8, 172.16/12, 192.168/16, 100.64/10, fc00::/7) only with TALLY_ALLOW_PRIVATE_NETWORKS=true,
 *       for a Tally PC reached over a VPN</li>
 * </ul>
 */
public final class TallyUrlPolicy {
    private final boolean allowPrivate;

    public TallyUrlPolicy(boolean allowPrivate) { this.allowPrivate = allowPrivate; }

    public URI check(String url) {
        if (url == null || url.isBlank()) throw new IllegalArgumentException("Enter the Tally address, for example https://tally.example.com:9000");
        URI u;
        try {
            u = URI.create(url.trim());
        } catch (IllegalArgumentException e) {
            throw new IllegalArgumentException("That is not a valid web address");
        }
        if (!"http".equalsIgnoreCase(u.getScheme()) && !"https".equalsIgnoreCase(u.getScheme())) {
            throw new IllegalArgumentException("The Tally address must start with http:// or https://");
        }
        if (u.getHost() == null || u.getHost().isBlank()) throw new IllegalArgumentException("The Tally address has no host name");
        if (u.getUserInfo() != null) throw new IllegalArgumentException("Do not put a user name or password in the address");
        InetAddress[] addresses;
        try {
            addresses = InetAddress.getAllByName(u.getHost());
        } catch (UnknownHostException e) {
            throw new IllegalArgumentException("The Tally host name could not be found: " + u.getHost());
        }
        for (InetAddress a : addresses) {
            if (forbidden(a)) throw new IllegalArgumentException("That address is not allowed for Tally: " + u.getHost());
            if (!allowPrivate && isPrivate(a)) {
                throw new IllegalArgumentException("Private network addresses are turned off for Tally (TALLY_ALLOW_PRIVATE_NETWORKS)");
            }
        }
        return u;
    }

    static boolean forbidden(InetAddress a) {
        if (a.isLoopbackAddress() || a.isLinkLocalAddress() || a.isAnyLocalAddress() || a.isMulticastAddress()) return true;
        byte[] b = a.getAddress();
        // Azure platform endpoint (DNS, health, metadata wire server)
        return b.length == 4 && (b[0] & 0xff) == 168 && (b[1] & 0xff) == 63 && (b[2] & 0xff) == 129 && (b[3] & 0xff) == 16;
    }

    static boolean isPrivate(InetAddress a) {
        if (a.isSiteLocalAddress()) return true; // 10/8, 172.16/12, 192.168/16
        byte[] b = a.getAddress();
        if (b.length == 4) return (b[0] & 0xff) == 100 && (b[1] & 0xc0) == 64; // 100.64/10 carrier-grade NAT
        return a instanceof Inet6Address && (b[0] & 0xfe) == 0xfc; // fc00::/7 unique local
    }
}

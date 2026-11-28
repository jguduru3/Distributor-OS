package com.distributoros.infrastructure.security;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Tokens are stateless, so a removed user would otherwise keep access until the token expires.
 * Each request checks the user is still active in the same tenant with the same role, cached for TTL_MS,
 * so access is revoked within that time at a cost of one indexed lookup per user per TTL.
 */
@Component
public class UserStatusCache {
    static final long TTL_MS = 30_000;
    private record Entry(boolean active, long tenantId, String role, long at) {}

    private final JdbcClient db;
    private final Map<Long, Entry> cache = new ConcurrentHashMap<>();

    public UserStatusCache(JdbcClient db) { this.db = db; }

    public boolean isValid(long userId, long tenantId, String role) {
        long now = System.currentTimeMillis();
        Entry e = cache.get(userId);
        if (e == null || now - e.at > TTL_MS) {
            e = db.sql("SELECT active, tenant_id, role FROM users WHERE id = :id").param("id", userId)
                    .query((rs, i) -> new Entry(rs.getBoolean(1), rs.getLong(2), rs.getString(3), now))
                    .optional().orElse(new Entry(false, -1, "", now));
            cache.put(userId, e);
        }
        return e.active && e.tenantId == tenantId && e.role.equals(role);
    }

    /** Call after deactivating or changing a user so this replica stops honouring the old token at once. */
    public void forget(long userId) { cache.remove(userId); }

    @Scheduled(fixedDelay = 300_000)
    void evict() {
        long now = System.currentTimeMillis();
        cache.values().removeIf(e -> now - e.at > TTL_MS);
    }
}

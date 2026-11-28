package com.distributoros.infrastructure.security;

import com.distributoros.application.config.AppProperties;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Sliding-window limiter. Callers limit per (ip, email) and separately per email, so rotating the client IP
 * does not give unlimited guesses at one account. Memory is bounded: past MAX_KEYS, expired keys are evicted
 * and, if still full, the table is cleared (fails open for a moment rather than exhausting the heap).
 * Single-replica scope; put Front Door/WAF in front for global limits.
 */
@Component
public class LoginRateLimiter {
    private static final long WINDOW_MS = 5 * 60 * 1000L;
    static final int MAX_KEYS = 100_000;
    private final Map<String, Deque<Long>> hits = new ConcurrentHashMap<>();
    private final int limit;

    public LoginRateLimiter(AppProperties props) {
        this.limit = Math.max(1, props.loginRateLimitPer5min());
    }

    /** Uses the configured per-5-minute limit. */
    public boolean allow(String key) { return allow(key, limit); }

    /** Account-wide limit: generous enough that one office behind NAT is not locked out, low enough to stop guessing. */
    public boolean allowAccount(String email) { return allow("acct|" + email, limit * 5); }

    public boolean allow(String key, int max) {
        if (hits.size() >= MAX_KEYS) {
            evict();
            if (hits.size() >= MAX_KEYS) hits.clear();
        }
        long now = System.currentTimeMillis();
        Deque<Long> q = hits.computeIfAbsent(key, k -> new ArrayDeque<>());
        synchronized (q) {
            while (!q.isEmpty() && now - q.peekFirst() > WINDOW_MS) q.pollFirst();
            if (q.size() >= max) return false;
            q.addLast(now);
            return true;
        }
    }

    public void reset(String key) { hits.remove(key); }

    @Scheduled(fixedDelay = 60_000)
    void evict() {
        long now = System.currentTimeMillis();
        hits.entrySet().removeIf(e -> {
            synchronized (e.getValue()) {
                Long last = e.getValue().peekLast();
                return last == null || now - last > WINDOW_MS;
            }
        });
    }
}

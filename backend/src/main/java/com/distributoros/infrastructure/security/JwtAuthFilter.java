package com.distributoros.infrastructure.security;

import jakarta.servlet.FilterChain;
import org.slf4j.MDC;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.List;

public class JwtAuthFilter extends OncePerRequestFilter {
    private final JwtService jwt;
    private final UserStatusCache users;

    public JwtAuthFilter(JwtService jwt, UserStatusCache users) { this.jwt = jwt; this.users = users; }

    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        String h = req.getHeader("Authorization");
        if (h != null && h.startsWith("Bearer ")) {
            jwt.verify(h.substring(7).trim())
                    // removed, moved or re-roled users lose access within UserStatusCache.TTL_MS
                    .filter(u -> users.isValid(u.userId(), u.tenantId(), u.role()))
                    .ifPresent(u -> {
                        MDC.put("tid", Long.toString(u.tenantId())); // removed by RequestIdFilter
                        var auth = new UsernamePasswordAuthenticationToken(u, null,
                                List.of(new SimpleGrantedAuthority("ROLE_" + u.role())));
                        SecurityContextHolder.getContext().setAuthentication(auth);
                    });
        }
        chain.doFilter(req, res);
    }
}

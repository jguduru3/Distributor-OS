# Test report (28 Nov 2026)

First full local run: the Java backend was compiled, started and tested for the first time, and the whole
stack was driven in a real browser. Machine: Windows 10, JDK 21, Node 24, Postgres 16 (no Docker), Chrome.

## Results

| Suite | Result |
| --- | --- |
| Backend unit tests (parser, Tally XML/masters, media parsing, webhook HMAC, architecture rules, production guard) | 20/20 pass |
| Backend integration tests against Postgres 16 (order flow, credit hold, back-order, concurrency races, webhook, operations, security hardening, integration reliability) | 24/24 pass |
| Frontend (Vitest) | 40/40 pass; `tsc` and production build clean |
| Playwright end to end, real API + web app, demo data (desktop story + every module on desktop and phone) | 21/21 pass |
| API log during the end-to-end run | No errors |

The 2026-11-24 SQL, pgbench and k6 work (see git history) was not repeated here: no Docker or k6 on this machine.
Those suites still run in CI.

## Bugs found and fixed

| # | Where | Problem | Fix |
| --- | --- | --- | --- |
| 1 | Backend tests | Test suite did not compile (`MediaReader` tests in the wrong package) | Moved to `infrastructure.media` |
| 2 | Backend tests | Two tests parsed error responses (JSON objects) as lists | `getStatus()` helper |
| 3 | Sales orders | "Dispatch & invoice" stayed disabled forever when orders loaded before the vehicle list (race) | Row falls back to the first vehicle until one is picked |
| 4 | Phone "More" sheet | Tapping the module already open left the sheet stuck over the screen | Sheet closes on any module tap |
| 5 | Tally sync | Purchase vouchers got the receipt prefix `RC/` | `PU/` for purchases |
| 6 | E2E suite | Selectors out of date with the UI (merged reply/simulate box, renamed buttons, phone navigation, ambiguous labels) | Updated; phone-aware `login`/`nav` helpers |

## Security and production hardening

| Area | Change |
| --- | --- |
| Tenant isolation | Batch lookups in stock adjust/transfer were not tenant-scoped (another tenant's batch number, expiry and MRP could be copied by id) |
| Roles | Delivery staff could read dashboard revenue, customer credit and inventory through the API; now 403 |
| Inbox scope | Salespeople could open, reply to, confirm or ignore other salespeople's chats by id; now 404, matching their list |
| Token revocation | Deactivated, moved or re-roled users kept access until their token expired (12 h); now within 30 s, immediately on the replica that deactivates |
| Login limiting | Per-account limit added (IP rotation no longer gives unlimited guesses); limiter memory bounded; nginx only trusts private ingress hops for the client IP |
| Tally | One deployment-wide Tally connection could be used by every tenant (post into or pull another business's books); now limited to `TALLY_TENANT_IDS` |
| Fail-fast config | `APP_ENV=production` refuses to start with dev JWT secret, simulator, Swagger, default DB password, non-TLS DB, demo data or local blob storage. Simulator and Swagger now default off |
| Deploy | A fork pull request from a branch named `main` could trigger a production deploy; automatic deploys reset WhatsApp/Tally to mock. Both fixed |
| Errors and logs | 405/415 etc. no longer reported as 500; request id (`X-Request-Id`) on every log line and in 500 responses; tenant id on log lines; Tally connection details no longer returned to clients |
| Health | Readiness includes the database |
| Database | V3 adds indexes for credit exposure, payments, salesperson filters, conversations and reorder suggestions |
| Web | HSTS, Permissions-Policy, COOP headers; nginx runs as non-root; React error boundary instead of a blank page |

## Integration reliability (V4)

| Area | Before | Now |
| --- | --- | --- |
| WhatsApp webhook | Media download and Azure AI ran inside Meta's request; errors were swallowed, so slow calls or failures lost messages | Verify signature, store raw payload, return 200. `wa_inbound` is processed right after on a worker thread, retried with backoff (6 tries), reclaimed if a worker dies; raw payloads purged after 30 days. A bad message is skipped without blocking the rest of the payload |
| Outgoing WhatsApp | Sent once after commit on the request thread; failures only logged | Written to `wa_outbox` in the business transaction, sent after commit off the request thread, retried with backoff (8 tries, up to 1 h apart), reclaimed if a worker dies. Businesses without a WhatsApp number are marked `SKIPPED`. At-least-once: a crash just after Meta accepts can repeat one message |
| Media download | No timeouts, unbounded size | 5 s connect / 30 s read, 16 MB cap, https only |
| Tally sync | One transaction and row locks held across up to 50 HTTP posts (30 s each) | Claim a batch in one statement (`POSTING` + 30 min lease), post with no transaction open, record each result; expired leases return to the queue |

Covered by `ReliabilityIT`: WhatsApp outage then retry (sent exactly twice: one failure, one success), late duplicate dispatch sends nothing, unprocessable webhook kept and retried, dead worker's payload recovered, two racing Tally syncs post 30 vouchers exactly once, dead Tally worker's voucher requeued.

## Still open before enterprise go-live

| Item | Why it matters |
| --- | --- |
| Postgres network access (`infra/main.bicep`) | Firewall allows all Azure services and the app logs in as the server admin. Move to VNet integration / private endpoint and a least-privilege app role |
| Queue monitoring | `FAILED` rows in `wa_inbound` and `wa_outbox` are logged as errors but have no screen yet; alert on those log lines (Log Analytics) or add an admin view |
| Per-tenant Tally settings | Connection, company and ledger names should live on the tenant so several businesses can each connect their own Tally |
| Rate limits across replicas | Limiter is per replica; use Front Door/WAF or a shared store at scale |
| Logs | Plain text; Spring Boot 3.4+ adds built-in JSON logs |
| Image and action pinning | Base images pinned by tag, GitHub Actions by version; pin by digest/SHA for supply-chain policy |
| Signup | No email verification; keep `SIGNUP_ENABLED=false` until added |

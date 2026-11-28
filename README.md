# DistributorOS

Wholesale distribution operating system: WhatsApp order capture (text, voice notes, photos), live stock reservation
across godowns with batch/expiry, customer pricing, credit limits and drug licences, purchases and goods receipt,
collections, live field and delivery tracking, and two-way Tally integration.

## Repository layout

```
distributoros/
├── backend/            Spring Boot API (Java 21) - clean architecture, see backend/README.md
├── frontend/           React web app (TypeScript, Vite) - feature folders, see frontend/README.md
├── infra/              Azure Bicep: Container Apps, PostgreSQL Flexible Server, Blob Storage, ACR, Log Analytics
├── tests/
│   ├── e2e/            Playwright end-to-end suite (desktop and phone)
│   └── load/           k6 stress test per module, pgbench concurrency checks
├── scripts/            SQL verification tools used by CI
├── docs/               Client walkthrough, demo guide, UI previews
├── .github/workflows/  CI (tests, SQL checks, E2E, load) and deploy to Azure (OIDC)
└── docker-compose.yml  Full stack locally: Postgres, Azurite, API, web
```

| Part | Stack |
| --- | --- |
| `backend/` | Spring Boot 3.3, Java 21, Spring JDBC, Flyway, Postgres 16, JWT auth with roles |
| `frontend/` | React 18 + TypeScript + Vite, served by nginx, which also proxies `/api` |

## Run locally

```bash
docker compose up --build
# open http://localhost:8080
```

Demo logins (password `Demo@1234`): `owner@demo.in`, `accounts@demo.in`, `amit@demo.in` (sales), `raju@demo.in` (delivery).
Pharma demo (batches, expiry, licences, cold room): `owner@pharma.demo.in`, `sales@pharma.demo.in`.
The demo tenant and data load only when `FLYWAY_LOCATIONS` includes `classpath:db/demo`.

Without Docker: run Postgres 16 with a `dos` database, then `cd backend && mvn spring-boot:run` and
`cd frontend && npm install && npm run dev` (Vite proxies `/api` to port 8080).

## Interface

Built on the Better Analytics design system: Plus Jakarta Sans (bundled), Better Analytics blue for actions and data, glass panels over a quiet ambient background, pill controls and soft depth. Light, dark or follow-the-device appearance (switch in the top bar).

| Screen size | Layout |
| --- | --- |
| Desktop (over 1100px) | Glass sidebar grouped as Operate / Money / Admin, sticky top bar with breadcrumb, appearance switch and account menu |
| Tablet (821-1100px) | Sidebar collapses to an icon rail; charts stack |
| Phone (820px and under) | Top bar with business name, bottom tab bar (four main modules + More sheet), tables reflow into cards, WhatsApp inbox opens as list then chat, forms open as bottom sheets |

Previews: `docs/ui/desktop.png`, `docs/ui/tablet.png`, `docs/ui/phone.png`.

## Roles

| Role | Can do |
| --- | --- |
| OWNER | Everything, including credit overrides, products and users |
| ACCOUNTANT | Orders, dispatch, payments, customers' credit, stock adjustments, Tally |
| SALES | WhatsApp inbox (own customers), create orders, payments, reminders, visits |
| DELIVERY | Pack, dispatch, deliver with photo proof |

## How the core rules work

- **Stock reservation:** confirming an order locks the customer row, then each stock row in product-id order, and
  reserves only what is free. Any shortfall becomes back-order. Dispatch consumes reserved stock; cancel releases it.
- **Credit:** exposure = unpaid invoices + open orders. An order that takes exposure over the limit returns
  `422 CREDIT_HOLD` unless the owner sends `overrideCredit: true` (logged).
- **Payments:** clear the oldest bills first. `idempotencyKey` makes double taps and retries count once.
- **Godowns and batches:** stock is held per item per godown. Batch-tracked items reserve first-expiry-first-out and
  never sell expired stock. Items marked as needing a licence can't be sold to customers with a missing or expired
  drug licence.
- **Purchases:** reorder suggestions → purchase order → WhatsApp to supplier → goods receipt (with batch and expiry) →
  stock in and a Purchase voucher for Tally.
- **Tally:** invoices and receipts are written to `tally_outbox` in the same transaction as the business change and
  posted by `POST /api/tally/sync` or the scheduled worker (`TALLY_AUTO_SYNC=true`), using `FOR UPDATE SKIP LOCKED`.
- **WhatsApp:** `POST /api/webhooks/whatsapp` checks Meta's `X-Hub-Signature-256` HMAC, stores the payload in `wa_inbound`
  and returns 200; a worker then downloads voice notes and photos to Blob Storage, reads them and drafts the order
  (retried with backoff, de-duplicated by message id). Outgoing messages are written to `wa_outbox` in the same
  transaction as the business change and sent after commit, with retries.

## Configuration

| Variable | Default | Notes |
| --- | --- | --- |
| `DATABASE_URL`, `DATABASE_USER`, `DATABASE_PASSWORD` | local Postgres | Azure adds `?sslmode=require` |
| `APP_ENV` | `dev` | `production` refuses to start with development defaults (dev JWT secret, simulator on, Swagger on, default DB password, no `sslmode=require`, demo data, local blob storage). Bicep sets it unless demo data is loaded |
| `JWT_SECRET` | dev value | 32+ characters in production |
| `WHATSAPP_MODE` | `mock` | `cloud` needs `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_APP_SECRET`, `WHATSAPP_VERIFY_TOKEN` |
| `TALLY_MODE` | `mock` | `http` posts XML to `TALLY_URL` (TallyPrime port 9000 through a relay or VPN) |
| `TALLY_TENANT_IDS` | empty | With `TALLY_MODE=http`, the tenant ids allowed to use that Tally connection (it belongs to one business). Others get `409 TALLY_NOT_CONNECTED` and their vouchers stay queued |
| `BLOB_MODE` | `local` | `azure` uses `AZURE_STORAGE_CONNECTION_STRING` or `AZURE_STORAGE_ACCOUNT_URL` + managed identity |
| `SIMULATE_ENABLED` | `false` | Lets users inject test WhatsApp messages; docker compose turns it on for local use |
| `SWAGGER_ENABLED` | `false` | API docs at `/swagger-ui.html` |
| `LOGIN_RATE_LIMIT` | `10` | Attempts per IP and email per 5 minutes; each account also allows 5× this across all IPs |
| `SIGNUP_ENABLED` | `false` | Lets new businesses create an account |
| `AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION`, `AZURE_SPEECH_LANGUAGE` | off | Voice-note transcription (Bicep creates the resource) |
| `AZURE_VISION_ENDPOINT`, `AZURE_VISION_KEY` | off | Reading photos of handwritten order lists |
| `WHATSAPP_REMINDER_TEMPLATE`, `WHATSAPP_DISPATCH_TEMPLATE`, `WHATSAPP_PO_TEMPLATE` | plain text | Approved Meta templates for messages outside the 24-hour window |
| `TALLY_PURCHASE_LEDGER`, `TALLY_INPUT_CGST_LEDGER`, `TALLY_INPUT_SGST_LEDGER`, `TALLY_DEBTORS_GROUP` | see application.yml | Tally ledger names |

## Deploy to Azure

1. Create an Entra app registration with a federated credential for this GitHub repo (environment `production`),
   and give it Contributor and User Access Administrator on the target resource group.
2. Repository variables: `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `AZURE_RG`, `AZURE_LOCATION`
   (e.g. `centralindia`), `APP_PREFIX` (e.g. `dosprod`).
3. Repository secrets: `POSTGRES_ADMIN_PASSWORD`, `JWT_SECRET`, and the three `WHATSAPP_*` values when going live.
4. Push to `main`. When CI passes, **Deploy to Azure** creates the platform, builds both images in ACR, deploys the
   two container apps and smoke-tests the URL. Run it manually to load demo data or switch WhatsApp and Tally to live.
5. In Meta's WhatsApp settings, set the webhook to the `whatsappWebhookUrl` shown in the deploy summary and set the
   tenant's `wa_phone_number_id` in the `tenants` table.

The API has internal ingress only; the public web app proxies `/api`. Blob Storage has shared keys disabled and is
reached through the app's managed identity.

## Tests

```bash
cd backend && mvn verify            # unit + Testcontainers integration + concurrency tests (needs Docker)
cd frontend && npm test             # 40 component and logic tests
# No Docker? Point the integration tests at an empty Postgres 16 database instead of Testcontainers:
TEST_DATABASE_URL=jdbc:postgresql://localhost:5432/dos_test TEST_DATABASE_USER=dos mvn verify
# Playwright with an installed browser instead of its download: PW_CHANNEL=chrome (or msedge) BASE_URL=... npx playwright test
bash tests/load/pgbench/run.sh      # DB concurrency invariants (needs a migrated + seeded "dos" database)
python3 scripts/check_sql.py backend/src/main/java postgresql://...           # PREPAREs every SQL statement
python3 scripts/check_dynamic_sql.py backend/src/main/java postgresql://...   # and every assembled variant
docker compose up -d --wait && (cd tests/e2e && npm ci && npx playwright test) && for s in tests/load/k6/*.js; do k6 run $s; done
```

See `TEST-REPORT.md` for what has been run and what runs in CI.

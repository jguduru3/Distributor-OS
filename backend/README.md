# DistributorOS API (backend)

Spring Boot 3.3 on Java 21, PostgreSQL 16 with Flyway, Spring JDBC (`JdbcClient`), JWT security.

## Clean architecture

Source dependencies point **inwards only**. `ArchitectureTest` (ArchUnit) fails the build if a class breaks the rule.

```
        web  ─┐
              ├──►  application  ──►  domain
infrastructure┘         ▲
      │                 │ implements ports
      └─────────────────┘
```

```
src/main/java/com/distributoros/
├── DistributorOsApplication.java
├── domain/                     Business rules. Plain Java: no Spring, no I/O.
│   ├── inbox/OrderParser       Reads "1.5 wire - 20 coil" style WhatsApp lines into items and quantities
│   └── shared/Money            Rupee rounding and GST arithmetic
├── application/                Use cases and the ports they need.
│   ├── port/                   WhatsAppClient, TallyClient, BlobStorage, OutboundMessage (interfaces)
│   ├── orders/OrderService     Confirm, pack, dispatch, deliver, cancel; stock reservation; invoices
│   ├── inventory/StockService  Free stock, godown transfers, FEFO batch picking, adjustments
│   ├── customers/              CreditService (limits, holds, licences), PricingService (tiers, special rates)
│   ├── collections/            PaymentService (oldest-bill-first allocation, idempotent receipts)
│   ├── purchases/              PurchaseService (POs, goods receipt, reorder suggestions)
│   ├── inbox/InboxService      WhatsApp message -> draft order -> confirmed order
│   ├── tally/                  TallySyncService (voucher outbox), TallyPullService (masters), format/ (Tally XML)
│   ├── messaging/              OutboundMessageSender (sends WhatsApp after the transaction commits)
│   ├── config/AppProperties    Typed application settings
│   └── shared/                 ApiException, AuthUser, Activity log, DocNumbers
├── infrastructure/             Adapters and framework wiring.
│   ├── whatsapp/               Meta Cloud API client + mock
│   ├── tally/                  TallyPrime HTTP client + mock
│   ├── storage/                Azure Blob and local-disk storage
│   ├── media/                  Azure AI Speech / Vision reader for voice notes and photos
│   ├── security/               JWT, filter, rate limiter, Spring Security config
│   └── config/                 Chooses real or mock adapters, storage beans
└── web/                        REST controllers per module + WhatsApp webhook + error handler
    auth · inbox · orders · inventory · purchases · customers · collections · field · tally · dashboard · files · shared
```

| Layer | May depend on | Examples |
| --- | --- | --- |
| domain | nothing | `OrderParser`, `Money` |
| application | domain | `OrderService`, `TallyClient` (port) |
| infrastructure | application, domain | `CloudApiWhatsAppClient implements WhatsAppClient` |
| web | application, domain, infrastructure | `OrderController` |

Notes
- Use cases use Spring's `@Service` / `@Transactional` and `JdbcClient` directly rather than a repository layer per table. This keeps SQL visible and transactions explicit; every statement is PREPAREd against a real schema in CI (`scripts/check_sql.py`).
- Read-only screens (dashboard, field tracking, lists) query the database from their controllers as read models.

## Tests

```
src/test/java/com/distributoros/
├── ArchitectureTest             dependency rule
├── domain/inbox/OrderParserTest
├── infrastructure/tally/        Tally XML + master parsing, media parsing
├── web/inbox/WebhookSignatureTest
└── *IT                          Testcontainers Postgres: order flow, concurrency, webhook, operations
```

```bash
mvn verify            # unit + integration tests (Docker needed for Testcontainers)
mvn spring-boot:run   # API on :8080 (Postgres "dos" database on localhost)
```

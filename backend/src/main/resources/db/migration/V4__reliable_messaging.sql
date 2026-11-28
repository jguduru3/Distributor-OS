-- Reliable integrations: every external call is driven from a durable queue row, claimed with a short
-- atomic UPDATE (status + locked_until) instead of a row lock held across the network call. A crashed
-- worker's claim expires and the row is retried. Safe with several API replicas.

-- ---------- WhatsApp webhook: store first, acknowledge Meta, process afterwards ----------
CREATE TABLE wa_inbound (
  id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  payload         TEXT NOT NULL,                          -- raw body, signature already verified
  status          TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING','PROCESSING','DONE','FAILED')),
  attempts        INT NOT NULL DEFAULT 0,
  next_attempt_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  locked_until    TIMESTAMPTZ,
  last_error      TEXT,
  received_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
  processed_at    TIMESTAMPTZ
);
CREATE INDEX ix_wa_inbound_due ON wa_inbound (next_attempt_at) WHERE status = 'PENDING';
CREATE INDEX ix_wa_inbound_stuck ON wa_inbound (locked_until) WHERE status = 'PROCESSING';

-- ---------- WhatsApp sends: written in the business transaction, sent after commit, retried ----------
CREATE TABLE wa_outbox (
  id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  tenant_id       BIGINT NOT NULL REFERENCES tenants(id),
  message_id      BIGINT REFERENCES messages(id),          -- thread message, when the send belongs to a chat
  to_phone        TEXT NOT NULL,
  body            TEXT NOT NULL,
  template        TEXT,
  template_params TEXT,                                    -- JSON array of strings
  status          TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING','SENDING','SENT','FAILED','SKIPPED')),
  attempts        INT NOT NULL DEFAULT 0,
  next_attempt_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  locked_until    TIMESTAMPTZ,
  last_error      TEXT,
  wa_message_id   TEXT,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  sent_at         TIMESTAMPTZ
);
CREATE INDEX ix_wa_outbox_due ON wa_outbox (next_attempt_at) WHERE status = 'PENDING';
CREATE INDEX ix_wa_outbox_stuck ON wa_outbox (locked_until) WHERE status = 'SENDING';
CREATE INDEX ix_wa_outbox_tenant ON wa_outbox (tenant_id, created_at DESC);

-- ---------- Tally: claim vouchers, post with no transaction open, then record the result ----------
ALTER TABLE tally_outbox DROP CONSTRAINT tally_outbox_status_check;
ALTER TABLE tally_outbox ADD CONSTRAINT tally_outbox_status_check CHECK (status IN ('PENDING','POSTING','POSTED','FAILED'));
ALTER TABLE tally_outbox ADD COLUMN locked_until TIMESTAMPTZ;
CREATE INDEX ix_outbox_posting ON tally_outbox (locked_until) WHERE status = 'POSTING';

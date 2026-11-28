-- Each business connects its own Tally. Blank ledger names fall back to the deployment defaults (TALLY_* settings).
ALTER TABLE tenants
  ADD COLUMN tally_url               TEXT,
  ADD COLUMN tally_company           TEXT,
  ADD COLUMN tally_sales_ledger      TEXT,
  ADD COLUMN tally_cgst_ledger       TEXT,
  ADD COLUMN tally_sgst_ledger       TEXT,
  ADD COLUMN tally_bank_ledger       TEXT,
  ADD COLUMN tally_purchase_ledger   TEXT,
  ADD COLUMN tally_input_cgst_ledger TEXT,
  ADD COLUMN tally_input_sgst_ledger TEXT,
  ADD COLUMN tally_debtors_group     TEXT,
  ADD COLUMN tally_updated_at        TIMESTAMPTZ;

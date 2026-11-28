-- Indexes for lookups that previously scanned whole tables as data grows.
-- Plain CREATE INDEX (Flyway runs each migration in a transaction). On a large live database, create these
-- by hand with CREATE INDEX CONCURRENTLY first; IF NOT EXISTS then makes this migration a no-op.

-- credit exposure, customer list and dashboard credit risk look up open bills by customer alone
CREATE INDEX IF NOT EXISTS ix_invoices_customer_open ON invoices (customer_id) WHERE paid < amount;

-- collections this month / today, and a customer's payment history
CREATE INDEX IF NOT EXISTS ix_payments_tenant_received ON payments (tenant_id, received_at DESC);
CREATE INDEX IF NOT EXISTS ix_payments_customer ON payments (customer_id);

-- salespeople see their own customers (inbox, customers, collections)
CREATE INDEX IF NOT EXISTS ix_customers_salesperson ON customers (tenant_id, salesperson_id);

-- salesperson month-to-date on the dashboard
CREATE INDEX IF NOT EXISTS ix_orders_salesperson ON sales_orders (tenant_id, salesperson_id, created_at DESC);

-- inbound WhatsApp messages find the customer's open conversation
CREATE INDEX IF NOT EXISTS ix_conv_customer ON conversations (customer_id);

-- reorder suggestions subtract what is already on order per item
CREATE INDEX IF NOT EXISTS ix_po_lines_product ON po_lines (product_id);

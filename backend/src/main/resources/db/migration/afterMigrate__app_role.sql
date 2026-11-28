-- Flyway callback (runs after every migrate, not a versioned migration).
-- When DB_APP_USER is set, the app connects as that role: rows only (select/insert/update/delete), no DDL,
-- no access to the migration history. Migrations keep running as the admin (SPRING_FLYWAY_USER).
-- Re-running keeps the password and grants current, including for tables added by new migrations.
DO $do$
DECLARE
  app  text := '${appDbUser}';
  pass text := $pw$${appDbPassword}$pw$;
BEGIN
  IF app = '' THEN
    RETURN;
  END IF;
  IF length(pass) < 16 THEN
    RAISE EXCEPTION 'DB_APP_PASSWORD must be at least 16 characters';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = app) THEN
    EXECUTE format('CREATE ROLE %I LOGIN PASSWORD %L', app, pass);
  ELSE
    EXECUTE format('ALTER ROLE %I LOGIN PASSWORD %L', app, pass);
  END IF;
  EXECUTE format('GRANT CONNECT ON DATABASE %I TO %I', current_database(), app);
  EXECUTE format('GRANT USAGE ON SCHEMA public TO %I', app);
  EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO %I', app);
  EXECUTE format('GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO %I', app);
  EXECUTE format('REVOKE ALL ON TABLE flyway_schema_history FROM %I', app);
END
$do$;

# KIX Store database source

## Migration history

The migration files in `migrations/` are aligned to the version IDs recorded by the connected KIX Store Supabase project as of 2026-12-28. The five historical SQL migrations missing from the repository were restored from the production `supabase_migrations.schema_migrations.statements` ledger, and four existing files were renamed to their exact recorded version IDs.

The new file `20261228170000_kix_rls_and_transfer_hardening.sql` is a proposed follow-up migration. It has **not** been applied to the live database. Review and test it in a separate Supabase development project before applying it to production.

## Supplier catalog seed

`seed/20261105_supplier_catalog.sql` is product seed data, not a schema migration. It was moved out of `migrations/` so a schema migration replay does not silently insert supplier products. Run it only as a separately reviewed seed operation after the category catalog is ready.

## Production safety

- Do not commit production data, customer records, access tokens, or service-role credentials.
- Do not apply migrations to production until the complete migration sequence has been reviewed and tested.
- The live project contains real customer/order data. Use a development branch or separate test project for destructive or behavior-changing tests.

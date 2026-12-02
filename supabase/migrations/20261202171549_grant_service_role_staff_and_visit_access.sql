-- Restore trusted Edge Function access to staff administration and visit tracking.
-- RLS remains enabled; these grants are only for the server-side service_role.
grant select, insert, update, delete on table public.store_staff to service_role;
grant insert on table public.store_visit_events to service_role;

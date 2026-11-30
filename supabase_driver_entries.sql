create table if not exists public.driver_entries (
    id text primary key,
    user_id text not null,
    entry_type text not null,
    content text not null check (char_length(content) <= 1000),
    created_at timestamptz not null default now()
);

create index if not exists driver_entries_user_created_idx
    on public.driver_entries (user_id, created_at desc);

alter table public.driver_entries enable row level security;
revoke all on table public.driver_entries from anon, authenticated;
grant all on table public.driver_entries to service_role;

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

create table if not exists public.owner_records (
    id text primary key,
    user_id text not null,
    record_type text not null,
    payload jsonb not null,
    created_at timestamptz not null default now()
);

create index if not exists owner_records_user_created_idx
    on public.owner_records (user_id, created_at desc);

alter table public.owner_records enable row level security;
revoke all on table public.owner_records from anon, authenticated;
grant all on table public.owner_records to service_role;

create table if not exists public.driver_finance (
    id text primary key,
    user_id text not null,
    record_type text not null check (record_type in ('revenue', 'expense')),
    category text not null,
    amount numeric(12, 2) not null check (amount >= 0),
    day date not null,
    note text not null default '',
    created_at timestamptz not null default now()
);

create index if not exists driver_finance_user_day_idx
    on public.driver_finance (user_id, day desc, created_at desc);

alter table public.driver_finance enable row level security;
revoke all on table public.driver_finance from anon, authenticated;
grant all on table public.driver_finance to service_role;

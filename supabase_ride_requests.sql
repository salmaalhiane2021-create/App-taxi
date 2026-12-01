create table if not exists public.ride_requests (
    id text primary key,
    traveller_user_id text not null default 'anonymous',
    origin_city text not null,
    destination_city text not null,
    pickup_point text not null,
    dropoff_point text not null,
    taxi_type text not null check (taxi_type in ('Petit taxi', 'Grand taxi')),
    passenger_count integer not null check (passenger_count between 1 and 8),
    fare_mad numeric(12, 2) not null check (fare_mad >= 0),
    payment text not null,
    status text not null default 'pending',
    driver_user_id text,
    created_at timestamptz not null default now(),
    accepted_at timestamptz,
    started_at timestamptz,
    completed_at timestamptz,
    cancelled_at timestamptz
);

alter table public.ride_requests
    add column if not exists traveller_user_id text not null default 'anonymous',
    add column if not exists started_at timestamptz,
    add column if not exists completed_at timestamptz,
    add column if not exists cancelled_at timestamptz;

alter table public.ride_requests drop constraint if exists ride_requests_status_check;
update public.ride_requests set status = 'pending' where status = 'open';
update public.ride_requests
set status = 'in_progress', started_at = coalesce(started_at, accepted_at)
where status = 'accepted';
alter table public.ride_requests alter column status set default 'pending';
alter table public.ride_requests
    add constraint ride_requests_status_check
    check (status in ('pending', 'accepted', 'in_progress', 'completed', 'cancelled'));

create index if not exists ride_requests_pending_route_idx
    on public.ride_requests (origin_city, destination_city, taxi_type, created_at desc)
    where status = 'pending';

create index if not exists ride_requests_traveller_created_idx
    on public.ride_requests (traveller_user_id, created_at desc);

create index if not exists ride_requests_driver_active_idx
    on public.ride_requests (driver_user_id, started_at desc)
    where status = 'in_progress';

alter table public.ride_requests enable row level security;
revoke all on table public.ride_requests from anon, authenticated;
grant all on table public.ride_requests to service_role;

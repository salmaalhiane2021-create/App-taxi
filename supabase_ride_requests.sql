create table if not exists public.ride_requests (
    id text primary key,
    origin_city text not null,
    destination_city text not null,
    pickup_point text not null,
    dropoff_point text not null,
    taxi_type text not null check (taxi_type in ('Petit taxi', 'Grand taxi')),
    passenger_count integer not null check (passenger_count between 1 and 8),
    fare_mad numeric(12, 2) not null check (fare_mad >= 0),
    payment text not null,
    status text not null default 'open' check (status in ('open', 'accepted', 'cancelled', 'completed')),
    driver_user_id text,
    created_at timestamptz not null default now(),
    accepted_at timestamptz
);

create index if not exists ride_requests_open_destination_idx
    on public.ride_requests (destination_city, taxi_type, created_at desc)
    where status = 'open';

alter table public.ride_requests enable row level security;
revoke all on table public.ride_requests from anon, authenticated;
grant all on table public.ride_requests to service_role;

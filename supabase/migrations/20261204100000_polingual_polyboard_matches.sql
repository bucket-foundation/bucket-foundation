create schema if not exists bucket;

create table if not exists bucket.polyboard_matches (
  id         uuid        primary key,
  code       text        not null unique check (code ~ '^[0-9A-HJKMNP-TV-Z]{6}$'),
  creator_id uuid        not null,
  langs      text[]      not null check (cardinality(langs) between 2 and 4),
  size       int         not null default 11 check (size in (11, 15)),
  seats      int         not null default 2 check (seats between 2 and 4),
  player_ids uuid[]      not null check (cardinality(player_ids) between 1 and 4),
  players    jsonb       not null default '[]'::jsonb,
  board      jsonb       not null default '{}'::jsonb,
  bag        text[]      not null default '{}',
  racks      jsonb       not null default '{}'::jsonb,
  turn       int         not null default 0 check (turn between 0 and 3),
  passes     int         not null default 0 check (passes >= 0),
  status     text        not null default 'waiting' check (status in ('waiting', 'playing', 'done')),
  moves      jsonb       not null default '[]'::jsonb,
  version    bigint      not null default 1,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists polyboard_matches_players_idx on bucket.polyboard_matches using gin (player_ids);
create index if not exists polyboard_matches_updated_idx on bucket.polyboard_matches (updated_at desc);

alter table bucket.polyboard_matches enable row level security;
revoke all on bucket.polyboard_matches from anon, authenticated;

create or replace function bucket.delete_polyboard_user(p_user uuid)
returns int language plpgsql security definer set search_path = bucket as $$
declare
  n int;
begin
  delete from bucket.polyboard_matches where p_user = any (player_ids);
  get diagnostics n = row_count;
  delete from bucket.lobby_limits where bucket_key like 'polyboard:%' || p_user::text;
  return n;
end $$;

revoke execute on function bucket.delete_polyboard_user(uuid) from public, anon, authenticated;

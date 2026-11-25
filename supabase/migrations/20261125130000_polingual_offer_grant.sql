alter table bucket.polingual_offer_used drop constraint if exists polingual_offer_used_offer_check;
alter table bucket.polingual_offer_used add constraint polingual_offer_used_offer_check check (offer in ('winback', 'cancel50', 'close25'));

create table if not exists bucket.polingual_offer_grant (
  user_id    uuid        not null,
  offer      text        not null check (offer in ('cancel50')),
  granted_at timestamptz not null default now(),
  primary key (user_id, offer)
);

alter table bucket.polingual_offer_grant enable row level security;
revoke all on bucket.polingual_offer_grant from public, anon, authenticated;
grant select, insert on bucket.polingual_offer_grant to service_role;

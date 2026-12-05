alter table bucket.polingual_gifts add column if not exists kind text not null default 'yearly';
alter table bucket.polingual_gifts drop constraint if exists polingual_gifts_kind_check;
alter table bucket.polingual_gifts add constraint polingual_gifts_kind_check check (kind in ('yearly', 'family'));

create table if not exists bucket.polingual_gift_seats (
  gift_id     uuid        not null references bucket.polingual_gifts (id) on delete cascade,
  user_id     uuid        not null references auth.users (id) on delete cascade,
  redeemed_at timestamptz not null,
  constraint polingual_gift_seats_pkey primary key (gift_id, user_id)
);

alter table bucket.polingual_gift_seats enable row level security;
alter table bucket.polingual_gift_seats force row level security;
revoke all on bucket.polingual_gift_seats from public, anon, authenticated;
grant select, insert on bucket.polingual_gift_seats to service_role;

create or replace function bucket.redeem_polingual_gift(p_code_hash text, p_user_id uuid, p_now timestamptz default now())
returns table (outcome text, access_until timestamptz)
language plpgsql
set search_path = bucket, pg_temp
as $$
declare
  g bucket.polingual_gifts%rowtype;
  e bucket.academy_entitlements%rowtype;
  has_row boolean;
  until_at timestamptz;
  seats integer;
begin
  select * into g from bucket.polingual_gifts where code_hash = p_code_hash for update;
  if not found then
    return query select 'invalid'::text, null::timestamptz;
    return;
  end if;
  if g.voided_at is not null then
    return query select 'void'::text, null::timestamptz;
    return;
  end if;
  select * into e from bucket.academy_entitlements where user_id = p_user_id and product = 'polingual' for update;
  has_row := found;
  if g.kind = 'family' then
    if exists (select 1 from bucket.polingual_gift_seats s where s.gift_id = g.id and s.user_id = p_user_id) then
      return query select 'already'::text, null::timestamptz;
      return;
    end if;
    if g.redeemed_at is null and g.expires_at <= p_now then
      return query select 'expired'::text, null::timestamptz;
      return;
    end if;
    select count(*) into seats from bucket.polingual_gift_seats s where s.gift_id = g.id;
    if seats >= 6 then
      return query select 'full'::text, null::timestamptz;
      return;
    end if;
    if has_row and e.status in ('active', 'trialing', 'past_due') and (e.stripe_subscription is not null or e.plan = 'gift_family_lifetime') then
      return query select 'subscribed'::text, e.current_period_end;
      return;
    end if;
    insert into bucket.academy_entitlements (user_id, product, status, plan, current_period_end, updated_at)
    values (p_user_id, 'polingual', 'active', 'gift_family_lifetime', null, p_now)
    on conflict (user_id, product) do update
      set status = 'active', plan = 'gift_family_lifetime', stripe_subscription = null, current_period_end = null, updated_at = p_now;
    insert into bucket.polingual_gift_seats (gift_id, user_id, redeemed_at) values (g.id, p_user_id, p_now);
    if g.redeemed_at is null then
      update bucket.polingual_gifts set redeemed_by = p_user_id, redeemed_at = p_now where id = g.id;
    end if;
    return query select 'redeemed'::text, null::timestamptz;
    return;
  end if;
  if g.redeemed_at is not null then
    if g.redeemed_by = p_user_id then
      return query select 'already'::text, case when has_row then e.current_period_end end;
    else
      return query select 'used'::text, null::timestamptz;
    end if;
    return;
  end if;
  if g.expires_at <= p_now then
    return query select 'expired'::text, null::timestamptz;
    return;
  end if;
  if has_row and e.status in ('active', 'trialing', 'past_due') and (e.stripe_subscription is not null or e.plan = 'gift_family_lifetime') then
    return query select 'subscribed'::text, e.current_period_end;
    return;
  end if;
  until_at := greatest(case when has_row and e.status = 'active' and e.plan = 'gift_yearly' then e.current_period_end end, p_now) + interval '1 year';
  insert into bucket.academy_entitlements (user_id, product, status, plan, current_period_end, updated_at)
  values (p_user_id, 'polingual', 'active', 'gift_yearly', until_at, p_now)
  on conflict (user_id, product) do update
    set status = 'active', plan = 'gift_yearly', stripe_subscription = null, current_period_end = excluded.current_period_end, updated_at = p_now;
  update bucket.polingual_gifts set redeemed_by = p_user_id, redeemed_at = p_now where id = g.id;
  return query select 'redeemed'::text, until_at;
end;
$$;

create or replace function bucket.void_polingual_gift(p_payment_intent text, p_reason text, p_now timestamptz default now())
returns table (outcome text, revoked boolean)
language plpgsql
set search_path = bucket, pg_temp
as $$
declare
  g bucket.polingual_gifts%rowtype;
  e bucket.academy_entitlements%rowtype;
  new_end timestamptz;
  n integer;
begin
  perform pg_advisory_xact_lock(hashtextextended('polingual-gift:' || p_payment_intent, 0));
  insert into bucket.polingual_gift_voids (stripe_payment_intent, reason, voided_at) values (p_payment_intent, p_reason, p_now)
    on conflict (stripe_payment_intent) do nothing;
  select * into g from bucket.polingual_gifts where stripe_payment_intent = p_payment_intent for update;
  if not found then
    return query select 'held'::text, false;
    return;
  end if;
  if g.voided_at is not null then
    return query select 'already'::text, false;
    return;
  end if;
  update bucket.polingual_gifts set voided_at = p_now, void_reason = p_reason where id = g.id;
  if g.kind = 'family' then
    update bucket.academy_entitlements a set status = 'canceled', current_period_end = p_now, updated_at = p_now
      from bucket.polingual_gift_seats s
      where s.gift_id = g.id and a.user_id = s.user_id and a.product = 'polingual' and a.plan = 'gift_family_lifetime' and a.stripe_subscription is null and a.current_period_end is null;
    get diagnostics n = row_count;
    return query select 'voided'::text, n > 0;
    return;
  end if;
  if g.redeemed_by is null then
    return query select 'voided'::text, false;
    return;
  end if;
  select * into e from bucket.academy_entitlements
    where user_id = g.redeemed_by and product = 'polingual' and plan = 'gift_yearly' and stripe_subscription is null
    for update;
  if not found then
    return query select 'voided'::text, false;
    return;
  end if;
  new_end := e.current_period_end - interval '1 year';
  if new_end is null or new_end <= p_now then
    update bucket.academy_entitlements set status = 'canceled', current_period_end = p_now, updated_at = p_now where user_id = e.user_id and product = e.product;
  else
    update bucket.academy_entitlements set current_period_end = new_end, updated_at = p_now where user_id = e.user_id and product = e.product;
  end if;
  return query select 'voided'::text, true;
end;
$$;

revoke all on function bucket.redeem_polingual_gift(text, uuid, timestamptz) from public, anon, authenticated;
revoke all on function bucket.void_polingual_gift(text, text, timestamptz) from public, anon, authenticated;
grant execute on function bucket.redeem_polingual_gift(text, uuid, timestamptz) to service_role;
grant execute on function bucket.void_polingual_gift(text, text, timestamptz) to service_role;

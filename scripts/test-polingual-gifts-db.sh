#!/usr/bin/env bash
set -euo pipefail
DB="${GIFT_TEST_DB_URL:?set GIFT_TEST_DB_URL to a local Postgres}"
case "$DB" in *127.0.0.1*|*localhost*|*host=/*) ;; *) echo "refusing a non-local database"; exit 2 ;; esac
here="$(cd "$(dirname "$0")/../supabase/migrations" && pwd)"
q() { psql "$DB" -v ON_ERROR_STOP=1 -qtAX -c "$1"; }
fail() { echo "FAIL: $1"; exit 1; }

q "create schema if not exists auth; create table if not exists auth.users (id uuid primary key); create or replace function auth.uid() returns uuid language sql as 'select null::uuid'" 2>/dev/null
for r in anon authenticated service_role; do q "do \$\$ begin create role $r; exception when duplicate_object then null; end \$\$"; done
psql "$DB" -v ON_ERROR_STOP=1 -qX -f "$here/20261118110000_academy_entitlements.sql" >/dev/null 2>&1
psql "$DB" -v ON_ERROR_STOP=1 -qX -f "$here/20261118120000_polingual_gifts.sql" >/dev/null
psql "$DB" -v ON_ERROR_STOP=1 -qX -f "$here/20261204120000_polingual_family_gift.sql" >/dev/null
q "truncate bucket.polingual_gift_seats, bucket.polingual_gifts, bucket.polingual_gift_voids, bucket.academy_entitlements; delete from auth.users"
A=00000000-0000-4000-8000-00000000000a
B=00000000-0000-4000-8000-00000000000b
C=00000000-0000-4000-8000-00000000000c
D=00000000-0000-4000-8000-00000000000d
T=2026-12-25T12:00:00Z
q "insert into auth.users values ('$A'), ('$B'), ('$C'), ('$D')"
gift() { q "insert into bucket.polingual_gifts (stripe_event_id, stripe_session_id, stripe_payment_intent, paid_at, buyer_email, recipient_email, recipient_name, note, deliver_on, deliver_after, code_hash, expires_at) values ('evt_$1', 'cs_$1', 'pi_${3:-$1}', '2026-12-01T00:00:00Z', 'b@x.co', 'r@x.co', 'R', 'hi', '2026-12-25', '2026-12-25T00:00:00Z', encode(sha256('$1'::bytea), 'hex'), '$2')"; }
h() { q "select encode(sha256('$1'::bytea), 'hex')"; }
redeem() { q "select outcome from bucket.redeem_polingual_gift(encode(sha256('$1'::bytea), 'hex'), '$2', '${3:-$T}')"; }
void() { q "select outcome || ':' || revoked from bucket.void_polingual_gift('pi_$1', '$2', '${3:-$T}')"; }
ends() { q "select status || ' ' || to_char(current_period_end at time zone 'utc', 'YYYY-MM-DD\"T\"HH24:MI') from bucket.academy_entitlements where user_id = '$1'"; }
for n in 1 2 4 5 6 7 8; do gift $n 2027-12-25T00:00:00Z; done
gift 3 2026-12-01T00:00:00Z

[ "$(redeem 9 $A)" = invalid ] || fail "unknown code"
[ "$(redeem 3 $A)" = expired ] || fail "expired code"
[ "$(redeem 1 $A)" = redeemed ] || fail "first redeem"
[ "$(ends $A)" = "active 2027-12-25T12:00" ] || fail "one year from redemption"
[ "$(q "select redeemed_by = '$A' from bucket.polingual_gifts where stripe_session_id = 'cs_1'")" = t ] || fail "owner set"
[ "$(redeem 1 $A)" = already ] || fail "same user sees already"
[ "$(redeem 1 $B)" = used ] || fail "single use"
[ "$(redeem 2 $A)" = redeemed ] || fail "second gift stacks"
[ "$(ends $A)" = "active 2028-12-25T12:00" ] || fail "second gift adds a year"

[ "$(void 2 refund 2026-12-26T12:00:00Z)" = "voided:true" ] || fail "refund after redeem ends that grant"
[ "$(ends $A)" = "active 2027-12-25T12:00" ] || fail "the other gift's year stays"
[ "$(void 2 refund)" = "already:false" ] || fail "second void is a no-op"
[ "$(void 1 dispute 2026-12-27T12:00:00Z)" = "voided:true" ] || fail "dispute after redeem"
[ "$(ends $A)" = "canceled 2026-12-27T12:00" ] || fail "last grant ends at the dispute"
[ "$(void early refund 2026-12-02T00:00:00Z)" = "held:false" ] || fail "a refund before the gift row is held"
[ "$(void early dispute)" = "held:false" ] || fail "a repeated early void stays held"
gift early 2027-12-25T00:00:00Z
[ "$(q "select void_reason || ' ' || (voided_at = '2026-12-02T00:00:00Z') from bucket.polingual_gifts where stripe_session_id = 'cs_early'")" = "refund true" ] || fail "the late row is stored already voided"
[ "$(q "select outcome from bucket.redeem_polingual_gift((select code_hash from bucket.polingual_gifts where stripe_session_id = 'cs_early'), '$B', '$T')")" = void ] || fail "a row voided at insert cannot be redeemed"
[ "$(void early refund)" = "already:false" ] || fail "void after the late row is a no-op"
pids=()
for i in $(seq 1 8); do
  pids=()
  void race$i dispute >/dev/null & pids+=($!)
  gift race$i 2027-12-25T00:00:00Z & pids+=($!)
  for p in "${pids[@]}"; do wait "$p" || fail "a void racing an insert errored"; done
done
[ "$(q "select count(*) from bucket.polingual_gifts where stripe_session_id like 'cs_race%' and voided_at is null")" = 0 ] || fail "a void racing the insert always lands"

[ "$(void 5 refund)" = "voided:false" ] || fail "refund before redeem"
[ "$(redeem 5 $B)" = void ] || fail "voided code is refused"
[ "$(q "select count(*) from bucket.academy_entitlements where user_id = '$B'")" = 0 ] || fail "voided code grants nothing"

[ "$(redeem 6 $D)" = redeemed ] || fail "redeem before a subscription"
q "update bucket.academy_entitlements set plan = 'yearly', stripe_subscription = 'sub_9', current_period_end = '2027-06-01T00:00:00Z' where user_id = '$D'"
[ "$(void 6 refund)" = "voided:false" ] || fail "a Stripe subscription row is never revoked by a gift refund"
[ "$(ends $D)" = "active 2027-06-01T00:00" ] || fail "subscription row untouched"

q "insert into bucket.academy_entitlements (user_id, product, status, plan, stripe_subscription) values ('$C', 'polingual', 'active', 'yearly', 'sub_1')"
[ "$(redeem 4 $C)" = subscribed ] || fail "live subscription keeps the code"
[ "$(q "select redeemed_at is null from bucket.polingual_gifts where stripe_session_id = 'cs_4'")" = t ] || fail "code stays unused for a subscriber"

q "create table if not exists bucket.test_outcomes (outcome text); truncate bucket.test_outcomes"
pids=()
for i in $(seq 1 12); do q "insert into bucket.test_outcomes select outcome from bucket.redeem_polingual_gift(encode(sha256('4'::bytea), 'hex'), '$B', '$T')" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p" || fail "a concurrent redeem errored"; done
[ "$(q "select count(*) from bucket.test_outcomes where outcome = 'redeemed'")" = 1 ] || fail "exactly one concurrent redeem wins"
[ "$(q "select count(*) from bucket.test_outcomes where outcome = 'already'")" = 11 ] || fail "the rest report already"
q "drop table bucket.test_outcomes"

q "update bucket.polingual_gifts set redeemed_by = '$B', redeemed_at = '2026-12-01T00:00:00Z' where stripe_session_id = 'cs_7'"
[ "$(q "select bucket.purge_polingual_gift_pii('2026-12-10T00:00:00Z', '2027-01-01T00:00:00Z')")" = 3 ] || fail "purge takes the long-redeemed, the long-expired and the long-voided gift"
[ "$(q "select recipient_email is null and recipient_name is null and note is null and buyer_email = 'b@x.co' and stripe_payment_intent = 'pi_7' from bucket.polingual_gifts where stripe_session_id = 'cs_7'")" = t ] || fail "recipient fields cleared, payment record kept"
[ "$(q "select recipient_email from bucket.polingual_gifts where stripe_session_id = 'cs_8'")" = "r@x.co" ] || fail "a live gift keeps its recipient"
[ "$(q "select bucket.purge_polingual_gift_pii('2026-12-10T00:00:00Z')")" = 0 ] || fail "purge runs once per gift"

[ "$(q "insert into bucket.polingual_gifts (stripe_event_id, stripe_session_id, stripe_payment_intent, paid_at, buyer_email, deliver_on, deliver_after, expires_at) values ('evt_dupe', 'cs_1', 'pi_dupe', now(), 'b@x.co', '2026-12-25', now(), now()) on conflict (stripe_session_id) do nothing returning 1" | wc -l | tr -d ' ')" = 0 ] || fail "one gift per checkout session"
q "insert into bucket.polingual_gifts (stripe_event_id, stripe_session_id, paid_at, deliver_on, deliver_after, expires_at, attention_reason) values ('evt_att1', 'cs_att1', now(), '2026-12-25', now(), now(), 'no_payment_intent'), ('evt_att2', 'cs_att2', now(), '2026-12-25', now(), now(), 'bad_buyer_email')"
[ "$(q "select count(*) from bucket.polingual_gifts where attention_reason is not null and stripe_payment_intent is null and voided_at is null")" = 2 ] || fail "rows with no payment intent insert through the trigger"
[ "$(q "select count(*) from information_schema.columns where table_schema = 'bucket' and table_name = 'polingual_gifts' and column_name = 'code'")" = 0 ] || fail "no plaintext code column"
[ "$(q "select has_table_privilege('anon', 'bucket.polingual_gifts', 'select') or has_table_privilege('authenticated', 'bucket.polingual_gifts', 'select')")" = f ] || fail "table closed to anon and authenticated"
life() { q "select status || ' ' || (current_period_end is null) from bucket.academy_entitlements where user_id = '$1'"; }
fam() { gift "$1" "$2"; q "update bucket.polingual_gifts set kind = 'family' where stripe_session_id = 'cs_$1'"; }
users=()
for i in $(seq 1 8); do u=00000000-0000-4000-8000-0000000001$(printf %02d $i); users+=($u); q "insert into auth.users values ('$u')"; done
fam f1 2027-12-25T00:00:00Z
for i in 0 1 2 3 4 5; do [ "$(redeem f1 ${users[$i]})" = redeemed ] || fail "family seat $i"; done
[ "$(redeem f1 ${users[0]})" = already ] || fail "a seat holder sees already"
[ "$(redeem f1 ${users[6]})" = full ] || fail "a seventh account is refused"
[ "$(q "select count(*) from bucket.polingual_gift_seats")" = 6 ] || fail "six seats stored"
[ "$(q "select redeemed_by = '${users[0]}' from bucket.polingual_gifts where stripe_session_id = 'cs_f1'")" = t ] || fail "first seat owns the gift"
[ "$(q "select status || ' ' || plan || ' ' || (current_period_end is null) from bucket.academy_entitlements where user_id = '${users[3]}'")" = "active gift_family_lifetime true" ] || fail "a seat is lifetime"
gift y1 2027-12-25T00:00:00Z
[ "$(redeem y1 ${users[1]})" = subscribed ] || fail "a yearly gift leaves a lifetime seat alone"
[ "$(life ${users[1]})" = "active true" ] || fail "lifetime seat keeps no end date"
fam f2 2026-12-01T00:00:00Z
[ "$(redeem f2 ${users[7]})" = expired ] || fail "an unopened family code expires"
fam f3 2026-12-30T00:00:00Z
[ "$(redeem f3 ${users[6]})" = redeemed ] || fail "first seat before expiry"
[ "$(redeem f3 ${users[7]} 2028-06-01T00:00:00Z)" = redeemed ] || fail "family joins after the first seat, past the date"
q "update bucket.academy_entitlements set plan = 'yearly', stripe_subscription = 'sub_f', current_period_end = '2027-06-01T00:00:00Z' where user_id = '${users[5]}'"
[ "$(void f1 refund)" = "voided:true" ] || fail "family refund revokes"
[ "$(q "select count(*) from bucket.academy_entitlements where plan = 'gift_family_lifetime' and status = 'canceled'")" = 5 ] || fail "every lifetime seat of the gift ends"
[ "$(ends ${users[5]})" = "active 2027-06-01T00:00" ] || fail "a seat that moved to Stripe is untouched"
[ "$(life ${users[6]})" = "active true" ] || fail "another family gift's seats stay"
[ "$(redeem f1 ${users[7]})" = void ] || fail "voided family code is refused"
[ "$(q "select has_table_privilege('anon', 'bucket.polingual_gift_seats', 'select') or has_table_privilege('authenticated', 'bucket.polingual_gift_seats', 'select')")" = f ] || fail "seats closed to anon and authenticated"
echo "polingual gifts: ok"

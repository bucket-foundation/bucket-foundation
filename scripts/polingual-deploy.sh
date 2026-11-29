#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "usage: scripts/polingual-deploy.sh [--checkout DIR] [--hotfix] [--check-only] [--ack-failed ID]" >&2
  exit 2
}

CHECKOUT=""
HOTFIX=0
CHECK_ONLY=0
ACK=""
while [ $# -gt 0 ]; do
  case "$1" in
    --checkout) CHECKOUT="${2:-}"; shift 2 ;;
    --hotfix) HOTFIX=1; shift ;;
    --check-only) CHECK_ONLY=1; shift ;;
    --ack-failed) ACK="${2:-}"; [ -n "$ACK" ] || usage; shift 2 ;;
    *) usage ;;
  esac
done

fail() { echo "polingual-deploy: $*" >&2; exit 1; }

[ -n "$CHECKOUT" ] || CHECKOUT="$(git rev-parse --show-toplevel 2>/dev/null)" || fail "run inside a checkout or pass --checkout"
APP="$CHECKOUT/polingual"
STAMP_DIR="${POLINGUAL_DEPLOY_STATE:-$HOME/.cache/polingual-deploy}"
STAMP="$STAMP_DIR/last"
FAILED="$STAMP_DIR/failed-attempt"
RELEASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/polingual_release.py"
SITE="${POLINGUAL_DEPLOY_SITE:-https://www.polingual.com}"
PROJECT="polingual"

[ -f "$APP/package.json" ] || fail "no polingual/package.json under $CHECKOUT"
grep -q '"name": "polingual"' "$APP/package.json" || fail "$APP is not the polingual app"
[ -f "$APP/next.config.mjs" ] || [ -f "$APP/next.config.ts" ] || [ -f "$APP/next.config.js" ] || fail "$APP has no next config"

if [ "${POLINGUAL_DEPLOY_SKIP_GIT:-0}" != 1 ]; then
  git -C "$CHECKOUT" fetch -q origin main
  [ "$(git -C "$CHECKOUT" rev-parse HEAD)" = "$(git -C "$CHECKOUT" rev-parse origin/main)" ] || fail "HEAD is not origin/main; production ships main only"
  [ -z "$(git -C "$CHECKOUT" status --porcelain -- polingual)" ] || fail "polingual/ has uncommitted changes"
fi

if [ -f "$FAILED" ]; then
  failed_id="$(sed -n 's/^id=//p' "$FAILED")"
  if [ -z "$failed_id" ] || [ "$ACK" != "$failed_id" ]; then
    cat "$FAILED" >&2
    fail "an earlier attempt did not finish; inspect it and do what its next= line says, then pass --ack-failed ${failed_id:-ID}"
  fi
  echo "polingual-deploy: this retry spends another production deploy. Check that Vercel usage is under 70% first." >&2
elif [ -n "$ACK" ]; then
  fail "there is no failed attempt to acknowledge"
fi

if [ -f "$STAMP" ] && [ "$HOTFIX" != 1 ]; then
  last="$(cat "$STAMP")"
  now="$(date +%s)"
  [ $((now - last)) -ge 86400 ] || fail "a production deploy ran $(( (now - last) / 3600 )) h ago; one a day, or pass --hotfix for an outage"
fi

avail="$(free -g | awk '/^Mem:/ {print $7}')"
[ "${avail:-0}" -ge 10 ] || fail "only ${avail} GB of RAM available; wait or build on the Mac"

[ -d "$CHECKOUT/node_modules" ] || fail "run npm ci in $CHECKOUT first; the app imports shared code from the repo root"
CHECK="$APP/scripts/input_static_check.py"
MANIFEST="$APP/public/input/manifest.json"
[ -f "$CHECK" ] || fail "no input_static_check.py; this checkout predates the input fix"
python3 -B "$CHECK" --static "$APP/public" --manifest "$MANIFEST" || fail "public files failed the input check"

echo "polingual-deploy: checks pass for $APP"
[ "$CHECK_ONLY" != 1 ] || exit 0

python3 -B "$RELEASE" --preflight --input "$APP/public/input" --state "$STAMP_DIR" --site "$SITE" --ack "$ACK" || exit 1

cd "$APP"
trap 'rm -rf "$APP/.vercel" "$APP/.next"' EXIT

vercel link --yes --project "$PROJECT" >/dev/null
vercel pull --yes --environment=production >/dev/null
grep -q "\"projectName\": *\"$PROJECT\"" .vercel/project.json || fail "linked project is not $PROJECT"

nice -n 10 vercel build --prod
grep -q "play/tv" .vercel/output/config.json || fail "build output has no /play/tv route, so it is not the polingual app"
if grep -q "research-os" .vercel/output/config.json; then fail "build output holds bucket.foundation routes"; fi

python3 -B "$CHECK" --static .vercel/output/static --tree .vercel/output --manifest "$MANIFEST" || fail "build output failed the input check"

commit="$(git -C "$CHECKOUT" rev-parse HEAD 2>/dev/null || echo unknown)"
python3 -B "$RELEASE" --input "$APP/public/input" --state "$STAMP_DIR" --site "$SITE" --commit "$commit" --ack "$ACK" \
  --tries "${POLINGUAL_DEPLOY_TRIES:-12}" --wait "${POLINGUAL_DEPLOY_WAIT:-10}"

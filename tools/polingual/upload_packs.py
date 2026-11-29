#!/usr/bin/env python3
import argparse
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BUCKET = "polingual-packs"


def request(method, url, key, body=None, ctype="application/json", extra=None):
    headers = {"Authorization": f"Bearer {key}", "apikey": key, "Content-Type": ctype, **(extra or {})}
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def ensure_bucket(base, key, bucket):
    status, body = request("POST", f"{base}/storage/v1/bucket", key, json.dumps({"id": bucket, "name": bucket, "public": False}).encode())
    if status not in (200, 201) and b"already exists" not in body.lower() and status != 409:
        raise SystemExit(f"upload_packs: bucket {bucket}: {status} {body[:200]!r}")


def put(base, key, bucket, name, data):
    ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
    status, body = request("POST", f"{base}/storage/v1/object/{bucket}/{name}", key, data, ctype, {"x-upsert": "true"})
    if status not in (200, 201):
        raise SystemExit(f"upload_packs: {name}: {status} {body[:200]!r}")


def upload(base, key, bucket, path, name):
    put(base, key, bucket, name, Path(path).read_bytes())


def files(root):
    for p in sorted(Path(root).rglob("*")):
        if p.is_file() and (p.suffix in (".zst", ".json")):
            yield p, p.relative_to(root).as_posix()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Upload exported Polingual packs to Supabase Storage.")
    ap.add_argument("packs")
    ap.add_argument("--bucket", default=BUCKET)
    a = ap.parse_args(argv)
    base = os.environ.get("SUPABASE_URL", "http://127.0.0.1:54321").rstrip("/")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    if not key:
        raise SystemExit("upload_packs: set SUPABASE_SERVICE_ROLE_KEY")
    ensure_bucket(base, key, a.bucket)
    n = 0
    for path, name in files(a.packs):
        upload(base, key, a.bucket, path, name)
        n += 1
    print(f"uploaded {n} files to {a.bucket}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

import argparse, csv, pathlib, re, subprocess
import json
from backtest import PAT, ROOT, commit_before, git
from lean_features import binder_types, quantifier_trace, split_binders, ASYMPTOTIC

FIELDS = ["id", "file", "name", "added", "first_status", "solved", "reopened", "removed", "status_at_head"]
NEXUS_FIELDS = ["source", "key", "attempted", "solved", "failed"]
INFINITE = re.compile(r"ℝ|ℂ|ℚ|\bReal\b|\bSet\b|\bType\b|Infinite|Tendsto|atTop|limsup|liminf|Filter|Cardinal|ℕ∞|ENat|→")
BOUNDED = re.compile(r"[∀∃]\s*\(?\s*[\w' ]+\s*(?:∈|<|≤|⊆)")
DISCRETE = re.compile(r"ℕ|ℤ|\bFin\b|\bNat\b|\bInt\b|Finset|SimpleGraph|ZMod")


def statuses(text):
    return {m["name"]: m["st"] for m in PAT.finditer(text)}


def advance(state, date, rel, found):
    seen = {k for k in state if k.startswith(rel + "::") and state[k]["removed"] == ""}
    for name, st in (found or {}).items():
        key = f"{rel}::{name}"
        row = state.get(key)
        if row is None or row["removed"]:
            state[key] = row = {"id": key, "file": rel, "name": name, "added": date, "first_status": st, "solved": "", "reopened": "", "removed": "", "status_at_head": st}
        elif row["status_at_head"] == "open" and st == "solved" and not row["solved"]:
            row["solved"] = date
        elif row["solved"] and st == "open":
            row["reopened"] = date
        row["status_at_head"] = st
        seen.discard(key)
    for key in seen:
        state[key]["removed"] = date
    return state


def commits(repo, head):
    out = git(repo, "log", "--reverse", "--first-parent", "--diff-merges=first-parent", "--name-status", "--no-renames", "--format=@%H %cs", head, "--", ROOT).decode()
    for block in out.split("@")[1:]:
        lines = [l for l in block.strip().split("\n") if l]
        sha, day = lines[0].split()
        changed = [l.split("\t", 1) for l in lines[1:]]
        yield sha, day, [(s[0], p) for s, p in changed if p.endswith(".lean")]


def blobs(repo, sha, paths):
    if not paths:
        return {}
    raw = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input="".join(f"{sha}:{p}\n" for p in paths).encode(), check=True, capture_output=True).stdout
    out, pos = {}, 0
    for p in paths:
        end = raw.index(b"\n", pos)
        head = raw[pos:end].split()
        if head[-1] == b"missing":
            out[p], pos = None, end + 1
            continue
        size = int(head[2])
        out[p] = raw[end + 1:end + 1 + size].decode(errors="ignore")
        pos = end + 2 + size
    return out


def history(repo, head="HEAD"):
    state = {}
    for sha, day, changed in commits(repo, head):
        live = [p for s, p in changed if s != "D"]
        texts = blobs(repo, sha, live)
        for s, p in changed:
            text = texts.get(p)
            advance(state, day, p[len(ROOT):], statuses(text) if text else {})
    return state


def finite_checkable(stmt):
    binders, body = split_binders(stmt)
    if INFINITE.search(stmt) or ASYMPTOTIC.search(stmt):
        return False
    free = [n for names, kind, br in binder_types(binders) if br == "(" for n in names]
    quants = len(re.findall(r"∀|∃", body))
    return not free and quants <= len(BOUNDED.findall(body))


def counterexample_shaped(stmt):
    binders, body = split_binders(stmt)
    trace = quantifier_trace(binders, body)
    if ASYMPTOTIC.search(stmt) or re.search(r"ℝ|ℂ|\bReal\b|Infinite|Tendsto", stmt) or not DISCRETE.search(stmt):
        return False
    stripped = re.sub(r"^\s*answer\(\w+\)\s*↔\s*", "", body.strip())
    if re.match(r"¬\s*\(?\s*∃", stripped) and "∀" not in stripped:
        return True
    return bool(trace) and set(trace) == {"A"}


def nexus_rows(attempted_text, paths, mapping_text):
    rows = {}
    attempted = [l.strip() for l in attempted_text.splitlines() if l.strip()]
    stems = lambda sub: {str(pathlib.PurePath(p).relative_to(f"APNOutputs/{sub}").with_suffix("")): p for p in paths if p.startswith(f"APNOutputs/{sub}/") and p.endswith(".lean")}
    solved = set(stems("ErdosProblems"))
    for k in sorted(set(attempted) | solved):
        rows[("erdos", k)] = {"source": "erdos", "key": k, "attempted": 1, "solved": int(k in solved)}
    number = {}
    for line in mapping_text.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            number[parts[0]] = parts[1].split("_")[0].lstrip("0") or "0"
    for n in set(number.values()):
        rows[("oeis", n)] = {"source": "oeis", "key": n, "attempted": 1, "solved": 0}
    for stem in stems("OEIS"):
        n = number.get(stem) or str(int(re.search(r"(\d+)", stem)[1]))
        rows.setdefault(("oeis", n), {"source": "oeis", "key": n, "attempted": 1, "solved": 0})["solved"] = 1
    for sub in ("StacksProject", "AICollaborator"):
        for k in stems(sub):
            rows[(sub.lower(), k)] = {"source": sub.lower(), "key": k, "attempted": 1, "solved": 1}
    for r in rows.values():
        r["failed"] = r["attempted"] - r["solved"]
    return list(rows.values())


def nexus_asof(nexus_repo, fc_repo, cutoff):
    nc = commit_before(nexus_repo, cutoff, "HEAD")
    mc = commit_before(fc_repo, cutoff, "auto_oeis")
    if not nc or not mc:
        return None, {"nexus_commit": nc, "mapping_commit": mc}
    paths = git(nexus_repo, "ls-tree", "-r", "--name-only", nc).decode().split("\n")
    attempted = git(nexus_repo, "show", f"{nc}:erdos_problems_attempted.txt").decode()
    mapping = git(fc_repo, "show", f"{mc}:FormalConjectures/OEIS/Auto/THEOREM_MAPPING.txt").decode()
    meta = {"cutoff": cutoff, "nexus_commit": nc[:8], "nexus_date": git(nexus_repo, "show", "-s", "--format=%cs", nc).decode().strip(),
            "mapping_commit": mc[:8], "mapping_date": git(fc_repo, "show", "-s", "--format=%cs", mc).decode().strip()}
    return nexus_rows(attempted, paths, mapping), meta


def problem_of(name):
    m = re.match(r"erdos_(\d+)", name)
    return m[1] if m else None


def nexus_join(file, name, table):
    erdos = {r["key"]: r for r in table if r["source"] == "erdos"}
    oeis = {r["key"]: r for r in table if r["source"] == "oeis"}
    short = name.split(".", 1)[1] if name.startswith("Erdos") and "." in name else name
    out = {"nexus_attempted": 0, "nexus_solved": 0, "nexus_failed": 0, "nexus_problem_attempted": 0, "nexus_problem_solved": 0}
    if file.startswith("ErdosProblems/"):
        r = erdos.get(short)
        if r:
            out.update(nexus_attempted=1, nexus_solved=r["solved"], nexus_failed=r["failed"])
        p = problem_of(short)
        sib = [r for k, r in erdos.items() if problem_of(k) == p]
        out.update(nexus_problem_attempted=int(bool(sib)), nexus_problem_solved=int(any(r["solved"] for r in sib)))
    elif file.startswith("OEIS/"):
        r = oeis.get(pathlib.Path(file).stem.lstrip("A").lstrip("0"))
        if r:
            out.update(nexus_problem_attempted=1, nexus_problem_solved=r["solved"])
    return out


def write_tsv(path, rows, fields):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fields, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--nexus")
    ap.add_argument("--cutoff", default="2026-09-30")
    ap.add_argument("--out", default=str(pathlib.Path(__file__).parent))
    a = ap.parse_args()
    state = history(a.repo, a.head)
    write_tsv(pathlib.Path(a.out) / "fc_labels.tsv", sorted(state.values(), key=lambda r: r["id"]), FIELDS)
    flips = sum(1 for r in state.values() if r["solved"])
    print(f"declarations {len(state)} flipped_to_solved {flips}")
    if a.nexus:
        table, meta = nexus_asof(a.nexus, a.repo, a.cutoff)
        json.dump(meta, open(pathlib.Path(a.out) / "nexus_asof.json", "w"), indent=1)
        if table is None:
            print(f"no Nexus snapshot before {a.cutoff}")
            return
        write_tsv(pathlib.Path(a.out) / "nexus_attempts.tsv", sorted(table, key=lambda r: (r["source"], r["key"])), NEXUS_FIELDS)
        joined = [{"id": r["id"], **nexus_join(r["file"], r["name"], table)} for r in state.values() if r["removed"] == ""]
        write_tsv(pathlib.Path(a.out) / "nexus_join.tsv", [j for j in joined if j["nexus_problem_attempted"]], ["id", "nexus_attempted", "nexus_solved", "nexus_failed", "nexus_problem_attempted", "nexus_problem_solved"])
        print(f"nexus rows {len(table)} joined declarations {sum(j['nexus_problem_attempted'] for j in joined)} exact {sum(j['nexus_attempted'] for j in joined)}")


if __name__ == "__main__":
    main()

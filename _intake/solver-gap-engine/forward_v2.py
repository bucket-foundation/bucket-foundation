import argparse, collections, csv, datetime, json, pathlib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from backtest import MODEL, auc, commit_before, git, stratified_auc
from lean_features import NAMES as LEAN, lean_vector, statements
from labels_v2 import counterexample_shaped, finite_checkable

NEXUS = ["nexus_attempted", "nexus_solved", "nexus_failed", "nexus_problem_attempted", "nexus_problem_solved"]


def read_tsv(path):
    with open(path) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def same_file_reach(emb, files, solved):
    out = np.zeros(len(files))
    idx = collections.defaultdict(list)
    for k, f in enumerate(files):
        if solved[k]:
            idx[f].append(k)
    for k, f in enumerate(files):
        peers = [j for j in idx[f] if j != k]
        if peers:
            out[k] = float((emb[peers] @ emb[k]).max())
    return out


def file_flips(labels, start, end):
    c = collections.Counter()
    for r in labels:
        if r["solved"] and start <= r["solved"] < end:
            c[r["file"]] += 1
    return c


def file_interval(p, y, files, rng, n=1000):
    groups = collections.defaultdict(list)
    for k, f in enumerate(files):
        groups[f].append(k)
    keys = list(groups)
    vals = []
    for _ in range(n):
        idx = np.concatenate([groups[keys[j]] for j in rng.integers(0, len(keys), len(keys))])
        v = auc(p[idx], y[idx])
        if v is not None:
            vals.append(v)
    return [round(float(np.percentile(vals, 2.5)), 3), round(float(np.percentile(vals, 97.5)), 3)]


def nexus_usable(meta, start):
    return bool(meta.get("nexus_date")) and meta.get("cutoff") == start and meta["nexus_date"] < start and meta["mapping_date"] < start


def within_and_grouped(name, make, x, y, files, folds=5):
    p = np.zeros(len(y))
    for tr, te in GroupKFold(folds).split(x, y, files):
        p[te] = make().fit(x[tr], y[tr]).predict_proba(x[te])[:, 1]
    rng = np.random.default_rng(0)
    return {"model": name, "grouped_auc": round(auc(p, y), 3), "grouped_ci95_file_bootstrap": file_interval(p, y, files, rng), "within_file_auc": round(stratified_auc(p, y, files), 3)}, p


def logistic():
    return make_pipeline(StandardScaler(), LogisticRegression(C=0.3, max_iter=3000, class_weight="balanced"))


def boosting():
    return HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=20, l2_regularization=1.0, class_weight="balanced", random_state=0)


def build(repo, a, b, labels, nexus, embed):
    old, new = statements(repo, a), statements(repo, b)
    ids = list(old)
    files = [old[i]["file"] for i in ids]
    solved_a = np.array([old[i]["status"] == "solved" for i in ids])
    emb = embed([(old[i]["name"].replace("_", " ") + " : " + old[i]["statement"])[:2000] for i in ids])
    reach = same_file_reach(emb, files, solved_a)
    day_a = git(repo, "show", "-s", "--format=%cs", a).decode().strip()
    lab = {r["id"]: r for r in labels}
    window = (datetime.date.fromisoformat(day_a) - datetime.timedelta(days=90)).isoformat()
    flips = file_flips(labels, window, day_a)
    byfile = collections.defaultdict(list)
    for i in ids:
        byfile[old[i]["file"]].append(old[i]["status"])
    rows, y, groups = [], [], []
    for k, i in enumerate(ids):
        if old[i]["status"] != "open" or i not in new:
            continue
        o = old[i]
        added = lab.get(i, {}).get("added") or day_a
        nx = nexus.get(i, {})
        base = lean_vector(o) + [byfile[o["file"]].count("solved") / len(byfile[o["file"]]), float(len(byfile[o["file"]]))]
        v2 = [float(finite_checkable(o["statement"])), float(counterexample_shaped(o["statement"])), reach[k], float(flips[o["file"]]),
              float((datetime.date.fromisoformat(day_a) - datetime.date.fromisoformat(added)).days)] + [float(nx.get(n, 0)) for n in NEXUS]
        rows.append((base, v2))
        y.append(new[i]["status"] == "solved")
        groups.append(o["file"])
    base = np.array([r[0] for r in rows])
    v2 = np.array([r[1] for r in rows])
    return base, v2, np.array(y), groups


def main():
    from sentence_transformers import SentenceTransformer
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--start", default="2026-09-30")
    ap.add_argument("--end", default="2026-12-10")
    ap.add_argument("--head", default="9ddd4a3d")
    ap.add_argument("--labels", default=str(pathlib.Path(__file__).parent / "fc_labels.tsv"))
    ap.add_argument("--nexus", default=str(pathlib.Path(__file__).parent / "nexus_join.tsv"))
    ap.add_argument("--nexus-meta", default=str(pathlib.Path(__file__).parent / "nexus_asof.json"))
    ap.add_argument("--out", default=str(pathlib.Path(__file__).parent / "forward_v2.json"))
    a = ap.parse_args()
    ca, cb = commit_before(a.repo, a.start, a.head), commit_before(a.repo, a.end, a.head)
    model = SentenceTransformer(MODEL, device="cpu")
    embed = lambda t: model.encode(t, batch_size=64, normalize_embeddings=True, show_progress_bar=False)
    meta = json.load(open(a.nexus_meta)) if pathlib.Path(a.nexus_meta).exists() else {}
    dated = nexus_usable(meta, a.start)
    nexus = {r["id"]: r for r in read_tsv(a.nexus)} if dated else {}
    base, v2, y, files = build(a.repo, ca, cb, read_tsv(a.labels), nexus, embed)
    names = ["finite_checkable", "counterexample_shaped", "same_file_reach", "file_flips_90d", "age_days"] + NEXUS
    if not dated:
        v2 = v2[:, :5]
        names = names[:5]
    single = {n: round(auc(v2[:, k], y), 3) for k, n in enumerate(names) if v2[:, k].std() > 0}
    single["same_file_reach_within_file"] = round(stratified_auc(v2[:, 2], y, files), 3)
    results = []
    for fname, x in (("base", base), ("base+v2", np.hstack([base, v2]))):
        for mname, make in (("logistic", logistic), ("boosting", boosting)):
            r, _ = within_and_grouped(mname, make, x, y, files)
            results.append({"features": fname, **r})
    res = {"start_commit": ca[:8], "end_commit": cb[:8], "n": int(len(y)), "solved_later": int(y.sum()), "files": len(set(files)),
           "flag_share": {"finite_checkable": round(float(v2[:, 0].mean()), 3), "counterexample_shaped": round(float(v2[:, 1].mean()), 3)},
           "single_feature_auc": single,
           "nexus": {"used": dated, "asof": meta, "status": "dated snapshot before start" if dated else "exploratory, dropped from forward test"},
           "limits": ["flip dates come from first-parent commit dates on main, so a flip merged later than authored is dated at its merge",
                      "within_file_auc averages only files holding both outcomes",
                      "confidence intervals resample files"], "models": results}
    json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

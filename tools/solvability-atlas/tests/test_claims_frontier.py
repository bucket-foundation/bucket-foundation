import csv
import io
import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import claims
import claims_frontier as cf

REPO = HERE.parent.parent
NEIGHBORS = REPO / cf.NEIGHBORS_PATH


def row(i, cls, branch="mathematics", kind="sourced", group=None, reach=0.8):
    return {"id": f"r{i}", "branch": branch, "kind": kind, "status": "open", "zone": "beyond" if cls == cf.OUTSIDE else "reachable", "reach": reach, "class": cls, "group": group or f"r{i}"}


def entry(pid, family="001", scope="none", match="problem"):
    formal = {"exists": scope != "none", "scope": scope, "statement": "s" if scope != "none" else None, "url": "https://x" if scope != "none" else None, "note": "n" if scope == "narrower" else ""}
    return {"id": pid, "batch": "t", "family": family, "family_title": "T", "claimant": "L", "date": "2026-10-06", "source_url": "https://x", "manuscripts": [], "statement": "S", "match": match, "match_note": "", "formal": formal, "confirmation": None, "withdrawn": None}


@pytest.fixture(scope="module")
def frozen():
    return cf.load_frozen()


@pytest.fixture(scope="module")
def committed():
    return json.load(open(cf.OUT))


def test_classes_follow_the_prediction_rule():
    assert cf.class_of("solved", 0.9, 0.85) == ""
    assert cf.class_of("unsampled", 0.9, 0.85) == "unsampled"
    assert cf.class_of("beyond", 0.9, 0.85) == "needs a new idea"
    assert cf.class_of("reachable", 0.85, 0.85) == "close to known results"
    assert cf.class_of("reachable", 0.849, 0.85) == "borderline"


def test_wilson_interval_covers_zero_counts():
    lo, hi = cf.wilson(0, 13)
    assert lo == 0 and 0.2 < hi < 0.25
    assert cf.wilson(0, 0) is None
    lo, hi = cf.wilson(5, 10)
    assert round(lo + hi, 6) == 1


def test_a_toy_table_counts_rates_and_differences():
    rows = [row(i, cf.CLASSES[0]) for i in range(10)] + [row(i, cf.CLASSES[1]) for i in range(10, 30)] + [row(i, cf.OUTSIDE, reach=0.5) for i in range(30, 50)]
    hits = {"r0", "r1", "r10", "r30"}
    groups = np.array([r["group"] for r in rows])
    t = cf.table(rows, hits, groups, n=200, permutations=200)
    assert (t["rows"], t["claimed"]) == (50, 4)
    assert t["classes"][cf.CLASSES[0]]["rate"] == 0.2
    assert t["classes"][cf.CLASSES[1]]["rate"] == 0.05
    assert t["inside"]["rate"] == 0.1 and t["outside"]["rate"] == 0.05
    assert round(t["inside_minus_outside"]["value"], 6) == 0.05
    assert round(t["ratio"], 6) == 2
    lo, hi = t["inside_minus_outside"]["ci95"]
    assert lo < 0.05 < hi and t["inside_minus_outside"]["estimable"] is True
    empty = cf.table(rows, {"r0", "r1"}, groups, n=50, permutations=50)
    assert empty["inside_minus_outside"]["estimable"] is False and empty["inside_minus_outside"]["ci95"] is None
    assert "no interval while a cell holds no claimed row" in cf.markdown_table(empty)
    assert 0.5 < t["reach_auc"]["value"] < 1
    assert 0 < t["permutation_p"] <= 1


def test_only_unconfirmed_claims_of_the_full_problem_count_and_formal_scope_filters():
    entries = [entry("r0", scope="full"), entry("r1", scope="narrower"), entry("r2", match="special_case", scope="full"), entry("r3")]
    entries.append({**entry("r4", scope="full"), "withdrawn": {"date": "2026-10-07", "url": "https://x"}})
    entries.append({**entry("r5", scope="full"), "confirmation": {"by": "A", "kind": "named_expert", "url": "https://x", "date": "2027-01-01"}})
    o = cf.outcomes(entries)
    assert o["claimed"] == {"r0", "r1", "r3"}
    assert o["claimed_formal_full"] == {"r0"}


def test_rows_claimed_by_one_family_resample_together():
    rows = [row(0, cf.CLASSES[0]), row(1, cf.CLASSES[1]), row(2, cf.OUTSIDE), row(3, cf.OUTSIDE, group="r2")]
    groups = cf.merge_claim_families(rows, {"r0": "t:001", "r1": "t:001"})
    assert groups[0] == groups[1] and groups[2] == groups[3] and groups[0] != groups[2]


def test_subsets_keep_top_level_rows_of_the_covered_branches():
    rows = [row(0, cf.CLASSES[0]), row(1, cf.CLASSES[1], branch="physics"), row(2, cf.OUTSIDE, kind="variant"), row(3, "unsampled"), {**row(4, cf.OUTSIDE), "id": "fc-erdosproblems-1-x"}]
    s = cf.subsets(rows)
    assert [r["id"] for r in s["covered_branches"]] == ["r0", "fc-erdosproblems-1-x"]
    assert [r["id"] for r in s["all_sampled_branches"]] == ["r0", "r1", "fc-erdosproblems-1-x"]
    assert [r["id"] for r in s["erdos"]] == ["fc-erdosproblems-1-x"]
    assert [r["id"] for r in s["covered_with_variants"]] == ["r0", "r2", "fc-erdosproblems-1-x"]


def test_the_frozen_baseline_is_the_classification_of_the_parent_commit(frozen, tmp_path):
    if not cf.baseline_available():
        pytest.skip("the baseline commit is not in this clone")
    meta = cf.freeze(tmp_path / "again.tsv")
    assert (tmp_path / "again.tsv").read_text(encoding="utf8") == cf.FROZEN.read_text(encoding="utf8")
    assert meta["threshold"] == 0.762
    predictions = list(csv.DictReader(io.StringIO(cf.git_show(cf.PREDICTIONS_PATH).decode("utf8"))))
    by_id = {r["id"]: r for r in frozen}
    assert len(predictions) == sum(1 for r in frozen if r["class"] and r["kind"] != "variant")
    assert all(by_id[p["id"]]["class"] == p["class"] and by_id[p["id"]]["reach"] == float(p["reach"]) for p in predictions)


def test_the_claimed_status_moves_no_reach_zone_or_class(frozen):
    data = json.load(open(NEIGHBORS))
    now = cf.classify(data)
    relabelled = json.loads(json.dumps(data))
    for n in relabelled["nodes"]:
        if n["status"] == "claimed":
            n["status"] = "open"
    bare = cf.classify(relabelled)
    assert now["threshold"] == bare["threshold"]
    assert not {n["id"] for n in data["nodes"] if n["status"] == "claimed"} & set(data["solved"])
    assert [(r["id"], r["zone"], r["reach"], r["class"], r["group"]) for r in now["rows"]] == [(r["id"], r["zone"], r["reach"], r["class"], r["group"]) for r in bare["rows"]]
    changed = {r["id"] for r, b in zip(now["rows"], bare["rows"]) if r["status"] != b["status"]}
    assert changed == {n["id"] for n in data["nodes"] if n["status"] == "claimed"}
    assert all(r["zone"] != "solved" for r in now["rows"] if r["status"] == "claimed")
    assert all(r["status"] != "claimed" for r in frozen)


def test_the_committed_result_repeats(frozen, committed):
    full = os.environ.get("ATLAS_FULL_REPEAT") == "1"
    again = cf.run() if full else cf.run(n=40, permutations=200)
    assert again["claimed_rows"] == committed["claimed_rows"]
    for label, by_outcome in committed["tables"].items():
        for name, t in by_outcome.items():
            a = again["tables"][label][name]
            assert (a["rows"], a["claimed"], a["groups"], a["claimed_groups"]) == (t["rows"], t["claimed"], t["groups"], t["claimed_groups"])
            for c in cf.CLASSES:
                assert a["classes"][c]["rate"] == t["classes"][c]["rate"]
            assert a["inside_minus_outside"]["value"] == t["inside_minus_outside"]["value"]
            assert a["reach_auc"]["value"] == t["reach_auc"]["value"]
            if full:
                assert a == t
    assert cf.TABLES.read_text() == cf.markdown(committed)


def test_the_headline_reading_holds_in_the_committed_result(committed):
    t = committed["baselines"]["work_parent"]["tables"]["covered_branches"]["claimed"]
    lo, hi = t["inside_minus_outside"]["ci95"]
    assert lo < 0 < hi
    lo, hi = t["reach_auc"]["ci95"]
    assert lo < 0.5 < hi
    strict = committed["tables"]["covered_branches"]["claimed_formal_full"]
    rates = [strict["classes"][c]["rate"] for c in cf.CLASSES]
    assert rates[0] == min(rates)
    assert committed["claimed_rows"]["claimed"]["already_solved_in_baseline"] == []


def test_the_written_tables_are_the_computed_tables(committed):
    doc = (HERE / "CLAIMS-2026-10.md").read_text(encoding="utf8")
    paper = (REPO / "papers" / "solvability-frontier" / "main.tex").read_text(encoding="utf8")
    lead = committed["baselines"]["pre_release"]["tables"]
    for name, b in committed["baselines"].items():
        for label, outcome in (("covered_branches", "claimed"), ("covered_branches", "claimed_formal_full"), ("erdos", "claimed")):
            t = b["tables"][label][outcome]
            for c in [t["classes"][k] for k in cf.CLASSES] + [t["inside"], t["outside"]]:
                assert f"{c['claimed']} of {c['rows']} | {cf.pct(c['rate'])} |" in doc, (name, label, c)
            a = t["reach_auc"]
            assert f"{a['value']:.3f}, {a['ci95'][0]:.3f} to {a['ci95'][1]:.3f}" in doc
    full, strict = lead["covered_branches"]["claimed"], lead["covered_branches"]["claimed_formal_full"]
    for c in cf.CLASSES:
        a, b = full["classes"][c], strict["classes"][c]
        row = f"{c} & {a['rows']:,} & {a['claimed']} & {100 * a['rate']:.1f}\\%, {100 * a['ci95'][0]:.1f} to {100 * a['ci95'][1]:.1f} & {b['claimed']} & {100 * b['rate']:.1f}\\%, {100 * b['ci95'][0]:.1f} to {100 * b['ci95'][1]:.1f} \\\\"
        assert row in paper, row
    assert "\\subsection{October 2026 claims}" in paper and "\\paragraph{Status on 2026-10-12.}" in paper
    for false_claim in ("dated after the atlas was built", "commit before the batch", "nothing was fitted after the batch"):
        assert false_claim not in paper and false_claim not in doc


def test_the_lead_baseline_was_committed_before_the_release_and_holds_every_claimed_row(committed):
    from datetime import datetime

    stamp = lambda text: datetime.fromisoformat(text.replace("Z", "+00:00"))
    assert committed["primary"] == "pre_release"
    assert stamp(cf.BASELINES["pre_release"]["committed"]) < stamp(cf.ANNOUNCED) < stamp(cf.RELEASED) < stamp(cf.BASELINES["work_parent"]["committed"])
    rows = {r["id"]: r for r in cf.load_frozen(cf.frozen_path("pre_release"))}
    assert len(rows) == 5080
    claimed = set(claims.governing(claims.entries()))
    assert claimed <= set(rows) and all(rows[i]["zone"] != "solved" for i in claimed)
    for name in cf.BASELINES:
        t = committed["baselines"][name]["tables"]["covered_branches"]["claimed"]
        lo, hi = t["inside_minus_outside"]["ci95"]
        assert lo < 0 < hi
        lo, hi = t["reach_auc"]["ci95"]
        assert lo < 0.5 < hi
    if cf.baseline_available(cf.BASELINES["pre_release"]["commit"]):
        again = cf.classify(json.loads(cf.git_show(cf.NEIGHBORS_PATH, cf.BASELINES["pre_release"]["commit"])))
        assert again["threshold"] == 0.781
        assert [(r["id"], r["class"]) for r in again["rows"]] == [(i, r["class"]) for i, r in rows.items()]

#!/usr/bin/env python3
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COVERAGE = ROOT / "data" / "certgraph" / "coverage.json"
SOURCES = ROOT / "data" / "opensources" / "sources.json"
OUT = ROOT / "data" / "teach" / "first-slice.json"

FAMILIES = {"ap": ("ap-", 50), "faa": ("faa-", None), "ncees": ("ncees-", 0)}
SLICE_SIZE = 150
REFILL_LICENCES = {"CC-BY", "PD-USGov"}
BY_SA = {"CC-BY-SA"}
RULE = "Per cert, each blueprint topic carries its domain weight (weightPct, or the weightRange midpoint, flagged) split evenly across the domain's topics. A section's weight is the sum of the weights of every topic it matches, over every cert in the family. Sections are ranked by that weight within the family, ties broken by URL, and pass the mechanical filters in scripts/teach_common.py before they count. The slice takes the top 50 passing AP sections and every passing FAA section, then refills to 150 with the next passing sections by weight from AP and from CC BY or public-domain NCEES sections. ISACA is out of slice 1. Topics from certs whose outline has no weights add 0 weight."


def family_of(cid):
    return next((f for f, (p, _) in FAMILIES.items() if cid.startswith(p)), None)


def collect(cov):
    sections = {}
    topic_weight = {}
    for cid, r in sorted(cov["certs"].items()):
        fam = family_of(cid)
        if not fam or r.get("status") != "outline":
            continue
        for t in r["topicList"]:
            key = (cid, t["domain"], t["name"])
            topic_weight[key] = (t["weight"] or 0.0, r["weightBasis"])
            for m in t["matches"]:
                if m["kind"] != "open-section" or not m.get("url"):
                    continue
                s = sections.setdefault((fam, m["url"]), {"family": fam, "url": m["url"], "sourceId": m["id"], "title": m.get("title"), "headings": set(), "licence": m.get("licence"), "topics": set(), "certs": set()})
                if m.get("heading"):
                    s["headings"].add(m["heading"])
                s["topics"].add(key)
                s["certs"].add(cid)
    for s in sections.values():
        s["weight"] = round(sum(topic_weight[k][0] for k in s["topics"]), 3)
        s["weightBases"] = sorted({topic_weight[k][1] or "none" for k in s["topics"]})
    return sections, topic_weight


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import teach_common as tc
    cov = json.loads(COVERAGE.read_text())
    sections, topic_weight = collect(cov)
    srcs = tc.sources()
    fetcher = tc.Fetcher()
    dropped = defaultdict(lambda: defaultdict(int))

    def passing(fam, licences=None):
        ranked = sorted((s for s in sections.values() if s["family"] == fam and (licences is None or s["licence"] in licences)), key=lambda s: (-s["weight"], s["url"]))
        for s in ranked:
            ex, why = tc.check_section(s, fetcher, srcs)
            if ex is None:
                for w in why:
                    dropped[fam][w] += 1
                continue
            s["excerpt"] = ex
            yield s

    chosen = list(passing("faa"))
    ap = passing("ap")
    chosen += [next(ap) for _ in range(FAMILIES["ap"][1])]
    rest_ap = []
    rest_ncees = passing("ncees", REFILL_LICENCES)
    pool = []
    need = SLICE_SIZE - len(chosen)
    for s in ap:
        rest_ap.append(s)
        if len(rest_ap) >= need:
            break
    for s in rest_ncees:
        pool.append(s)
        if len(pool) >= need:
            break
    refill = sorted(rest_ap + pool, key=lambda s: (-s["weight"], s["url"]))[:need]
    chosen += refill
    summary = {}
    for fam in FAMILIES:
        pick = [s for s in chosen if s["family"] == fam]
        covered = {k for s in pick for k in s["topics"]}
        fam_topics = [k for k in topic_weight if family_of(k[0]) == fam]
        summary[fam] = {
            "sectionsMatched": sum(1 for s in sections.values() if s["family"] == fam),
            "sectionsInSlice": len(pick),
            "dropped": dict(dropped[fam]),
            "sumOfSectionWeights": round(sum(s["weight"] for s in pick), 1),
            "topicWeightCovered": round(sum(topic_weight[k][0] for k in covered), 1),
            "topicWeightAvailable": round(sum(topic_weight[k][0] for k in fam_topics), 1),
            "bySaSections": sum(1 for s in pick if s["licence"] in BY_SA),
            "licences": dict(sorted({l: sum(1 for s in pick if s["licence"] == l) for l in {s["licence"] for s in pick}}.items())),
        }
    by_sa = sum(1 for s in chosen if s["licence"] in BY_SA)
    out = {
        "rule": RULE,
        "source": "data/certgraph/coverage.json",
        "coverageGenerated": cov.get("generated"),
        "filters": {"minChars": tc.MIN_CHARS, "notLesson": tc.NOT_LESSON.pattern, "faaLandingPages": "FAA URLs that are not PDFs", "faaCategory": "a helicopter, gyroplane, balloon, glider, weight-shift, powered-parachute or powered-lift handbook only serves a cert of that category", "licenceVersion": "read from the page; blocked when absent", "credit": "page authors, else source authors, else publisher; blocked when none"},
        "totals": {"sections": len(chosen), "bySaSections": by_sa, "bySaShare": round(by_sa / len(chosen), 3), "weightCovered": round(sum(v["topicWeightCovered"] for v in summary.values()), 1), "sumOfSectionWeights": round(sum(s["weight"] for s in chosen), 1), "fetchedThisRun": fetcher.fetched},
        "families": summary,
        "sections": [
            {"family": s["family"], "url": s["url"], "sourceId": s["sourceId"], "title": s["title"], "headings": sorted(s["headings"]), "licence": s["licence"], "bySa": s["licence"] in BY_SA, "weight": s["weight"], "weightBases": s["weightBases"], "certs": sorted(s["certs"]), "topics": [{"cert": c, "domain": d, "topic": n, "weight": topic_weight[(c, d, n)][0]} for c, d, n in sorted(s["topics"])], "excerpt": s["excerpt"]}
            for s in chosen
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    json.dump({"totals": out["totals"], "families": summary}, sys.stdout, indent=1)


if __name__ == "__main__":
    main()

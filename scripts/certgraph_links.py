import csv
import json
import math
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYLLABI = ROOT / "data" / "certgraph" / "syllabi.json"
POLINGUAL = ROOT / "data" / "certgraph" / "polingual-summary.json"
FIGURES = ROOT / "canon-figures" / "figures.json"
ONET_OCC = "https://www.onetonline.org/link/summary/"
CANON_TREE = "https://github.com/bucket-foundation/bucket-foundation/tree/main/bucket-canon/"

TITLE_DF_MAX = 4
TITLE_COVER = 1.0
SOLO_DF_MAX = 0
GENERIC_WORDS = "collision number numbers analysis programming operations incident response transition algebra water solutions critical density concentration business reporting social cultural renal urinary decision making long term calculus differential chemical graph bases states factor information linear transfer fundamental mechanics growth one way scale potential reduction risk care management regular expression data system process application health development function structure theory principle model state law concept property analysis method practice professional general introduction foundation fundamental advanced level unit topic test exam evaluation"
MATCH_TOP_PER_TOPIC = 4
MATCH_MAX = 30
STOP = set("a an and or of the to in on for with by from as at is are be into its their this that these those using use other general basic".split())
CANON_DIR_TO_DECK = {"01-mathematics": "01-mathematics", "02-physics": "02-physics", "03-chemistry": "03-chemistry", "04-information": "04-information", "05-biophysics": "05-biophysics", "06-cosmology": "06-cosmology", "07-mind": "07-mind"}


def tokens(text):
    out = []
    for w in re.findall(r"[a-z][a-z0-9]+", (text or "").lower()):
        if w in STOP or len(w) < 3:
            continue
        for suf in ("ies", "es", "s"):
            if w.endswith(suf) and len(w) > len(suf) + 3:
                w = w[: -len(suf)] + ("y" if suf == "ies" else "")
                break
        out.append(w)
    return out


GENERIC = set(tokens(GENERIC_WORDS))


def load_atoms(corpus, index):
    atoms = {}
    for d in index["decks"]:
        p = corpus / d["file"].replace("corpus/", "")
        if not p.exists() or d.get("kind") == "language":
            continue
        for a in json.loads(p.read_text()).get("atoms", []):
            if "title" not in a:
                continue
            text = " ".join([a["title"]] * 3 + [a.get("summary", ""), a.get("depths", {}).get("core", "")[:400]])
            atoms[a["id"]] = {"id": a["id"], "deck": d["id"], "title": a["title"], "titleTokens": set(tokens(a["title"])), "requires": a.get("requires", []), "tf": Counter(tokens(text))}
    return atoms


class Matcher:
    def __init__(self, atoms):
        self.atoms = atoms
        df = Counter()
        for a in atoms.values():
            df.update(a["tf"].keys())
        self.title_df = Counter(w for a in atoms.values() for w in a["titleTokens"])
        n = len(atoms)
        self.idf = {w: math.log((n + 1) / (c + 1)) + 1 for w, c in df.items()}
        self.vec = {}
        for aid, a in atoms.items():
            v = {w: (1 + math.log(c)) * self.idf[w] for w, c in a["tf"].items()}
            norm = math.sqrt(sum(x * x for x in v.values())) or 1
            self.vec[aid] = {w: x / norm for w, x in v.items()}

    def anchored(self, query, title):
        anchors = {w for w in query & title if w not in GENERIC and self.title_df[w] <= TITLE_DF_MAX}
        content = {w for w in title if w not in GENERIC}
        if len(anchors) >= 2 or (anchors and len(anchors) / max(len(content), 1) >= TITLE_COVER):
            return True
        return len(anchors) == 1 and self.title_df[next(iter(anchors))] <= SOLO_DF_MAX and len(content) <= 2

    def score(self, text):
        q = Counter(tokens(text))
        v = {w: (1 + math.log(c)) * self.idf.get(w, 0) for w, c in q.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        out = []
        for aid, av in self.vec.items():
            s = sum(x / norm * av.get(w, 0) for w, x in v.items())
            if s > 0 and self.anchored(set(v), self.atoms[aid]["titleTokens"]):
                out.append((s, aid))
        out.sort(reverse=True)
        return out


def cert_atom_links(certs, atoms):
    syl = json.loads(SYLLABI.read_text())["syllabi"] if SYLLABI.exists() else {}
    m = Matcher(atoms)
    for c in certs:
        s = syl.get(c["id"])
        if s:
            topics, url, method = s["topics"], s["url"], "syllabus"
        elif c.get("stage") != "language":
            topics, url, method = [c["name"]], (c.get("sources") or [None])[0], "name"
        else:
            topics, url, method = [], None, None
        best = {}
        for t in topics:
            for sc, aid in m.score(t)[:MATCH_TOP_PER_TOPIC]:
                if sc > best.get(aid, (0,))[0]:
                    best[aid] = (round(sc, 3), t)
        ranked = sorted(best.items(), key=lambda kv: -kv[1][0])[:MATCH_MAX]
        c["syllabus"] = {"url": url, "method": method, "topics": len(topics), "fetched": (s or {}).get("fetch")} if method else None
        on_page = set((s or {}).get("verifiedTopics", []))
        c["atoms"] = [{"atom": a, "score": sc, "topic": t, "topicOnPage": t in on_page} for a, (sc, t) in ranked]


def related_jobs(onet_dir, jobs):
    rel = defaultdict(list)
    with open(onet_dir / "Related Occupations.txt", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["Relatedness Tier"] == "Primary-Short" and r["O*NET-SOC Code"] in jobs and r["Related O*NET-SOC Code"] in jobs:
                rel[r["O*NET-SOC Code"]].append(r["Related O*NET-SOC Code"])
    return rel


def fill_fields(fields):
    by_parent = defaultdict(list)
    for f in fields.values():
        if len(f["id"]) == 7:
            by_parent[f["id"][:5]].append(f)
            by_parent[f["id"][:2]].append(f)
    for f in fields.values():
        f["jobProvenance"] = "sourced" if f["jobs"] else None
    for f in fields.values():
        if len(f["id"]) == 7 and not f["jobs"] and f["title"] != "Reserved":
            sib = sorted({j for s in by_parent[f["id"][:5]] if s["jobProvenance"] == "sourced" for j in s["jobs"]})
            if sib:
                f["jobs"], f["jobProvenance"] = sib, "editorial"
    for f in fields.values():
        if len(f["id"]) in (2, 5) and not f["jobs"]:
            kids = sorted({j for k in by_parent[f["id"]] for j in k["jobs"]})
            if kids:
                f["jobs"], f["jobProvenance"] = kids, "sourced"
    for f in fields.values():
        if f["id"].endswith("99") and len(f["id"]) == 7 and not f["jobs"] and f["title"] != "Reserved":
            fam = sorted({j for k in by_parent[f["id"][:2]] if k["jobProvenance"] == "sourced" for j in k["jobs"]})
            if fam:
                f["jobs"], f["jobProvenance"] = fam, "editorial"


def load_outcomes():
    try:
        out = subprocess.run(["npx", "--yes", "tsx@4.21.0", "-e", 'import {OUTCOMES} from "./src/lib/academy/outcomes/catalog"; console.log(JSON.stringify(OUTCOMES))'], cwd=ROOT, capture_output=True, text=True, check=True, timeout=180).stdout
        return json.loads(out.strip().splitlines()[-1])
    except (subprocess.SubprocessError, json.JSONDecodeError, IndexError) as e:
        raise SystemExit(f"build-certgraph: outcome export failed: {e}")


def unified(graph, atoms, decks, rel, certificate_jobs, outcomes):
    nodes, edges = [], []
    N = lambda i, t, label, **kw: nodes.append({"id": i, "type": t, "label": label, **kw})
    E = lambda s, t, ty, prov, **kw: edges.append({"s": s, "t": t, "type": ty, "prov": prov, **kw})
    for l in graph["levels"]:
        N("level:" + l["id"], "level", l["name"], stage=l["stage"])
    for d, n in decks.items():
        N("deck:" + d, "deck", d, atoms=n)
    for a in atoms.values():
        N("atom:" + a["id"], "atom", a["title"], deck=a["deck"])
        E("atom:" + a["id"], "deck:" + a["deck"], "atom-deck", "sourced")
        for r in a["requires"]:
            if r in atoms:
                E("atom:" + r, "atom:" + a["id"], "atom-prereq", "editorial")
    for c in graph["certs"]:
        cid = "cert:" + c["id"]
        N(cid, "cert", c["name"], stage=c["stage"])
        for l in sorted({c["level"], *(c.get("levels") or [])}):
            E(cid, "level:" + l, "cert-level", "sourced")
        for j in c["jobs"]:
            E(cid, "job:" + j, "cert-job", "editorial")
        for b in c["atomBranches"]:
            E(cid, "deck:" + b, "cert-deck", "editorial")
        for x in c["atoms"]:
            E(cid, "atom:" + x["atom"], "cert-atom", "editorial", w=x["score"], url=c["syllabus"]["url"])
        for a in c["cefrAtoms"]:
            E(cid, "atom:" + a, "cert-cefr-atom", "sourced")
        if c.get("pack"):
            E(cid, "pack:" + c["pack"], "cert-pack", "editorial")
        for t in c["tracks"]:
            E(cid, "track:" + t, "cert-track", "editorial")
    for j in graph["jobs"]:
        jid = "job:" + j["id"]
        N(jid, "job", j["title"], zone=j["jobZone"])
        if j["level"]:
            E(jid, "level:" + j["level"], "job-level", "editorial")
        for b in j["branches"]:
            if b in decks:
                E(jid, "deck:" + b, "job-deck", "editorial")
        for r in rel.get(j["id"], []):
            if j["id"] < r or j["id"] not in rel.get(r, []):
                E(jid, "job:" + r, "job-related", "sourced")
        for c in j.get("relatedCerts", []):
            E(jid, "cert:" + c, "job-cert-related", "editorial")
    for f in graph["fields"]:
        fid = "field:" + f["id"]
        N(fid, "field", f["title"], certificates=f["id"] in certificate_jobs)
        if len(f["id"]) == 7:
            E(fid, "field:" + f["id"][:5], "field-parent", "sourced")
            for j in f["jobs"]:
                E(fid, "job:" + j, "field-job", f["jobProvenance"])
        elif len(f["id"]) == 5:
            E(fid, "field:" + f["id"][:2], "field-parent", "sourced")
    for p in graph["packs"]:
        N("pack:" + p["id"], "pack", p["name"] or p["language"], cards=p["cards"])
        E("pack:" + p["id"], "lang:" + p["language"], "pack-language", "sourced")
    for t in graph["tracks"]:
        N("track:" + t["id"], "track", t["id"], language=t["language"])
        for o in t["outcomes"]:
            E("track:" + t["id"], "outcome:" + o, "track-outcome", "editorial")
    soc_jobs = defaultdict(list)
    for j in graph["jobs"]:
        soc_jobs[j["soc"]].append(j["id"])
    for o in outcomes:
        N("outcome:" + o["id"], "outcome", o["name"], kind=o["kind"])
        soc = (o.get("pay") or {}).get("soc")
        for j in soc_jobs.get(soc, []):
            E("outcome:" + o["id"], "job:" + j, "outcome-job", "sourced")
    can = graph["canon"]
    for b in can["branches"]:
        N("canon:" + b["id"], "canonBranch", b["id"], url=b["url"])
        if b["deck"]:
            E("canon:" + b["id"], "deck:" + b["deck"], "canon-deck", "editorial")
    for fg in can["figures"]:
        N("figure:" + fg["id"], "canonFigure", fg["name"])
        for b in fg["branches"]:
            E("figure:" + fg["id"], "canon:" + b, "figure-branch", "sourced")
        for w in fg["works"]:
            wid = "work:" + w["id"]
            N(wid, "canonWork", w["title"], year=w.get("year"))
            E(wid, "figure:" + fg["id"], "work-figure", "sourced")
    pol = graph["polingual"]
    for l in pol["languages"]:
        N("lang:" + l["lang"], "language", l["lang"], photons=l["photons"], words=l["words"])
    for rf in pol["rootFamilies"]:
        rid = "roots:" + rf["rootLang"]
        N(rid, "rootFamily", rf["rootLang"], words=rf["words"], roots=rf["roots"])
        for lang, n in rf["byLang"].items():
            E("lang:" + lang, rid, "language-rootFamily", "sourced", w=n)
    for e in pol["etymology"]:
        E("lang:" + e["lang"], "lang:" + e["ancLang"], "etymology-" + e["rel"], "sourced", w=e["words"])
    ids = {n["id"] for n in nodes}
    for e in edges:
        for k in ("s", "t"):
            if e[k] not in ids:
                ids.add(e[k])
                typ = e[k].split(":", 1)[0]
                nodes.append({"id": e[k], "type": {"lang": "language", "roots": "rootFamily"}.get(typ, typ), "label": e[k].split(":", 1)[1], "stub": True})
    return nodes, edges


def load_canon():
    figs = json.loads(FIGURES.read_text())["figures"]
    dirs = sorted({b for f in figs for b in f["branches"] + (f.get("cross_branches") or [])} | set(CANON_DIR_TO_DECK))
    branches = [{"id": d, "url": CANON_TREE + d, "deck": CANON_DIR_TO_DECK.get(d)} for d in dirs]
    figures = []
    for f in figs:
        works = [{"id": f"{f['id']}-{i}", "title": w["title"], "year": w.get("year")} for i, w in enumerate(f.get("primary_works") or [])]
        figures.append({"id": f["id"], "name": f["name"], "branches": f["branches"] + (f.get("cross_branches") or []), "works": works})
    return {"source": "canon-figures/figures.json", "branches": branches, "figures": figures}


def load_precision():
    p = ROOT / "data" / "certgraph" / "atom-link-labels.json"
    if not p.exists():
        return None
    doc = json.loads(p.read_text())
    labels = doc["labels"]
    good = sum(1 for l in labels if l["correct"])
    return {"labelled": len(labels), "correct": good, "precision": round(good / len(labels), 3) if labels else None, "labelledBy": doc["labelledBy"], "date": doc["date"], "file": "data/certgraph/atom-link-labels.json"}


def load_polingual():
    if not POLINGUAL.exists():
        raise SystemExit("build-certgraph: run scripts/certgraph-polingual-summary.py first")
    return json.loads(POLINGUAL.read_text())

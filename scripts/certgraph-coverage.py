#!/usr/bin/env python3
import datetime
import glob
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import certgraph_links as links
from certgraph_links import GENERIC, tokens

ROOT = Path(__file__).resolve().parent.parent
BLUEPRINTS = ROOT / "data" / "certgraph" / "blueprints"
OPEN_INDEX = ROOT / "data" / "opensources" / "index"
CORPUS = ROOT / "learning" / "app" / "corpus"
GRAPH = ROOT / "src" / "lib" / "academy" / "certgraph" / "graph.json"
OUT = ROOT / "data" / "certgraph" / "coverage.json"
HOLDOUT_V2 = ROOT / "data" / "certgraph" / "coverage-holdout-v2.json"
HOLDOUT = ROOT / "data" / "certgraph" / "coverage-holdout.json"
GOLD = ROOT / "data" / "certgraph" / "coverage-gold.json"

OUTLINED = {"fetched", "framework-mapped"}
MATCHES_KEPT = 3
SECTION_NOISE = set(tokens("introduction overview summary review exercise exercises chapter key terms references preface appendix problem problems question questions answer answers activity activities lab glossary index section part unit module lesson case study conclusion further reading homework solution solutions practice test quiz quizzes lecture experiment awareness identify configure describe evaluate implement manage create explain apply determine inspect diagnose perform demonstrate understand recognize select assignment prepare"))
KNOWLEDGE_DECKS = {"01-mathematics", "02-physics", "03-chemistry", "04-information", "05-biophysics", "06-cosmology", "07-mind"}
PACK_TOPICS = re.compile(r"^(overall )?reading|reading (for|correspondence|instructions|as)|vocabulary|orthograph|phonolog")
JUNK_TOPIC = re.compile(r"last updated|^page \d|considerations include$", re.I)
TRACK_TOPICS = re.compile(r"instructions|information exchange|goal-oriented co-operation|obtaining goods|notes, messages")


def norm_topic(name):
    return re.sub(r"\s+", " ", name.strip().lower())


def topic_weights(domains):
    flag = None
    dw = []
    for d in domains:
        if "weightPct" in d and d["weightPct"] is not None:
            dw.append(float(d["weightPct"]))
            flag = flag or "weightPct"
        elif d.get("weightRange"):
            lo, hi = d["weightRange"][0], d["weightRange"][-1]
            dw.append((float(lo) + float(hi)) / 2)
            flag = "weightRange-midpoint"
        else:
            dw.append(None)
    if flag is None or any(w is None for w in dw):
        return None, None
    total = sum(dw) or 1
    out = []
    for d, w in zip(domains, dw):
        n = max(len(d["topics"]), 1)
        out.append([w / total * 100 / n] * len(d["topics"]))
    return out, flag


DOMAIN_WORDS = {
    "math": "math mathematics calculus algebra precalculus geometry trigonometry",
    "statistics": "stats statistics statistical probability",
    "physics": "phys physics mechanics electricity magnetism",
    "chemistry": "chem chemistry chemical",
    "biology": "bio biology life ecology",
    "earth": "geo geology earth environmental environment hydrology water wastewater",
    "economics": "economics macroeconomics microeconomics econ socialsci social sciences",
    "business": "biz business accounting finance financial audit governance securities investment finra isaca",
    "computing": "computer computing programming software linux network networking security cloud database data azure aws gcp google microsoft cisco juniper lpic sql java python language machine learning devops kubernetes",
    "aviation": "aviation aircraft airplane pilot flight faa airman",
    "engineering": "eng engineering workforce hvac mechanical electrical civil structural construction mining architectural ncees surveying",
    "automotive": "automotive ase vehicle automobile",
    "history": "history historical human humanities government politics political socialsci social",
}
DOMAIN_TOKENS = {d: set(tokens(w)) for d, w in DOMAIN_WORDS.items()}
LIB_PREFIX = re.compile(r"^libretexts:([a-z]+)-")
ATOM_TITLE_COVER = 0.5
SECTIONS_KEPT = 5
HEAD_DF_MAX = 80
SUPPORT_MIN = 0.8
SPECIFICITY_MIN = 0.34
SECTION_NOISE_VERBS = set(tokens("identify configure describe evaluate implement manage create explain apply determine inspect diagnose perform demonstrate understand recognize select prepare"))
AIRCRAFT = [("helicopter", "helicopter"), ("rotorcraft", "helicopter"), ("gyroplane", "gyroplane"), ("balloon", "balloon"), ("glider", "glider"), ("weight-shift", "weight-shift"), ("powered parachute", "powered-parachute"), ("powered-lift", "powered-lift")]
PAREN = re.compile(r"\([^)]*\)?")
BODY_RARE_DF = 300
SECTION_TERMS = ROOT / "data" / "opensources" / "section-terms.jsonl.gz"
BM25_K1 = 1.2
BM25_B = 0.75
BM25_CANDIDATES = 400
FAA_SUBSECTIONS = ROOT / "data" / "opensources" / "faa-subsections.json"
CHAPTER = re.compile(r"^Chapter (\d+):")


def domains_of(text):
    t = set(tokens(text))
    return {d for d, ws in DOMAIN_TOKENS.items() if t & ws}


def content(text):
    return {w for w in tokens(text) if w not in SECTION_NOISE and w not in GENERIC_SECTION}


GENERIC_SECTION = set(tokens("the and of for with basic general other using use"))
SCOPE_STOP = set(tokens("introduction introductory principles fundamentals fundamental book books guide handbook edition volume course college university general applied open text textbook primer manual tutorial shelf learning first second third concepts essentials survey modern understanding"))


class SectionIndex:
    def __init__(self):
        import math
        self.math = math
        subs = json.loads(FAA_SUBSECTIONS.read_text())["works"] if FAA_SUBSECTIONS.exists() else {}
        self.rows = []
        self.post = defaultdict(list)
        df = Counter()
        label_df = Counter()
        total_len = 0
        for f in sorted(glob.glob(str(OPEN_INDEX / "*.jsonl.gz"))):
            with gzip.open(f, "rt") as h:
                for line in h:
                    r = json.loads(line)
                    if not r.get("usable"):
                        continue
                    title = r.get("sectionTitle") or ""
                    heads = []
                    m = CHAPTER.match(title)
                    if m and r.get("work") in subs:
                        heads = subs[r["work"]].get(m.group(1), [])
                    tt = content(re.sub(r"^[\d.]+:?\s*", "", title))
                    if not tt and not heads:
                        continue
                    path = r.get("sectionPath") or ""
                    bag = Counter()
                    for w in tt:
                        bag[w] += 2
                    for w in content(path):
                        bag[w] += 1
                    for hd in heads:
                        for w in content(hd):
                            bag[w] += 2
                    lib = LIB_PREFIX.match(r["sourceId"])
                    doms = domains_of(" ".join([r.get("work") or "", " ".join(r.get("subjects") or []), lib.group(1) if lib else "", r["sourceId"].split(":")[0]]))
                    i = len(self.rows)
                    self.rows.append({"id": r["sourceId"], "title": title, "url": r.get("url"), "licence": r.get("licence"), "language": r.get("language") or "en", "tt": tt, "subs": [(hd, content(hd), set()) for hd in heads], "terms": set(), "subTerms": set(), "work": r.get("work"), "scope": content(" ".join([r.get("work") or "", " ".join(r.get("subjects") or [])])) - SCOPE_STOP, "category": aircraft_category(" ".join([r.get("work") or "", title])), "domains": doms, "bag": bag, "len": sum(bag.values())})
                    total_len += sum(bag.values())
                    df.update(bag.keys())
                    label_df.update(tt | {w for hd in heads for w in content(hd)})
                    for w in bag:
                        self.post[w].append(i)
        by_url = defaultdict(list)
        for i, r in enumerate(self.rows):
            if r["url"]:
                by_url[r["url"]].append(i)
        if SECTION_TERMS.exists():
            with gzip.open(SECTION_TERMS, "rt") as h:
                for line in h:
                    e = json.loads(line)
                    terms = set(e["terms"])
                    for i in by_url.get(e["url"], []):
                        r = self.rows[i]
                        if e.get("heading"):
                            r["subs"].append((e["heading"], content(e["heading"]), terms))
                            r["subTerms"] |= terms
                            label_df.update(content(e["heading"]))
                            new = {w: 2 for w in content(e["heading"])}
                        else:
                            r["terms"] |= terms
                            r["subs"] += [(hd, content(hd), set()) for hd in e["heads"]]
                            label_df.update({w for hd in e["heads"] for w in content(hd)})
                            new = {w: 2 for hd in e["heads"] for w in content(hd)}
                        for w in terms:
                            new.setdefault(w, 1)
                        for w, k in new.items():
                            if w not in r["bag"]:
                                self.post[w].append(i)
                                df[w] += 1
                            r["bag"][w] += k
                            r["len"] += k
                            total_len += k
        self.df = df
        self.label_df = label_df
        self.n = len(self.rows)
        self.avg = total_len / max(self.n, 1)

    def idf(self, w):
        n = self.df.get(w, 0)
        return self.math.log(1 + (self.n - n + 0.5) / (n + 0.5))

    def bm25(self, q):
        scores = Counter()
        for w in q:
            idf = self.idf(w)
            for i in self.post.get(w, []):
                r = self.rows[i]
                f = r["bag"][w]
                scores[i] += idf * f * (BM25_K1 + 1) / (f + BM25_K1 * (1 - BM25_B + BM25_B * r["len"] / self.avg))
        return scores.most_common(BM25_CANDIDATES)

    def supported(self, q, label, terms):
        if not terms:
            return True
        return len(q & (label | terms)) / len(q) >= SUPPORT_MIN

    def precise(self, q, label, seq, strict=False):
        if not label:
            return False
        if strict and not (label == q or q <= label):
            return False
        if label == q:
            w = next(iter(q))
            return len(q) >= 2 or (len(w) >= 5 and self.label_df.get(w, 0) <= HEAD_DF_MAX)
        if label <= q:
            return len(label) >= 2 and contiguous(seq, label)
        if q <= label:
            return len(q) >= 2 and len(label) - len(q) <= 1
        rare = {w for w in q & label if self.label_df.get(w, 0) <= 60}
        return len(rare) >= 2 and len(q & label) / len(label) >= 0.5

    def specific(self, q, r, hit, qraw=None):
        label = set(tokens(re.sub(r"^[\d.]+:?\s*", "", hit))) - GENERIC_SECTION
        qq = q | ((qraw or set()) & label)
        if not label or len(qq & label) / len(qq) < SPECIFICITY_MIN:
            return False
        broad = hit == r["title"] and (CHAPTER.match(hit) or re.match(r"(?i)chapter[:\s]", hit) or hit.strip().lower() == (r.get("work") or "").strip().lower())
        return not broad or q <= label | r["terms"] | r["subTerms"]

    def match(self, topic, cert_domains, language, ctx=frozenset(), cert_vocab=frozenset(), category=None):
        q = content(PAREN.sub(" ", topic).split(" including ")[0]) or content(topic)
        seq = [w for w in tokens(topic) if w in q]
        out = []
        if not q:
            return out
        for i, sc in self.bm25(q):
            r = self.rows[i]
            if r["language"] != language or not (r["domains"] & cert_domains):
                continue
            if cert_vocab and not (r["scope"] & cert_vocab):
                continue
            if category and r["category"] and r["category"] != category:
                continue
            hit = None
            allterms = r["terms"] | r["subTerms"]
            if len(q) == 1 and allterms and ctx and not (ctx & allterms):
                continue
            strict = not allterms
            if self.precise(q, r["tt"], seq, strict) and self.supported(q, r["tt"], allterms):
                hit = r["title"]
            else:
                hit = next((hd for hd, hc, ht in r["subs"] if self.precise(q, hc, seq, strict and not ht) and self.supported(q, hc, ht | r["terms"])), None)
            if not hit and len(q) >= 2:
                labels = r["tt"].union(*[hc for _, hc, _ in r["subs"]]) if r["subs"] else r["tt"]
                body = r["terms"].union(*[ht for _, _, ht in r["subs"]]) if r["subs"] else r["terms"]
                if q <= labels | body and 2 * len(q & labels) >= len(q) and any(self.label_df.get(w, 0) <= BODY_RARE_DF for w in q & labels):
                    hit = next((hd for hd, hc, ht in r["subs"] if q <= hc | ht), r["title"])
            if hit and self.specific(q, r, hit, set(tokens(topic)) - GENERIC_SECTION - SECTION_NOISE_VERBS):
                out.append((round(sc, 2), r, hit))
        return out[:SECTIONS_KEPT]


def contiguous(seq, label):
    n = len(label)
    return any(set(seq[i:i + n]) == label for i in range(len(seq) - n + 1))


def atom_matches(matcher, decks, text):
    q = set(tokens(text))
    out = []
    for sc, aid in matcher.score(text):
        a = matcher.atoms[aid]
        if decks and a["deck"] not in decks:
            continue
        title = {w for w in a["titleTokens"] if w not in GENERIC}
        if title and len(title & q) / len(title) < ATOM_TITLE_COVER:
            continue
        out.append((round(sc, 3), aid))
    return out[:MATCHES_KEPT] if q else []


def aircraft_category(text):
    t = text.lower()
    return next((cat for k, cat in AIRCRAFT if k in t), None)


def cert_category(cert):
    if not cert["id"].startswith("faa-"):
        return None
    return aircraft_category(cert["id"].replace("-", " ") + " " + cert["name"]) or "airplane"


def cert_scope(cert, bp):
    extra = "aviation flight aircraft airplane faa airman" if cert["id"].startswith("faa-") else ""
    return content(extra + " " + " ".join([cert["name"], cert.get("body") or ""] + [d["name"] for d in bp["domains"]] + [t["name"] for d in bp["domains"] for t in d["topics"]])) - SCOPE_STOP


def cert_domains(cert, bp):
    own = domains_of(" ".join([cert["id"].replace("-", " "), cert["name"], cert.get("body") or ""]))
    return own or domains_of(" ".join(d["name"] for d in bp["domains"]))


def language_matches(cert, name):
    out = []
    n = name.lower()
    if cert.get("pack") and PACK_TOPICS.search(n):
        out.append({"kind": "pack", "id": cert["pack"], "score": None, "provenance": "editorial"})
    for t in cert.get("tracks") or []:
        if TRACK_TOPICS.search(n):
            out.append({"kind": "track", "id": t, "score": None, "provenance": "editorial"})
    return out


def pct(part, whole):
    return round(100 * part / whole, 1) if whole else None


def topic_matches(c, bp, name, matcher, sections, domain=""):
    if bp["provenance"] == "framework-mapped":
        return language_matches(c, name)
    decks = [b for b in c.get("atomBranches") or [] if b in KNOWLEDGE_DECKS]
    doms = cert_domains(c, bp)
    language = c.get("language") or "en"
    m = [{"kind": "atom", "id": a, "score": s, "provenance": "editorial"} for s, a in atom_matches(matcher, decks, name)]
    m += [{"kind": "open-section", "id": r["id"], "title": r["title"], "heading": hit, "url": r["url"], "licence": r["licence"], "score": s, "provenance": "editorial"} for s, r, hit in sections.match(name, doms, language, frozenset(content(domain + " " + c["name"])), frozenset(cert_scope(c, bp)), cert_category(c))]
    return m


def gold(certs=None, matcher=None, sections=None):
    if certs is None:
        certs = {c["id"]: c for c in json.loads(GRAPH.read_text())["certs"]}
        matcher = links.Matcher(links.load_atoms(CORPUS, json.loads((CORPUS / "index.json").read_text())))
        sections = SectionIndex()
    doc = json.loads(GOLD.read_text())
    cache = {}

    def run(cid, topic):
        if (cid, topic) not in cache:
            bp = json.loads((BLUEPRINTS / f"{cid}.json").read_text())
            dom = next((d["name"] for d in bp["domains"] for t in d["topics"] if t["name"] == topic), "")
            cache[(cid, topic)] = topic_matches(certs[cid], bp, topic, matcher, sections, dom)
        return cache[(cid, topic)]

    def same(m, item):
        if m["kind"] != item["kind"] or m["id"] != item["match"]:
            return False
        return item["kind"] == "atom" or not item.get("title") or m.get("title") == item["title"]

    produced = [(it, any(same(m, it) for m in run(it["cert"], it["topic"]))) for it in doc["precision"]]
    hits = [it for it, p in produced if p]
    good = sum(1 for it in hits if it["correct"])
    found = 0
    misses = []
    for it in doc["recall"]:
        ms = run(it["cert"], it["topic"])
        if "match" in it:
            ok = any(m["kind"] == it["kind"] for m in ms)
        else:
            ok = any(m["kind"] == "open-section" and m["id"].startswith(it["sourcePrefix"]) and any(x.lower() in (m.get("title") or "").lower() or x.lower() in (m.get("heading") or "").lower() for x in it["titleContains"]) for m in ms)
        found += ok
        if not ok:
            misses.append(f"{it['cert']}|{it['topic']}")
    wrong = [f"{it['cert']}|{it['topic']}|{it['match']}" for it in hits if not it["correct"]]
    hold = json.loads(HOLDOUT.read_text()) if HOLDOUT.exists() else {"matches": [], "uncovered": []}
    h_hits = [it for it in hold["matches"] if any(same(m, it) for m in run(it["cert"], it["topic"]))]
    h_exists = [it for it in hold["uncovered"] if it["sectionExists"]]
    h_found = [it for it in h_exists if run(it["cert"], it["topic"])]
    h_empty = [it for it in hold["uncovered"] if not it["sectionExists"]]
    holdout = {
        "file": "data/certgraph/coverage-holdout.json",
        "matchesStillProduced": len(h_hits),
        "precision": round(sum(it["correct"] for it in h_hits) / len(h_hits), 3) if h_hits else None,
        "recallItems": len(h_exists),
        "recall": round(len(h_found) / len(h_exists), 3) if h_exists else None,
        "emptyTopicsGivenAMatch": sum(1 for it in h_empty if run(it["cert"], it["topic"])),
    }
    v2 = json.loads(HOLDOUT_V2.read_text()) if HOLDOUT_V2.exists() else None
    holdout_v2 = None
    if v2:
        produced = [it for it in v2["matches"] if any(same(m, it) for m in run(it["cert"], it["topic"]))]
        exists = [it for it in v2["uncovered"] if it["sectionExists"]]
        found_v2 = [it for it in exists if run(it["cert"], it["topic"])]
        holdout_v2 = {
            "file": "data/certgraph/coverage-holdout-v2.json",
            "floors": v2["floors"],
            "baselinePrecision": v2.get("baseline", {}).get("precision"),
            "labelledMatchesStillProduced": len(produced),
            "precision": round(sum(it["correct"] for it in produced) / len(produced), 3) if produced else None,
            "recallItems": len(exists),
            "recall": round(len(found_v2) / len(exists), 3) if exists else None,
            "emptyTopicsGivenAMatch": sum(1 for it in v2["uncovered"] if not it["sectionExists"] and run(it["cert"], it["topic"])),
        }
        holdout_v2["floorsMet"] = bool(holdout_v2["precision"] is not None and holdout_v2["precision"] >= v2["floors"]["precision"] and (holdout_v2["recall"] or 0) >= v2["floors"]["recall"])
    return {"file": "data/certgraph/coverage-gold.json", "holdout": holdout, "holdoutV2": holdout_v2, "precisionItemsProduced": len(hits), "precision": round(good / len(hits), 3) if hits else None, "recallItems": len(doc["recall"]), "recall": round(found / len(doc["recall"]), 3), "wrongProduced": wrong, "recallMisses": misses}


def main():
    graph = json.loads(GRAPH.read_text())
    certs = {c["id"]: c for c in graph["certs"]}
    index = json.loads((CORPUS / "index.json").read_text())
    atoms = links.load_atoms(CORPUS, index)
    matcher = links.Matcher(atoms)
    sections = SectionIndex()
    out_certs = {}
    gap = defaultdict(lambda: {"certs": set(), "jobs": set(), "language": False, "name": None})
    totals = Counter()
    for cid, c in sorted(certs.items()):
        p = BLUEPRINTS / f"{cid}.json"
        bp = json.loads(p.read_text()) if p.exists() else {}
        if bp.get("provenance") not in OUTLINED or not bp.get("domains"):
            out_certs[cid] = {"status": "no outline", "provenance": bp.get("provenance")}
            totals["noOutline"] += 1
            continue
        is_lang = bp["provenance"] == "framework-mapped"
        language = c.get("language") or "en"
        decks = [b for b in c.get("atomBranches") or [] if b in KNOWLEDGE_DECKS]
        doms = cert_domains(c, bp)
        weights, flag = topic_weights(bp["domains"])
        topics = []
        for di, d in enumerate(bp["domains"]):
            for ti, t in enumerate(d["topics"]):
                m = topic_matches(c, bp, t["name"], matcher, sections, d["name"])
                kinds = sorted({x["kind"] for x in m})
                topics.append({"domain": d["name"], "name": t["name"], "weight": round(weights[di][ti], 3) if weights else None, "coveredBy": kinds, "matches": m})
                if not m and not JUNK_TOPIC.search(t["name"]):
                    g = gap[(is_lang, norm_topic(t["name"]))]
                    g["name"] = t["name"]
                    g["language"] = is_lang
                    g["certs"].add(cid)
                    g["jobs"].update(c.get("jobs") or [])
        n = len(topics)
        by = lambda pred: sum(1 for t in topics if pred(t))
        wby = lambda pred: round(sum(t["weight"] for t in topics if pred(t)), 1) if weights else None
        teach = lambda t: bool(t["coveredBy"])
        rec = {
            "status": "outline",
            "provenance": bp["provenance"],
            "sourceUrl": bp.get("sourceUrl"),
            "topics": n,
            "weightBasis": flag,
            "topicPct": {"any": pct(by(teach), n), "atom": pct(by(lambda t: "atom" in t["coveredBy"]), n), "openSection": pct(by(lambda t: "open-section" in t["coveredBy"]), n), "pack": pct(by(lambda t: "pack" in t["coveredBy"]), n), "track": pct(by(lambda t: "track" in t["coveredBy"]), n), "none": pct(by(lambda t: not t["coveredBy"]), n)},
            "weightPct": None if not weights else {"any": wby(teach), "atom": wby(lambda t: "atom" in t["coveredBy"]), "openSection": wby(lambda t: "open-section" in t["coveredBy"]), "none": wby(lambda t: not t["coveredBy"])},
            "topicList": topics,
        }
        out_certs[cid] = rec
        totals["outline"] += 1
    gaps = sorted(
        ({"topic": g["name"], "language": g["language"], "certs": sorted(g["certs"]), "certCount": len(g["certs"]), "jobCount": len(g["jobs"])} for g in gap.values()),
        key=lambda g: (-g["certCount"], -g["jobCount"], g["topic"]),
    )
    doc = {
        "generated": datetime.date.today().isoformat(),
        "method": {
            "atoms": "anchored rare-token rule of scripts/certgraph_links.py over Academy atom titles; cert knowledge decks filter atoms when the cert names any",
            "openSections": f"usable sections only; BM25 over section title, path and, for FAA handbook chapters, the transcribed subsection headings in data/opensources/faa-subsections.json picks {BM25_CANDIDATES} candidates; a candidate stays when its title or one heading is contained in the topic, contains the topic with at most one extra token, or shares two rare tokens covering half of it; section and cert must share a subject domain from DOMAIN_WORDS and a language",
            "language": "CEFR descriptors: a Polingual pack covers reading and vocabulary descriptors, an Academy language track covers instruction and information exchange descriptors; both editorial",
            "weights": "domain weightPct, or the weightRange midpoint flagged as weightRange-midpoint, split evenly across the domain topics; null when any domain lacks a weight",
            "noOutline": "certs whose blueprint is blocked, unverified or none-published carry status no outline and no coverage number",
        },
        "totals": dict(totals),
        "precision": (g := gold(certs, matcher, sections)),
        "display": display_rule(g),
        "status": "estimate",
        "evidence": {"goldTunedOnOwnLabels": True, "holdoutSeenBeforeFinalTuning": True, "independentPrecision": [0.83, 0.85, 0.70], "independentReviewer": "bkt-5hm1y critic rounds 1 to 3"},
        "certs": out_certs,
        "gaps": gaps,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")))
    attach(graph, doc)
    GRAPH.write_text(json.dumps(graph, ensure_ascii=False, separators=(",", ":")))
    outl = [r for r in out_certs.values() if r["status"] == "outline"]
    nonlang = [r for r in outl if r["provenance"] == "fetched"]
    json.dump({
        "outlined": len(outl),
        "noOutline": totals["noOutline"],
        "above50": sum(1 for r in outl if r["topicPct"]["any"] > 50),
        "above80": sum(1 for r in outl if r["topicPct"]["any"] > 80),
        "fetchedAbove50": sum(1 for r in nonlang if r["topicPct"]["any"] > 50),
        "fetchedAbove80": sum(1 for r in nonlang if r["topicPct"]["any"] > 80),
        "topGaps": [(g["topic"], g["certCount"], g["jobCount"]) for g in gaps if not g["language"]][:10],
        "topLanguageGaps": [(g["topic"], g["certCount"]) for g in gaps if g["language"]][:3],
    }, sys.stdout, ensure_ascii=False, indent=1)


GOLD_FLOORS = {"precision": 0.85, "recall": 0.6}


def waiver(gate, measured, floor, reason):
    return {"gate": gate, "measured": measured, "floor": floor, "reason": reason, "date": datetime.date.today().isoformat()}


def display_rule(g):
    failures = []
    if (g.get("precision") or 0) < GOLD_FLOORS["precision"]:
        failures.append(waiver("gold.precision", g.get("precision"), GOLD_FLOORS["precision"], "matcher precision on the gold set is below its floor"))
    if (g.get("recall") or 0) < GOLD_FLOORS["recall"]:
        failures.append(waiver("gold.recall", g.get("recall"), GOLD_FLOORS["recall"], "matcher recall on the gold set is below its floor"))
    v2 = g.get("holdoutV2") or {}
    floors = v2.get("floors") or {"precision": 0.85, "recall": 0.5}
    if (v2.get("precision") or 0) < floors["precision"]:
        failures.append(waiver("holdoutV2.precision", v2.get("precision"), floors["precision"], "precision on the preregistered holdout v2 is below its floor"))
    if (v2.get("recall") or 0) < floors["recall"]:
        failures.append(waiver("holdoutV2.recall", v2.get("recall"), floors["recall"], "recall on the preregistered holdout v2 is below its floor"))
    return {"numbersShown": not failures, "goldFloors": GOLD_FLOORS, "knownFailures": failures, "rule": "coverage percentages, weight shares and gap rankings show only when the gold floors and the preregistered holdout v2 floors are met"}


def attach(graph, doc):
    summary = {}
    shown = doc.get("display", {}).get("numbersShown", True)
    for cid, r in doc["certs"].items():
        if r["status"] == "outline" and not shown:
            summary[cid] = {"status": "outline", "numbers": "hidden"}
        elif r["status"] != "outline":
            summary[cid] = {"status": "no outline"}
        else:
            summary[cid] = {"status": "outline", "topics": r["topics"], "topicPct": r["topicPct"]["any"], "atomPct": r["topicPct"]["atom"], "openPct": r["topicPct"]["openSection"], "weightPct": (r["weightPct"] or {}).get("any"), "weightBasis": r["weightBasis"]}
    for c in graph["certs"]:
        c["coverage"] = summary.get(c["id"], {"status": "no outline"})
    graph["sources"]["coverage"] = {"file": "data/certgraph/coverage.json", "generated": doc["generated"], "precision": doc["precision"], "status": doc["status"], "evidence": doc["evidence"]}


if __name__ == "__main__":
    json.dump(gold(), sys.stdout, indent=1) if "--gold" in sys.argv else main()

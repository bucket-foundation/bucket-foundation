#!/usr/bin/env python3
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import certgraph_links as links

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "certgraph-raw"
ONET = RAW / "db_30_2_text"
CURATED = ROOT / "data" / "certgraph" / "curated-certs.json"
CATALOG = ROOT / "data" / "certgraph" / "catalog-certs.json"
CORPUS = ROOT / "learning" / "app" / "corpus"
PACKS = Path.home() / "agfarms" / ".polingual-packs"
OUT_DIR = ROOT / "src" / "lib" / "academy" / "certgraph"

ONET_DB = "https://www.onetcenter.org/database.html"
ONET_OCC = "https://www.onetonline.org/link/summary/"
CIP_URL = "https://nces.ed.gov/ipeds/cipcode/resources.aspx?y=56"
IPEDS_URL = "https://nces.ed.gov/ipeds/datacenter/DataFiles.aspx?year=2024&surveyNumber=3"
ESCO_XWALK = "https://esco.ec.europa.eu/en/use-esco/other-crosswalks"
LICENSE_FINDER = "https://www.careeronestop.org/Toolkit/Training/find-licenses.aspx"
COS_URL = "https://www.careeronestop.org/Developers/Data/occupational-licenses.aspx"
KAIKKI = "https://kaikki.org"
KELLY_LEEDS = "https://ssharoff.github.io/kelly/"
KELLY_SV = "https://spraakbanken.gu.se/en/resources/kelly"

SOURCES = {
    "onet": {
        "name": "O*NET 30.2 Database",
        "url": ONET_DB,
        "license": "CC BY 4.0",
        "licenseUrl": "https://www.onetcenter.org/license_db.html",
        "attribution": "This data includes information from the O*NET 30.2 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the CC BY 4.0 license. O*NET is a trademark of USDOL/ETA. Bucket Foundation has modified all or some of this information. USDOL/ETA has not approved, endorsed, or tested these modifications.",
        "modified": True,
    },
    "cip": {"name": "Classification of Instructional Programs 2020", "url": CIP_URL, "license": "U.S. federal government work, public domain", "attribution": "NCES, U.S. Department of Education", "modified": True},
    "cipSoc": {"name": "CIP 2020 to SOC 2018 crosswalk", "url": CIP_URL, "license": "U.S. federal government work, public domain", "attribution": "NCES and BLS", "modified": True},
    "ipeds": {"name": "IPEDS Completions 2023-24, file C2024_A", "url": IPEDS_URL, "counts": "completions across first and second majors (MAJORNUM 1 and 2), so a double major counts twice", "license": "U.S. federal government work, public domain", "attribution": "NCES, Integrated Postsecondary Education Data System", "modified": True},
    "esco": {"name": "ESCO v1.1.0 occupations and skills, ESCO-O*NET crosswalk v1 2022", "url": ESCO_XWALK, "license": "CC BY 4.0 under the Commission reuse decision 2011/833/EU: the legal notice linked from every esco.ec.europa.eu page reads 'content owned by the EU on this website is licensed under the Creative Commons Attribution 4.0 International (CC BY 4.0) licence'", "licenseUrl": "https://commission.europa.eu/legal-notice_en", "licenseRetrieved": "2026-11-26", "attribution": "ESCO, European Commission; crosswalk by the ESCO Secretariat with USDOL/ETA", "modified": True},
    "careerOneStop": {"name": "CareerOneStop License Finder", "url": LICENSE_FINDER, "license": "Link only. The site footer reads Copyright 2026 State of Minnesota and no terms of use or public domain statement was found on 2026-11-26, so no license rows ship", "attribution": "CareerOneStop, sponsored by the U.S. Department of Labor, Employment and Training Administration", "modified": False},
    "kelly": {"name": "Swedish Kelly list", "url": KELLY_SV, "license": "CC BY 4.0 per the Sprakbanken download table; page text also states 'distributed under the license agreement CC-BY-SA 3.0, LGPL 3.0'", "licenseUrl": "https://spraakbanken.gu.se/en/resources/kelly", "licenseRetrieved": "2026-11-26", "attribution": "Swedish Kelly list, Sprakbanken Text, University of Gothenburg; Volodina and Johansson Kokkinakis 2012", "modified": True, "excluded": "Kelly lists for en, it, ru, ar, zh at " + KELLY_LEEDS + " are CC BY-NC-SA 2.0 and are used only in local analysis kept out of git"},
    "packs": {"name": "Polingual word packs, Wiktionary via Kaikki", "url": KAIKKI, "license": "CC BY-SA 4.0 and GFDL, inherited from Wiktionary", "licenseUrl": "https://en.wiktionary.org/wiki/Wiktionary:Copyrights", "attribution": "Wiktionary contributors via Kaikki", "modified": True},
}

DIACRITICS = re.compile("[ً-ْٰـ]")
SHIPPED_CEFR = {"sv"}


def tsv(name):
    with open(ONET / name, encoding="utf-8") as f:
        yield from csv.DictReader(f, delimiter="\t")


def norm(lang, w):
    w = unicodedata.normalize("NFC", w.strip())
    if lang == "ar":
        w = DIACRITICS.sub("", w)
    return w.lower()


def load_jobs(cur):
    isced_map = cur["onetEducationToIsced"]["map"]
    kmap = cur["knowledgeToBranch"]["map"]
    kthr = cur["knowledgeToBranch"]["threshold"]
    jobs = {}
    for r in tsv("Occupation Data.txt"):
        code = r["O*NET-SOC Code"]
        jobs[code] = {"id": code, "soc": code[:7], "title": r["Title"], "jobZone": None, "level": None, "branches": [], "fields": [], "certs": [], "esco": [], "licenseFinder": LICENSE_FINDER, "source": ONET_OCC + code}
    for r in tsv("Job Zones.txt"):
        if r["O*NET-SOC Code"] in jobs:
            jobs[r["O*NET-SOC Code"]]["jobZone"] = int(r["Job Zone"])
    edu = defaultdict(dict)
    for r in tsv("Education, Training, and Experience.txt"):
        if r["Element ID"] == "2.D.1" and r["Scale ID"] == "RL":
            edu[r["O*NET-SOC Code"]][r["Category"]] = float(r["Data Value"])
    for code, cats in edu.items():
        if code in jobs and cats:
            top = max(cats.items(), key=lambda kv: (kv[1], -int(kv[0])))[0]
            jobs[code]["level"] = isced_map.get(top)
            jobs[code]["onetEducationCategory"] = int(top)
    for r in tsv("Knowledge.txt"):
        code, el = r["O*NET-SOC Code"], r["Element ID"]
        if r["Scale ID"] == "IM" and el in kmap and code in jobs and float(r["Data Value"]) >= kthr:
            if kmap[el] not in jobs[code]["branches"]:
                jobs[code]["branches"].append(kmap[el])
    return jobs


def load_fields(jobs):
    fields = {}
    with open(RAW / "CIPCode2020.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            code = r["CIPCode"].strip('="')
            fields[code] = {"id": code, "family": r["CIPFamily"].strip('="'), "title": r["CIPTitle"].strip().rstrip("."), "jobs": [], "degrees": [], "source": CIP_URL}
    ws = openpyxl.load_workbook(RAW / "CIP2020_SOC2018_Crosswalk.xlsx", read_only=True)["CIP-SOC"]
    rows = ws.iter_rows(values_only=True)
    head = list(next(rows))
    ci, si = head.index("CIP2020Code"), head.index("SOC2018Code")
    by_soc = defaultdict(list)
    for j in jobs.values():
        by_soc[j["soc"]].append(j)
    links = 0
    for row in rows:
        cip, soc = str(row[ci] or "").strip(), str(row[si] or "").strip()
        if cip in fields and soc in by_soc:
            for j in by_soc[soc]:
                if j["id"] not in fields[cip]["jobs"]:
                    fields[cip]["jobs"].append(j["id"])
                    j["fields"].append(cip)
                    links += 1
    return fields, by_soc, links


def load_degrees(cur, fields, jobs):
    amap = cur["ipedsAwardToIsced"]["map"]
    names = cur["ipedsAwardToIsced"]["names"]
    comp = Counter()
    inst = defaultdict(set)
    with open(RAW / "C2024_a.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            cip, aw = r["CIPCODE"].strip('"'), r["AWLEVEL"].strip()
            if aw not in amap or cip not in fields or len(cip) != 7:
                continue
            n = int(r["CTOTALT"] or 0)
            if n <= 0:
                continue
            comp[(cip, aw)] += n
            inst[(cip, aw)].add(r["UNITID"])
    degrees = []
    for (cip, aw), n in sorted(comp.items()):
        level, stage = amap[aw]
        d = {
            "id": f"ipeds-{cip}-{aw}",
            "kind": "degree" if aw in {"3", "5", "7", "17", "18", "19"} else "certificate",
            "stage": stage,
            "level": level,
            "award": int(aw),
            "name": f"{names[aw]}, {fields[cip]['title']}",
            "cip": cip,
            "completions": n,
            "institutions": len(inst[(cip, aw)]),
            "jobs": fields[cip]["jobs"],
            "levelProvenance": "editorial",
            "source": IPEDS_URL,
        }
        degrees.append(d)
        fields[cip]["degrees"].append(d["id"])
    for f in fields.values():
        f["levels"] = sorted({jobs[j]["level"] for j in f["jobs"] if jobs[j]["level"]})
    return degrees


def load_cefr_atoms():
    kelly = json.loads((RAW / "kelly.json").read_text())
    idx = {lang: {norm(lang, w): lvl for w, lvl in words.items()} for lang, words in kelly.items()}
    path = CORPUS / "lang-core.json"
    deck = json.loads(path.read_text())
    analysis = defaultdict(dict)
    tagged = Counter()
    for a in deck["atoms"]:
        cefr = {}
        for lang, table in idx.items():
            form = a.get("forms", {}).get(lang, {}).get("word")
            if form and norm(lang, form) in table:
                analysis[a["id"]][lang] = table[norm(lang, form)]
                if lang in SHIPPED_CEFR:
                    cefr[lang] = table[norm(lang, form)]
                    tagged[lang] += 1
        if cefr:
            a["cefr"] = cefr
            a["cefrSource"] = "swedish-kelly"
        else:
            a.pop("cefr", None)
            a.pop("cefrSource", None)
    deck["meta"]["cefrSource"] = {
        "name": "Swedish Kelly list",
        "url": KELLY_SV,
        "license": "CC BY 4.0 per the Sprakbanken download table; the page text also states CC BY-SA 3.0 and LGPL 3.0",
        "match": "exact lemma match of the Swedish word form to a Swedish Kelly entry; an atom with no match carries no level",
        "excluded": "Kelly lists for other languages are CC BY-NC-SA 2.0 and stay out of shipped files",
    }
    deck["meta"]["license"] = deck["meta"]["license"].replace("CC-BY-SA 3.0", "CC-BY-SA 4.0 and GFDL")
    path.write_text(json.dumps(deck, ensure_ascii=False, indent=2))
    (RAW / "cefr-analysis.json").write_text(json.dumps(analysis, ensure_ascii=False))
    atoms = {a["id"]: a.get("cefr", {}) for a in deck["atoms"]}
    return atoms, tagged


def load_esco(jobs):
    rows = list(csv.reader(open(RAW / "esco-onet.csv", encoding="utf-8-sig")))
    head = next(i for i, r in enumerate(rows) if r and r[0] == "O*NET Id")
    by_uri = defaultdict(list)
    for r in rows[head + 1 :]:
        if r and r[0]:
            by_uri[r[3]].append([r[0], r[6]])
    skills = {}
    occs = []
    path = RAW / "esco-occupations.jsonl"
    fetched = {}
    if path.exists():
        for line in path.open():
            rec = json.loads(line)
            fetched[rec["uri"]] = rec
    for uri, matches in sorted(by_uri.items()):
        rec = fetched.get(uri, {})
        title = rec.get("title") or next((r[4] for r in rows[head + 1 :] if r and r[3] == uri), "")
        ess = [s[0].rsplit("/", 1)[1] for s in rec.get("essential", [])]
        opt = [s[0].rsplit("/", 1)[1] for s in rec.get("optional", [])]
        for s in rec.get("essential", []) + rec.get("optional", []):
            skills[s[0].rsplit("/", 1)[1]] = s[1]
        occs.append({"uri": uri, "title": title, "onet": matches, "essential": ess, "optional": opt, "regulated": rec.get("regulated", False), "skillsFetched": uri in fetched})
        for oid, match in matches:
            if oid in jobs:
                jobs[oid]["esco"].append([uri, match])
    missing = sorted({oid for o in occs for oid, _ in o["onet"] if oid not in jobs})
    if missing:
        raise SystemExit(f"build-certgraph: {len(missing)} ESCO crosswalk O*NET codes missing from O*NET 30.2, first {missing[:5]}")
    return occs, skills


def load_licenses(jobs):
    path = RAW / "cos" / "flat.csv"
    if not path.exists():
        return []
    lic = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            occ = r["occcode"].strip()
            oid = f"{occ[:2]}-{occ[2:6]}.{occ[6:8]}" if len(occ) == 8 else None
            key = (r["stfips"].strip(), r["licenseid"].strip())
            row = lic.get(key)
            if row is None:
                url = (r.get("licenseurl") or "").strip() or (r.get("licauthurl") or "").strip()
                if url and not re.match(r"^https?://", url):
                    url = "https://" + url
                row = lic[key] = {
                    "id": f"cos-{key[0]}-{key[1]}",
                    "state": r["areaname"].strip(),
                    "stateFips": key[0],
                    "title": r["lictitle"].strip(),
                    "authority": " / ".join(x for x in (r["department"].strip(), r["division"].strip(), r["board"].strip()) if x),
                    "status": r["licensestatusdesc"].strip(),
                    "updated": r["licenseupdated"].strip(),
                    "url": url or None,
                    "jobs": [],
                    "source": COS_URL,
                }
            if oid and oid in jobs and oid not in row["jobs"]:
                row["jobs"].append(oid)
    out = sorted(lic.values(), key=lambda x: x["id"])
    local_counts = Counter()
    for l in out:
        for oid in l["jobs"]:
            local_counts[oid] += 1
    return out


def main():
    cur = json.loads(CURATED.read_text())
    catalog = json.loads(CATALOG.read_text())
    jobs = load_jobs(cur)
    fields, by_soc, field_job = load_fields(jobs)
    degrees = load_degrees(cur, fields, jobs)
    atom_cefr, cefr_tagged = load_cefr_atoms()

    decks = {}
    index = json.loads((CORPUS / "index.json").read_text())
    for d in index["decks"]:
        p = CORPUS / d["file"].replace("corpus/", "")
        if p.exists():
            decks[d["id"]] = [a["id"] for a in json.loads(p.read_text()).get("atoms", [])]
    tracks = {}
    for t in index.get("tracks", []):
        p = CORPUS / t["file"].replace("corpus/", "")
        if p.exists():
            tracks[t["id"]] = {"id": t["id"], "language": t.get("target"), "level": t.get("level"), "atoms": [ph["id"] for ph in json.loads(p.read_text()).get("phrases", [])], "outcomes": t.get("outcomes", [])}

    packs = {}
    if PACKS.exists():
        for m in sorted(PACKS.glob("*/manifest.json")):
            mj = json.loads(m.read_text())
            packs[mj["language"]] = {"id": mj["id"], "language": mj["language"], "name": mj.get("language_name"), "cards": mj.get("counts", {}).get("cards"), "source": mj.get("source_url", KAIKKI)}

    certs = []
    for c in cur["certs"] + catalog["certs"]:
        c = dict(c)
        c["jobs"] = sorted({j["id"] for s in c.get("socs", []) for j in by_soc.get(s, [])})
        c["missingSocs"] = [s for s in c.get("socs", []) if s not in by_soc]
        if c.get("stage") == "language" and "levelProvenance" not in c:
            c["levelProvenance"] = "sourced" if c.get("levels") else "editorial"
            c["levelSource"] = c["sources"][0] if c.get("levels") else None
        if c.get("stage") == "language" and c.get("levels") and c["level"] not in c["levels"]:
            c["level"] = c["levels"][0]
        c["atomBranches"] = [b for b in c.get("branches", []) if b in decks]
        lang = c.get("language")
        if lang in packs:
            c["pack"] = packs[lang]["id"]
        c["tracks"] = sorted(t["id"] for t in tracks.values() if lang and t["language"] == lang and ("cefr-" + (t["level"] or "").lower()) in (c.get("levels") or []))
        want = {l.split("-")[1].upper() for l in c.get("levels") or []}
        c["cefrAtoms"] = sorted(a for a, m in atom_cefr.items() if lang and m.get(lang) in want)
        c["cefrAtomProvenance"] = "sourced" if c["cefrAtoms"] else None
        for jid in c["jobs"]:
            jobs[jid]["certs"].append(c["id"])
        certs.append(c)

    jobs_with_cert_before = sum(1 for j in jobs.values() if j["certs"])
    fields_with_job_before = sum(1 for f in fields.values() if f["jobs"])
    atoms = links.load_atoms(CORPUS, index)
    links.cert_atom_links(certs, atoms)
    rel = links.related_jobs(ONET, jobs)
    for j in jobs.values():
        j["relatedCerts"] = sorted({c for r in rel.get(j["id"], []) for c in jobs[r]["certs"]} - set(j["certs"]))
    links.fill_fields(fields)
    certificate_fields = {d["cip"] for d in degrees if d["kind"] == "certificate"}
    for j in jobs.values():
        j["certificateFields"] = sorted(f for f in j["fields"] if f in certificate_fields)
    for f in fields.values():
        for jid in f["jobs"]:
            if f["id"] in certificate_fields and len(f["id"]) == 7 and f["id"] not in jobs[jid]["certificateFields"] and f["jobProvenance"] == "sourced":
                jobs[jid]["certificateFields"].append(f["id"])
    outcomes = links.load_outcomes()

    esco_occs, esco_skills = load_esco(jobs)
    licenses = load_licenses(jobs)

    graph = {
        "version": 2,
        "sources": {**SOURCES, "levels": cur["levelSources"]},
        "mappings": {
            "onetEducationToIsced": cur["onetEducationToIsced"],
            "knowledgeToBranch": cur["knowledgeToBranch"],
            "ipedsAwardToIsced": {k: v for k, v in cur["ipedsAwardToIsced"].items() if k != "names"},
            "certLinks": {"provenance": "editorial", "editorialNote": cur["certLinkNote"]},
            "languagesWithoutExam": catalog["languagesWithoutExam"],
            "cefrAtoms": {"provenance": "sourced", "note": "Swedish Kelly list only; other Kelly lists are non-commercial and excluded"},
        },
        "levels": cur["levels"],
        "certs": certs,
        "jobs": sorted(jobs.values(), key=lambda j: j["id"]),
        "fields": sorted(fields.values(), key=lambda f: f["id"]),
        "packs": sorted(packs.values(), key=lambda p: p["language"]),
        "tracks": sorted(tracks.values(), key=lambda t: t["id"]),
        "decks": {k: len(v) for k, v in decks.items()},
        "canon": links.load_canon(),
        "polingual": links.load_polingual(),
    }
    nodes, edges = links.unified(graph, atoms, graph["decks"], rel, certificate_fields, outcomes)
    graph["mappings"]["certAtoms"] = {"provenance": "editorial", "editorialNote": "Syllabus topics in data/certgraph/syllabi.json are transcribed from each cert's public outline; scripts/certgraph-fetch-syllabi.py fetches the page, records date, status and hash, and marks topics found on it. An atom links only when the topic shares two rare title tokens with the atom title, or covers every content token of the title; rare means in at most " + str(links.TITLE_DF_MAX) + " atom titles. Atoms rank by TF-IDF cosine.", "precision": links.load_precision()}
    graph["mappings"]["fieldJobFill"] = {
        "provenance": "editorial",
        "editorialNote": "A 6-digit CIP code with no CIP-SOC crosswalk row, other than Reserved codes, takes the union of jobs of its sourced siblings in the same 4-digit series. A 6-digit Other code (xx.xx99) still empty then takes the jobs of its sourced 2-digit family. Those fields carry jobProvenance editorial. 2 and 4 digit codes roll up the jobs of their 6-digit children and stay sourced.",
        "rules": ["sibling-series", "family-other", "rollup"],
        "fields": sum(1 for f in fields.values() if f["jobProvenance"] == "editorial"),
        "edges": sum(len(f["jobs"]) for f in fields.values() if f["jobProvenance"] == "editorial" and len(f["id"]) == 7),
    }
    graph["mappings"]["relatedCerts"] = {"provenance": "editorial", "editorialNote": "a job reaches the certs of its O*NET Primary-Short related occupations"}
    graph["sources"]["certAtomLinks"] = {"name": "Cert syllabus to Academy atom links", "syllabi": "data/certgraph/syllabi.json", "precision": graph["mappings"]["certAtoms"]["precision"]}
    graph["unified"] = {"nodeTypes": sorted({n["type"] for n in nodes}), "edgeTypes": sorted({e["type"] for e in edges}), "file": "unified.json"}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cov = ROOT / "data" / "certgraph" / "coverage.json"
    if cov.exists():
        import importlib.util
        spec = importlib.util.spec_from_file_location("certgraph_coverage", Path(__file__).resolve().parent / "certgraph-coverage.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.attach(graph, json.loads(cov.read_text()))
    (OUT_DIR / "graph.json").write_text(json.dumps(graph, ensure_ascii=False, separators=(",", ":")))
    (OUT_DIR / "unified.json").write_text(json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False, separators=(",", ":")))
    (OUT_DIR / "degrees-data.json").write_text(json.dumps({"source": SOURCES["ipeds"], "mapping": cur["ipedsAwardToIsced"], "degrees": degrees}, ensure_ascii=False, separators=(",", ":")))
    (RAW / "licenses-local.json").write_text(json.dumps({"licenses": licenses}, ensure_ascii=False, separators=(",", ":")))
    (OUT_DIR / "esco-data.json").write_text(json.dumps({"source": SOURCES["esco"], "skillUriPrefix": "http://data.europa.eu/esco/skill/", "occupations": esco_occs, "skills": esco_skills}, ensure_ascii=False, separators=(",", ":")))

    stats = {
        "certs": len(certs),
        "degreeRows": len(degrees),
        "degreeRowsByStage": Counter(d["stage"] for d in degrees),
        "fields": len(fields),
        "fieldsWithDegrees": sum(1 for f in fields.values() if f["degrees"]),
        "jobs": len(jobs),
        "jobsWithLevel": sum(1 for j in jobs.values() if j["level"]),
        "jobsWithCert": sum(1 for j in jobs.values() if j["certs"]),
        "jobsWithEsco": sum(1 for j in jobs.values() if j["esco"]),
        "fieldJobLinks": field_job,
        "certBranchAtomLinks": sum(graph["decks"][b] for c in certs for b in c["atomBranches"]),
        "cefrTaggedAtoms": sum(1 for m in atom_cefr.values() if m),
        "cefrTagsByLanguage": cefr_tagged,
        "certCefrAtomLinks": sum(len(c["cefrAtoms"]) for c in certs),
        "trackAtomLinks": sum(len(t["atoms"]) for t in tracks.values()),
        "escoOccupations": len(esco_occs),
        "escoWithSkills": sum(1 for o in esco_occs if o["skillsFetched"]),
        "escoSkills": len(esco_skills),
        "stateLicensesLocalOnly": len(licenses),
        "stateLicenseStates": len({l["stateFips"] for l in licenses}),
        "stateLicensesWithJob": sum(1 for l in licenses if l["jobs"]),
        "packs": len(packs),
        "jobsWithCertBefore": jobs_with_cert_before,
        "jobsWithRelatedCert": sum(1 for j in jobs.values() if j["certs"] or j["relatedCerts"]),
        "jobsWithCertificate": sum(1 for j in jobs.values() if j["certificateFields"]),
        "jobsWithAnyCredential": sum(1 for j in jobs.values() if j["certs"] or j["relatedCerts"] or j["certificateFields"]),
        "fieldsWithJobBefore": fields_with_job_before,
        "fieldsWithJob": sum(1 for f in fields.values() if f["jobs"]),
        "fieldsWithJobSourced": sum(1 for f in fields.values() if f["jobs"] and f["jobProvenance"] == "sourced"),
        "certsWithAtoms": sum(1 for c in certs if c["atoms"]),
        "nodes": Counter(n["type"] for n in nodes),
        "edges": Counter(e["type"] for e in edges),
        "missingSocs": [s for c in certs for s in c["missingSocs"]],
    }
    json.dump(stats, sys.stdout, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()

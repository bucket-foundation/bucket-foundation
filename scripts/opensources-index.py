#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "opensources"
RAW = ROOT / "data" / "opensources-raw"
CACHE = RAW / "cache"
PARTS = RAW / "families"
UA = "Mozilla/5.0 (X11; Linux x86_64) bucket-opensources-index/0.1"
WIKI_UA = "BucketOpenSourcesIndex/0.1 (open textbook section index; Python urllib; one request every 3 seconds)"
DEADLINE = [float("inf")]
COUNT = [0]


class Deadline(Exception):
    pass
LAST = {}

PD_URL = "https://www.copyright.gov/title17/92chap1.html#105"
LICENCES = {
    "CC-BY": "https://creativecommons.org/licenses/by/4.0/",
    "CC-BY-SA": "https://creativecommons.org/licenses/by-sa/4.0/",
    "CC0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "PD-USGov": PD_URL,
    "PD": "https://creativecommons.org/publicdomain/mark/1.0/",
    "CC-BY-NC": "https://creativecommons.org/licenses/by-nc/4.0/",
    "CC-BY-NC-SA": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
    "CC-BY-ND": "https://creativecommons.org/licenses/by-nd/4.0/",
    "CC-BY-NC-ND": "https://creativecommons.org/licenses/by-nc-nd/4.0/",
    "GFDL": "https://www.gnu.org/licenses/fdl-1.3.html",
    "GPL": "https://www.gnu.org/licenses/gpl-3.0.html",
    "unclear": "",
}
USABLE = {"CC-BY", "CC-BY-SA", "CC0", "PD-USGov", "PD"}


def licence_of(url, name):
    m = re.search(r"/licenses/([a-z-]+)/", url or "")
    return ("CC-" + m.group(1).upper()) if m else norm_licence(name)


def restriction(lic):
    if lic not in LICENCES or lic == "unclear":
        return 100
    return (0 if lic in USABLE else 10) + sum(part in lic.split("-") for part in ("NC", "ND", "SA"))


def stricter(a, b):
    return a if restriction(a) >= restriction(b) else b


def usable(lic):
    return lic in USABLE


def norm_licence(text):
    t = re.sub(r"[^a-z0-9]", "", (text or "").lower())
    t = t.replace("creativecommons", "cc").replace("attribution", "by").replace("noncommercial", "nc").replace("sharealike", "sa").replace("noderivatives", "nd").replace("noderivs", "nd").replace("international", "").replace("license", "").replace("licence", "")
    t = re.sub(r"\d+$", "", re.sub(r"\d+0$", "", t))
    if not t:
        return "unclear"
    if "publicdomain" in t or t in ("pd", "cc0", "cczero") or "zero" in t:
        return "CC0" if ("cc0" in t or "zero" in t) else "PD"
    if t.startswith("gnufdl") or "fdl" in t:
        return "GFDL"
    if t.startswith("gnu") or "gpl" in t:
        return "GPL"
    if "by" in t and (t.startswith("cc") or t.startswith("by")):
        nc, nd, sa = "nc" in t.split("by", 1)[1], "nd" in t.split("by", 1)[1], "sa" in t.split("by", 1)[1]
        return "CC-BY" + ("-NC" if nc else "") + ("-ND" if nd else "") + ("-SA" if sa else "")
    return "unclear"


def fetch(url, binary=False, retries=3):
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    host = urllib.parse.urlparse(url).netloc
    path = CACHE / host / key
    if path.exists():
        data = path.read_bytes()
        return data if binary else data.decode("utf-8", "replace")
    if time.time() > DEADLINE[0]:
        raise Deadline()
    COUNT[0] += 1
    if COUNT[0] % 50 == 0:
        print(f"  {COUNT[0]} requests, at {url[:100]}", flush=True)
    for attempt in range(retries):
        gap = 3.0 if ("wiki" in host) else 1.05
        wait = LAST.get(host, 0) + gap - time.time()
        if wait > 0:
            time.sleep(wait)
        LAST[host] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": WIKI_UA if "wiki" in host else UA, "Accept-Language": "en"})
            with urllib.request.urlopen(req, timeout=20) as r:
                data = r.read()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                ra = e.headers.get("Retry-After", "") if e.headers else ""
                time.sleep(min(int(ra), 60) if ra.isdigit() else 10 * (attempt + 1))
                continue
            print(f"  fetch {e.code} {url}", file=sys.stderr)
            return None
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(5 * (attempt + 1))
                continue
            print(f"  fetch error {e} {url}", file=sys.stderr)
            return None


def fetch_json(url):
    t = fetch(url)
    if t is None:
        return None
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        return None


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def links(page, base):
    out = []
    for m in re.finditer(r"<a\s([^>]*?)href\s*=\s*['\"]([^'\"]+)['\"]([^>]*)>(.*?)</a>", page or "", re.S | re.I):
        attrs = m.group(1) + m.group(3)
        text = clean(m.group(4))
        tm = re.search(r"title=['\"]([^'\"]+)['\"]", attrs)
        out.append((urllib.parse.urljoin(base, html.unescape(m.group(2))), text, clean(tm.group(1)) if tm else ""))
    return out


def work(source_id, family, title, publisher, lic, evidence, url, language, subjects=None, level=None, licence_url=None, note=None):
    w = {
        "sourceId": source_id,
        "family": family,
        "work": title,
        "publisher": publisher,
        "licence": lic,
        "licenceUrl": licence_url or LICENCES.get(lic, ""),
        "licenceEvidenceUrl": evidence,
        "url": url,
        "language": language,
        "subjects": subjects or [],
        "usable": usable(lic),
    }
    if level:
        w["level"] = level
    if not w["usable"]:
        w["excludedReason"] = note or ("licence " + lic + " is outside CC BY, CC BY-SA, CC0 and public domain")
    return w


def row(w, title, path, url):
    r = {k: w[k] for k in ("sourceId", "work", "publisher", "licence", "licenceUrl")}
    r.update({"sectionTitle": title, "sectionPath": path, "url": url, "language": w["language"], "subjects": w["subjects"], "usable": w["usable"]})
    if w.get("level"):
        r["level"] = w["level"]
    return r


def openstax():
    rel = fetch_json("https://openstax.org/rex/release.json")
    archive = "https://openstax.org" + rel["archiveUrl"]
    cms = {}
    nxt = "https://openstax.org/apps/cms/api/v2/pages/?type=books.Book&fields=title,cnx_id,book_state,book_subjects,slug,license_name,license_url,webview_rex_link&limit=200"
    data = fetch_json(nxt)
    for it in data["items"]:
        cms[it.get("cnx_id")] = it
    works, rows = PARTIAL["works"], PARTIAL["rows"]
    for uuid, info in rel["books"].items():
        if info.get("retired"):
            continue
        book = fetch_json(f"{archive}/contents/{uuid}@{info['defaultVersion']}.json")
        if not book:
            continue
        lic_name = (book.get("license") or {}).get("name", "")
        lic_url = (book.get("license") or {}).get("url", "")
        meta = cms.get(uuid, {})
        archive_lic = licence_of(lic_url, lic_name)
        cms_lic = licence_of(meta.get("license_url", ""), meta.get("license_name", "")) if (meta.get("license_url") or meta.get("license_name")) else archive_lic
        lic = stricter(archive_lic, cms_lic)
        if lic == cms_lic and meta.get("license_url"):
            lic_url = meta["license_url"]
        subjects = [s.get("subject_name") for s in meta.get("book_subjects", []) if s.get("subject_name")]
        level = "high-school" if "High School" in subjects else "college"
        rex = re.search(r"/books/([^/]+)", meta.get("webview_rex_link") or "")
        slug = urllib.parse.quote(urllib.parse.unquote(rex.group(1) if rex else book["slug"]))
        details = meta.get("meta", {}).get("html_url") or f"https://openstax.org/books/{slug}/pages/1-introduction"
        w = work(f"openstax:{urllib.parse.unquote(slug)}", "openstax", book["title"], "OpenStax, Rice University", lic, details, f"https://openstax.org/books/{slug}", book.get("language", "en"), subjects, level, lic_url or None)
        w["archiveLicence"], w["cmsLicence"] = archive_lic, cms_lic
        start = len(rows)

        def walk(nodes, trail):
            for n in nodes:
                title = clean(n.get("title"))
                if n.get("contents"):
                    walk(n["contents"], trail + [title])
                elif n.get("slug"):
                    rows.append(row(w, title, " > ".join(trail + [title]), f"https://openstax.org/books/{slug}/pages/{urllib.parse.quote(n['slug'])}"))

        walk(book["tree"].get("contents", []), [])
        if len(rows) == start or fetch(rows[start]["url"]) is None:
            del rows[start:]
            print(f"  dropped openstax:{slug}, first page unreachable", flush=True)
            continue
        works.append(w)
    return works, rows


FAA_INDEX = "https://www.faa.gov/regulations_policies/handbooks_manuals/aviation"
FED_PD_NOTE = "US federal government work, public domain under 17 U.S.C. 105"


def fed_faa():
    works, rows = [], []
    idx = fetch(FAA_INDEX)
    seen = set()
    pages = []
    for href, text, title in links(idx, FAA_INDEX):
        p = urllib.parse.urlparse(href)
        if p.netloc.endswith("faa.gov") and re.match(r"^/regulations_?policies/handbooks_?manuals/(aviation/)?[A-Za-z0-9_-]+/?$", p.path) and p.path.rstrip("/").rsplit("/", 1)[-1] not in ("aviation", "aircraft", "examiners_inspectors", "handbooks_manuals") and text and p.path not in seen:
            seen.add(p.path)
            pages.append((href, text))
    for href, text in pages:
        page = fetch(href)
        if not page:
            continue
        base = urllib.parse.urlparse(href).path.rstrip("/")
        alt = base.replace("regulations_policies", "regulationspolicies").replace("handbooks_manuals", "handbooksmanuals")
        chapters = []
        for h, t, ti in links(page, href):
            hp = urllib.parse.urlparse(h).path
            if (hp.startswith(alt + "/") or hp.startswith(base + "/")) and t and (h, t) not in chapters:
                chapters.append((h, t))
        if not chapters:
            for h, t, ti in links(page, href):
                if h.lower().endswith(".pdf") and "faa.gov" in h and (t or ti):
                    chapters.append((h, t or ti))
        if not chapters:
            continue
        w = work("faa:" + base.rsplit("/", 1)[-1], "federal", text, "Federal Aviation Administration", "PD-USGov", href, href, "en", ["Aviation"], note=FED_PD_NOTE)
        works.append(w)
        for i, (h, t) in enumerate(dict.fromkeys(chapters)):
            rows.append(row(w, t, f"{text} > {t}", h))
    pdfs = [(h, t or ti) for h, t, ti in links(idx, FAA_INDEX) if h.lower().endswith(".pdf") and "faa.gov" in h and (t or ti)]
    if pdfs:
        w = work("faa:handbook-pdfs", "federal", "FAA Aviation Handbooks", "Federal Aviation Administration", "PD-USGov", FAA_INDEX, FAA_INDEX, "en", ["Aviation"])
        works.append(w)
        for h, t in dict(pdfs).items():
            rows.append(row(w, t, f"FAA Aviation Handbooks > {t}", h))
    acs = "https://www.faa.gov/training_testing/testing/acs"
    page = fetch(acs)
    if page:
        w = work("faa:acs", "federal", "Airman Certification Standards", "Federal Aviation Administration", "PD-USGov", acs, acs, "en", ["Aviation", "Certification"])
        items = [(h, t or ti) for h, t, ti in links(page, acs) if h.lower().endswith(".pdf") and (t or ti)]
        if items:
            works.append(w)
            for h, t in dict.fromkeys(items):
                rows.append(row(w, t, f"ACS > {t}", h))
    return works, rows


def fed_osha():
    base = "https://www.osha.gov/publications/all"
    w = work("osha:publications", "federal", "OSHA Publications", "Occupational Safety and Health Administration", "PD-USGov", base, base, "en", ["Occupational safety"])
    rows, seen = [], set()
    for letter in [""] + [f"?pub_first_letter_filter={c}" for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]:
        page = fetch(base + letter)
        for h, t, ti in links(page, base):
            if "/publications/" in h and h.lower().endswith(".pdf") and ti and h not in seen:
                m = re.match(r"^(.*?) - (English|Spanish|Español|Chinese|Korean|Vietnamese|Polish|Portuguese|Russian|Haitian Creole|Arabic|Nepali|Tagalog|French)[^-]*- ", ti + " ")
                if not m:
                    continue
                lang = {"English": "en", "Spanish": "es", "Español": "es", "Polish": "pl"}.get(m.group(2))
                if not lang:
                    continue
                seen.add(h)
                r = row(w, m.group(1).strip(), f"OSHA Publications > {m.group(1).strip()}", h)
                r["language"] = lang
                rows.append(r)
    return [w], rows


def fed_fema():
    base = "https://training.fema.gov/is/crslist.aspx"
    page = fetch(base)
    w = work("fema:emi-is", "federal", "FEMA Emergency Management Institute Independent Study Courses", "Federal Emergency Management Agency", "PD-USGov", base, base, "en", ["Emergency management"])
    rows = []
    for m in re.finditer(r"data-code='([^']+)' data-title='([^']+)'", page or ""):
        code, title = html.unescape(m.group(1)), html.unescape(m.group(2))
        rows.append(row(w, f"{code} {title}", f"Independent Study > {code}", f"https://training.fema.gov/is/courseoverview.aspx?code={urllib.parse.quote(code)}"))
    rows = list({r["url"]: r for r in rows}.values())
    return [w], rows


SIMPLE_FED = [
    ("epa:section608", "EPA Section 608 Technician Certification", "US Environmental Protection Agency", "https://www.epa.gov/section608", r"^https://www\.epa\.gov/section608/", ["HVAC", "Refrigerants"]),
    ("nist:handbook-44", "NIST Handbook 44: Specifications, Tolerances, and Other Technical Requirements for Weighing and Measuring Devices", "National Institute of Standards and Technology", "https://www.nist.gov/pml/owm/publications/nist-handbooks/handbook-44", r"\.pdf$", ["Weights and measures"]),
    ("niosh:npg", "NIOSH Pocket Guide to Chemical Hazards", "National Institute for Occupational Safety and Health", "https://www.cdc.gov/niosh/npg/npgsyn-a.html", r"/niosh/npg/npgd\d+\.html$", ["Occupational safety", "Chemistry"]),
    ("cdc:ss1978", "Principles of Epidemiology in Public Health Practice", "Centers for Disease Control and Prevention", "https://archive.cdc.gov/www_cdc_gov/csels/dsepd/ss1978/index.html", r"/ss1978/lesson\d", ["Epidemiology", "Public health"]),
    ("usda:nrcs-handbooks", "USDA NRCS National Engineering Handbook", "USDA Natural Resources Conservation Service", "https://www.nrcs.usda.gov/resources/guides-and-instructions/national-engineering-handbook", r"/resources/guides-and-instructions/[a-z0-9-]+", ["Agriculture", "Engineering"]),
    ("dol:apprenticeship", "DOL Apprenticeship Occupations and Standards", "US Department of Labor", "https://www.apprenticeship.gov/apprenticeship-occupations", r"/apprenticeship-occupations/[a-z0-9-]+", ["Trades", "Apprenticeship"]),
]


def fed_simple():
    works, rows = [], []
    for sid, title, pub, url, pat, subj in SIMPLE_FED:
        page = fetch(url)
        if not page:
            continue
        w = work(sid, "federal", title, pub, "PD-USGov", url, url, "en", subj)
        items = []
        for h, t, ti in links(page, url):
            h = h.split("#")[0]
            if re.search(pat, h) and (t or ti) and h.rstrip("/") != url.rstrip("/"):
                items.append((h, t or ti))
        items = list(dict(items[::-1]).items())[::-1]
        if not items:
            continue
        works.append(w)
        for h, t in items:
            rows.append(row(w, t, f"{title} > {t}", h))
    sp = "https://www.ncbi.nlm.nih.gov/books/NBK430685/"
    w = work("nlm:statpearls", "federal", "StatPearls", "StatPearls Publishing via NCBI Bookshelf", "CC-BY-NC-ND", sp, sp, "en", ["Medicine", "Nursing"], note="StatPearls is a commercial publisher's work under CC BY-NC-ND 4.0, hosted by NLM; not a federal work")
    works.append(w)
    rows.append(row(w, "StatPearls", "StatPearls", sp))
    return works, rows


def federal():
    works, rows = PARTIAL["works"], PARTIAL["rows"]
    for fn in (fed_faa, fed_osha, fed_fema, fed_simple):
        w, r = fn()
        works += w
        rows += r
    return works, rows


LT_LANG = {"espanol": "es"}


def libretexts():
    works, rows = PARTIAL["works"], PARTIAL["rows"]
    books, offset = [], 0
    while True:
        d = fetch_json(f"https://commons.libretexts.org/api/v1/commons/catalog?limit=1000&offset={offset}")
        if not d or not d.get("books"):
            break
        books += d["books"]
        offset += len(d["books"])
        if offset >= d.get("numTotal", 0):
            break
    seen = set()
    for b in books:
        if b["bookID"] in seen:
            continue
        seen.add(b["bookID"])
        lic = norm_licence(b.get("license"))
        if b.get("license") in ("ccby",):
            lic = "CC-BY"
        tags = [t.split(":", 1)[1] for t in b.get("libraryTags", []) if t.startswith("subject:")]
        online = b["links"]["online"]
        w = work(f"libretexts:{b['bookID']}", "libretexts", b["title"], "LibreTexts" + (f", {b['author']}" if b.get("author") else ""), lic, online, online, LT_LANG.get(b.get("library"), "en"), [b.get("library", "")] + tags, "college")
        works.append(w)
        if not w["usable"]:
            rows.append(row(w, b["title"], b["title"], online))
            continue
        toc = fetch_json(f"https://commons.libretexts.org/api/v1/commons/book/{b['bookID']}/toc")
        if not toc or not toc.get("toc"):
            rows.append(row(w, b["title"], b["title"], online))
            continue

        def walk(nodes, trail, depth):
            for n in nodes:
                t = clean(n.get("title"))
                if t in ("Front Matter", "Back Matter"):
                    continue
                if n.get("children") and depth < 2:
                    walk(n["children"], trail + [t], depth + 1)
                else:
                    rows.append(row(w, t, " > ".join(trail + [t]), n.get("url") or online))

        walk(toc["toc"].get("children", []), [], 0)
    return works, rows


def mw_api(host, params):
    q = dict(params, format="json", formatversion="2")
    return fetch_json(f"https://{host}/w/api.php?" + urllib.parse.urlencode(q))


def mw_category(host, cat):
    out, cont = [], {}
    while True:
        d = mw_api(host, {"action": "query", "list": "categorymembers", "cmtitle": cat, "cmlimit": "500", "cmnamespace": "0", **cont})
        if not d:
            break
        out += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" not in d:
            break
        cont = {"cmcontinue": d["continue"]["cmcontinue"]}
    return out


def mw_prefix(host, prefix, ns="0"):
    out, cont = [], {}
    while True:
        d = mw_api(host, {"action": "query", "list": "allpages", "apprefix": prefix, "apnamespace": ns, "aplimit": "500", "apfilterredir": "nonredirects", **cont})
        if not d:
            break
        out += [m["title"] for m in d["query"]["allpages"]]
        if "continue" not in d:
            break
        cont = {"apcontinue": d["continue"]["apcontinue"]}
    return out


def mw_categories(host, titles):
    out = {}
    for i in range(0, len(titles), 50):
        d = mw_api(host, {"action": "query", "prop": "categories", "titles": "|".join(titles[i:i + 50]), "cllimit": "max", "clshow": "!hidden"})
        for p in (d or {}).get("query", {}).get("pages", []):
            out[p["title"]] = [c["title"].split(":", 1)[1] for c in p.get("categories", [])]
    return out


SKIP_CATS = re.compile(r"(book|libro|completed|status|stub|page|index|pdf|print|alphabetical|subject|wikiversity|resource|terminad|completo|organizad|categoriz)", re.I)


def wiki_family(host, publisher, lang, cats, family):
    titles = []
    for c in cats:
        titles += mw_category(host, c)
    titles = list(dict.fromkeys(titles))
    catmap = mw_categories(host, titles)
    evidence = f"https://{host}/wiki/Special:Version"
    lic_ev = "https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use"
    works, rows = [], []
    for t in titles:
        subj = [c for c in catmap.get(t, []) if not SKIP_CATS.search(c)][:6]
        url = f"https://{host}/wiki/" + urllib.parse.quote(t.replace(" ", "_"))
        w = work(f"{family}:{lang}:{t}", "wikimedia", t, publisher, "CC-BY-SA", lic_ev, url, lang, subj)
        works.append(w)
        pages = mw_prefix(host, t + "/")
        if not pages:
            rows.append(row(w, t, t, url))
        for p in pages:
            sub = p[len(t) + 1:]
            rows.append(row(w, sub.split("/")[-1], t + " > " + sub.replace("/", " > "), f"https://{host}/wiki/" + urllib.parse.quote(p.replace(" ", "_"))))
    return works, rows


def wikimedia():
    works, rows = PARTIAL["works"], PARTIAL["rows"]
    for args in (
        ("en.wikibooks.org", "Wikibooks", "en", ["Category:Completed books", "Category:Featured books"], "wikibooks"),
        ("es.wikibooks.org", "Wikilibros", "es", ["Categoría:Libros con versión para imprimir"], "wikibooks"),
        ("pl.wikibooks.org", "Wikibooks", "pl", ["Kategoria:Książki ukończone"], "wikibooks"),
        ("en.wikiversity.org", "Wikiversity", "en", ["Category:Courses", "Category:Completed resources"], "wikiversity"),
    ):
        w, r = wiki_family(*args)
        works += w
        rows += r
    return works, rows


def ocw():
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    idx = fetch("https://ocw.mit.edu/sitemap.xml")
    course_maps = [e.text for e in ET.fromstring(idx).findall("s:sitemap/s:loc", ns) if "/courses/" in e.text]
    works, rows = PARTIAL["works"], PARTIAL["rows"]
    for sm in course_maps:
        slug = sm.split("/courses/")[1].split("/")[0]
        url = f"https://ocw.mit.edu/courses/{slug}/"
        title = slug.replace("-", " ")
        w = work(f"mit-ocw:{slug}", "mit-ocw", title, "MIT OpenCourseWare", "CC-BY-NC-SA", "https://ocw.mit.edu/pages/privacy-and-terms-of-use/", url, "en", [], "college", note="CC BY-NC-SA 4.0: non-commercial, excluded by default")
        works.append(w)
        body = fetch(sm)
        try:
            locs = [e.text for e in ET.fromstring(body).findall("s:url/s:loc", ns)] if body else []
        except ET.ParseError:
            locs = []
        locs = [l for l in locs if "/pages/" in l and "/resources/" not in l]
        if not locs:
            rows.append(row(w, title, title, url))
        for l in locs:
            tail = l.split("/pages/", 1)[1].strip("/")
            rows.append(row(w, tail.split("/")[-1].replace("-", " "), title + " > " + tail.replace("/", " > ").replace("-", " "), l))
    return works, rows


OTL_SUBJECTS = re.compile(r"(nurs|health|medic|trade|vocational|technical|career|construct|electric|weld|automotive|hvac|manufactur|agricult|culinary|hospitality|criminal|law enforcement|emergency|safety|engineering|computer|information tech|business|accounting|early childhood|education)", re.I)


def otl():
    works, rows = PARTIAL["works"], PARTIAL["rows"]
    page = 1
    books = []
    while True:
        d = fetch_json(f"https://open.umn.edu/opentextbooks/textbooks.json?page={page}")
        if not d or not d.get("data"):
            break
        books += d["data"]
        if page >= d["links"].get("total_pages", page):
            break
        page += 1
    for b in books:
        subjects = [s["name"] for s in b.get("subjects", [])]
        if not any(OTL_SUBJECTS.search(s) for s in subjects):
            continue
        lic = norm_licence(b.get("license"))
        detail = f"https://open.umn.edu/opentextbooks/textbooks/{b['id']}"
        lang = {"eng": "en", "spa": "es", "pol": "pl", "fra": "fr"}.get(b.get("language"), b.get("language") or "en")
        pubs = ", ".join(p.get("name", "") for p in b.get("publishers", [])) or "Open Textbook Library"
        w = work(f"otl:{b['id']}", "open-textbook-library", b["title"], pubs, lic, detail, b.get("url") or detail, lang, subjects, "college")
        works.append(w)
        if not w["usable"]:
            rows.append(row(w, b["title"], b["title"], detail))
            continue
        html_page = fetch(detail)
        toc = []
        m = re.search(r"Table of Contents</h2>(.*?)</section>", html_page or "", re.S | re.I) or re.search(r"id=['\"]TableOfContents['\"][^>]*>(.*?)</(?:section|div)>\s*</div>", html_page or "", re.S | re.I)
        if m:
            toc = [clean(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", m.group(1), re.S)] or [clean(x) for x in re.split(r"<br\s*/?>|</p>", m.group(1))]
            toc = [t for t in toc if 2 < len(t) < 200]
        if not toc:
            rows.append(row(w, b["title"], b["title"], detail))
        for t in toc:
            rows.append(row(w, t, f"{b['title']} > {t}", detail))
    return works, rows


FAMILIES = {"openstax": openstax, "federal": federal, "libretexts": libretexts, "wikimedia": wikimedia, "mit-ocw": ocw, "open-textbook-library": otl}


PARTIAL = {"works": [], "rows": []}


def run_bounded(fn):
    PARTIAL["works"], PARTIAL["rows"] = [], []
    try:
        return fn()
    except Deadline:
        print("  deadline reached, keeping partial results", flush=True)
        return PARTIAL["works"], PARTIAL["rows"]


def assemble():
    works, rows = [], []
    for fam in FAMILIES:
        p = PARTS / f"{fam}.json"
        if p.exists():
            d = json.loads(p.read_text())
            works += d["works"]
            rows += d["rows"]
    OUT.mkdir(parents=True, exist_ok=True)
    works.sort(key=lambda w: w["sourceId"])
    (OUT / "sources.json").write_text(json.dumps(works, ensure_ascii=False, indent=1) + "\n")
    fam = {w["sourceId"]: w["family"] for w in works}
    (OUT / "index.jsonl").unlink(missing_ok=True)
    (OUT / "index").mkdir(exist_ok=True)
    groups = {}
    for r in rows:
        groups.setdefault(fam[r["sourceId"]], []).append(json.dumps(r, ensure_ascii=False) + "\n")
    for name, lines in groups.items():
        with open(OUT / "index" / f"{name}.jsonl.gz", "wb") as f:
            with gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
                g.write("".join(lines).encode())
    print(f"assembled {len(works)} works, {len(rows)} sections")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("families", nargs="*", default=list(FAMILIES))
    ap.add_argument("--assemble-only", action="store_true")
    ap.add_argument("--minutes", type=float, default=20)
    a = ap.parse_args()
    if not a.assemble_only:
        for fam in a.families:
            print(f"family {fam}", flush=True)
            DEADLINE[0] = time.time() + a.minutes * 60
            works, rows = run_bounded(FAMILIES[fam])
            PARTS.mkdir(parents=True, exist_ok=True)
            (PARTS / f"{fam}.json").write_text(json.dumps({"works": works, "rows": rows}, ensure_ascii=False))
            print(f"  {len(works)} works, {len(rows)} sections", flush=True)
    assemble()


if __name__ == "__main__":
    main()

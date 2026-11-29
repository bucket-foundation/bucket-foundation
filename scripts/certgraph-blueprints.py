#!/usr/bin/env python3
import datetime
import hashlib
import html
import json
import re
import subprocess
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

ROOT = Path(__file__).resolve().parent.parent
GRAPH = ROOT / "src" / "lib" / "academy" / "certgraph" / "graph.json"
SOURCES = ROOT / "data" / "certgraph" / "blueprint-sources.json"
OUT = ROOT / "data" / "certgraph" / "blueprints"
RAW = ROOT / "data" / "certgraph-raw" / "blueprints"
UA = "Mozilla/5.0 (X11; Linux x86_64)"
LOCK = str(Path(__file__).resolve().parent.parent / ".heavy.lock")
OUTLINE_WORDS = re.compile(r"blueprint|content outline|exam outline|test outline|syllabus|exam objectives|test specification|test plan|course description|airman certification standards|exam content|exam guide|study guide|course framework|content specification", re.I)
JUNK = re.compile(r"executive summary|^procedures$|results$|methodology|scoring|administration|base time|testing options|^(knowledge|skills?|knowledge of|skills in|abilities|guidelines|course content|skills you.ll learn|concept explanation|argumentation|desktop experiment tasks|visual representations|purpose of this document|audience|introduction|overview|about .*)$|graphic organizer|close reading|questioning|think.pair|jigsaw|socratic|look for a pattern|^note$|useful links|^description$|updates to the exam|audience profile|skills at a glance|study resources|change log|skills measured|^total$|content area$|supporting tasks|^contents$|translations? of|^languages$|^exams$|version information|^share$|consent|\b(?:cookies?|privacy|login|log in|sign in|sign up|menu|newsletter|contact us|footer|subscribe|follow us|copyright|terms of use|skip to|navigation|faqs?|news|careers|about us|donate|shop|cart|home|learn more|read more|register|pricing|fees|testimonials?|webinars?|blog|press release|sitemap)\b|^more\b|^search$|^resources$|^related", re.I)
LINK_WORDS = re.compile(r"exam description|outline|blueprint|syllabus|objectives|specification|specs|test plan|handbook|candidate guide|exam guide|study guide|content|task list|competenc|course description|framework|curriculum|exam details|exam info|what.s on the|topics", re.I)
PCT = re.compile(r"(\d{1,2}(?:\.\d)?)\s*(?:[-–]\s*\d{1,2}\s*)?%")
LAST = {}


def throttle(url):
    host = urlparse(url).netloc
    wait = LAST.get(host, 0) + 1.05 - time.time()
    if wait > 0:
        time.sleep(wait)
    LAST[host] = time.time()


def fetch(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        return 200, dest.read_bytes()
    code = 0
    for _ in range(3):
        throttle(url)
        r = subprocess.run(["curl", "-sL", "--connect-timeout", "20", "--speed-time", "20", "--speed-limit", "2000", "--max-time", "180", "--max-filesize", "30000000", "-A", UA, "-o", str(dest), "-w", "%{http_code}", url], capture_output=True, text=True)
        code = int((r.stdout.strip() or "0")[:3] or 0)
        if code == 200 and dest.exists():
            return code, dest.read_bytes()
        dest.unlink(missing_ok=True)
        if code in (403, 404, 410):
            break
    return code, b""


class Outline(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items, self.links, self.cur, self.href, self.skip = [], [], None, None, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "nav", "footer", "header", "noscript"):
            self.skip += 1
        if tag in ("h2", "h3", "h4", "li", "dt", "th", "strong") and not self.skip:
            self.cur = [tag, ""]
        if tag == "a":
            self.href = [a.get("href") or "", ""]

    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "footer", "header", "noscript"):
            self.skip = max(0, self.skip - 1)
        if self.cur and tag == self.cur[0]:
            self.items.append((self.cur[0], clean(self.cur[1])))
            self.cur = None
        if tag == "a" and self.href:
            self.links.append((self.href[0], clean(self.href[1])))
            self.href = None

    def handle_data(self, d):
        if self.cur:
            self.cur[1] += d
        if self.href:
            self.href[1] += d


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(s)).strip(" :•-–\t")


def ok_name(s):
    return 3 <= len(s) <= 90 and not JUNK.search(s) and re.search(r"[A-Za-z]{3}", s) and len(s.split()) <= 14


WEIGHT = re.compile(r"~?\s*(\d{1,2}(?:\.\d)?)\s*(?:%\s*)?(?:[-\u2013]|to)\s*(\d{1,2}(?:\.\d)?)\s*%|~?\s*(\d{1,2}(?:\.\d)?)\s*%")


def weight(s):
    m = WEIGHT.search(s)
    if not m:
        return None
    if m.group(1):
        return (float(m.group(1)), float(m.group(2)))
    return float(m.group(3))


def strip_w(s):
    s = re.sub(r"\(\s*~?[^()]*?\d{1,2}(?:\.\d)?\s*%[^()]*\)", "", s)
    s = re.sub(r"\(\s*~?\s*(?:of the exam)?\s*\)", "", s)
    return clean(re.sub(r"~?\s*\d{1,2}(?:\.\d)?\s*%?\s*(?:[-\u2013]|to)?\s*(?:\d{1,2}(?:\.\d)?\s*)?%", "", s))


def from_html(items):
    domains, cur = [], None
    for tag, text in items:
        if not ok_name(strip_w(text)) and not (tag in ("h2", "h3") and weight(text)):
            continue
        if tag in ("h2", "h3", "h4", "dt", "th") or (tag == "strong" and weight(text)):
            cur = {"name": strip_w(text), "weightPct": weight(text), "topics": []}
            domains.append(cur)
        elif tag == "li" and cur is not None and len(cur["topics"]) < 40:
            cur["topics"].append({"name": strip_w(text)})
    return [d for d in domains if d["topics"] and d["name"]]


SCHEMES = [
    (re.compile(r"^(?:(?:Area of Operation|Function|Domain|Section|Content Area|Area|Unit|Part|Module|Topic)\s+[0-9IVX]+[.:)]?|[IVX]{1,4}\.|[0-9]{1,2}\.0)\s+(.{3,200})$"), re.compile(r"^(?:[0-9]{1,2}\.[0-9]{1,2}(?:\.[0-9]{1,2})?|[A-H]\.|Task [A-Z]\.?)\s+(.{3,200})$")),
    (re.compile(r"^[A-Z]\.\s+(.{3,90}?)(?:\s+\d+\s+\d+%|\s*\(\d+ questions?\)|\s+\d{1,2}(?:\.\d)?\s*%)$"), re.compile(r"^\d{1,2}\.\s*(.{3,200})$")),
    (re.compile(r"^\d{1,2}\.\s+(.{3,90}?)\s+\d{1,3}\s*[-–]\s*\d{1,3}$"), re.compile(r"^[A-Z]\.\s+(.{3,200})$")),
    (re.compile(r"^(?:Domain|Section|Content Area)\s*[0-9IVX]*[.:)]?\s+(.{3,90})$"), re.compile(r"^(?:Task|Objective)?\s*[0-9]{1,2}(?:\.[0-9]{1,2}){1,2}\s+(.{3,200})$")),
]


def strip_range(name):
    return re.sub(r"\s+\d{1,3}(?:\s*[-\u2013]\s*\d{1,3})?\s*$", "", name).strip()


def short(name):
    name = strip_range(strip_w(re.split(r";|:\s", name)[0]))
    if len(name) > 90:
        name = name[:90].rsplit(" ", 1)[0]
    return name


def scheme(text, dom_re, sub_re):
    domains, cur, kind = [], None, None
    lines = text.splitlines()
    for k, line in enumerate(lines):
        line = re.sub(r"\s*(?:\.\s*){3,}\s*\d*\s*$", "", line).strip()
        line = re.sub(r"\s{3,}[A-Z]\d{1,2}$", "", line).rstrip(".")
        m = dom_re.match(line) or dom_re.match(re.sub(r"\s{2,}\d{1,3}$", "", line))
        lead = m and re.match(r"[A-Za-z ]+", line)
        lead = lead.group(0).strip().lower() if lead else ""
        if m and kind is not None and lead in ("function", "domain", "section", "area of operation", "content area", "area", "unit", "part", "module", "topic") and lead != kind:
            m = None
        if m:
            full = line
            for nxt in lines[k + 1:k + 3]:
                nxt = nxt.strip()
                if nxt and (nxt[:1].islower() or nxt[:1] == "(" or ("(" in full and ")" not in full)):
                    full += " " + nxt
                else:
                    break
            m2 = dom_re.match(full)
            name = short(m2.group(1)) if m2 else short(m.group(1))
            if not ok_name(name):
                name = short(m.group(1))
        if m and ok_name(name):
            if kind is None and lead in ("function", "domain", "section", "area of operation", "content area", "area", "unit", "part", "module", "topic"):
                kind = lead
            cur = {"name": name, "weightPct": weight(full), "topics": []}
            domains.append(cur)
            continue
        m = sub_re.match(line)
        if m and cur is not None and len(cur["topics"]) < 60:
            name = short(m.group(1))
            if ok_name(name) and name not in [t["name"] for t in cur["topics"]]:
                cur["topics"].append({"name": name})
    merged = {}
    for d in domains:
        if d["name"] in merged:
            m = merged[d["name"]]
            m["weightPct"] = m["weightPct"] if m["weightPct"] is not None else d["weightPct"]
            m["topics"] += [t for t in d["topics"] if t not in m["topics"]]
        else:
            merged[d["name"]] = d
    return [d for d in merged.values() if d["topics"]]


def toc(text):
    rows = []
    for line in text.splitlines():
        m = re.match(r"^(\s*)([A-Z][A-Za-z ,&'/()-]{2,80}?)\s*(?:\.\s*)*\s+\d{1,3}$", line)
        if m and ok_name(m.group(2).strip()) and not re.search(r"appendix|reference|introduction|background|contents|tips|index|glossary|overview", m.group(2), re.I):
            rows.append((len(m.group(1).expandtabs()), m.group(2).strip()))
    domains, cur = [], None
    levels = sorted({r[0] for r in rows})
    if len(levels) < 2:
        return []
    for ind, name in rows:
        if ind == levels[0]:
            cur = {"name": name, "weightPct": None, "topics": []}
            domains.append(cur)
        elif cur is not None and strip_range(name) not in [t["name"] for t in cur["topics"]]:
            cur["topics"].append({"name": strip_range(name)})
    return domains if sum(len(d["topics"]) for d in domains) >= 4 else []


def from_text(text):
    best = []
    for dom_re, sub_re in SCHEMES:
        got = scheme(text, dom_re, sub_re)
        if sum(len(d["topics"]) for d in got) > sum(len(d["topics"]) for d in best) and len(got) >= 2:
            best = got
    if not good(best):
        best = toc(text) or best
    return best


def cefr_outline(text):
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"\s*CHAPTER 3:", l)), None)
    if start is None:
        return []
    domains, cur = [], None
    for line in lines[start + 1:]:
        if re.match(r"\s*CHAPTER [4-9]", line):
            break
        m = re.match(r"^\s*(3\.\d+\.(?:\d+\.)*)?\s*([A-Z][A-Za-z ,'/()-]{2,80}?)\s{2,}\d{1,3}\s*$", line)
        if not m:
            continue
        name = m.group(2).strip().capitalize()
        if m.group(1) and m.group(1).count(".") == 2:
            cur = {"name": name, "topics": []}
            domains.append(cur)
        elif cur is not None and name not in [t["name"] for t in cur["topics"]]:
            cur["topics"].append({"name": name})
    return [d for d in domains if d["topics"]]


def ap_units(text):
    units = {}
    for m in re.finditer(r"(?m)^\s*Unit\s+(\d{1,2})\s*:\s+([A-Z][^\n]{2,70}?)\s{2,}(\d{1,2})\s*[-\u2013]\s*(\d{1,2})\s*%", text):
        units.setdefault(m.group(1), {"name": strip_w(m.group(2)), "weightPct": (float(m.group(3)), float(m.group(4))), "topics": []})
    if len(units) < 3:
        return []
    for m in re.finditer(r"(?<![\d.])(\d{1,2})\.(\d{1,2})\s+([A-Z][A-Za-z,'()/ -]{2,60}?)(?=\s{2,}|\n|$)", text):
        u = units.get(m.group(1))
        name = m.group(3).strip()
        if u and ok_name(name) and not re.search(r"\b(and|to|of|the|in|for|with|on|a)$", name) and name not in [t["name"] for t in u["topics"]] and len(u["topics"]) < 40:
            u["topics"].append({"name": name})
    return [units[k] for k in sorted(units, key=int)]


def ap_flow_topics(path):
    flow = path.with_suffix(".flow.txt")
    if not flow.exists():
        try:
            subprocess.run(["flock", "-w", "120", LOCK, "systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=2G", "nice", "-n", "10", "pdftotext", str(path), str(flow)], capture_output=True, timeout=600)
        except subprocess.TimeoutExpired:
            return {}
    if not flow.exists():
        return {}
    lines = flow.read_text(errors="ignore").splitlines()
    skills = {m.group(1).lower() for l in lines for m in [re.match(r"^([A-Z][A-Za-z ,]{3,40}?) \d$", l.strip())] if m}
    skills |= {"concept explanation", "argumentation", "visual representations", "questions and methods", "representing data", "statistical analysis", "data analysis", "text analysis", "model analysis", "mathematical routines", "making connections", "changing representations"}
    out = {}
    for i, line in enumerate(lines):
        m = re.match(r"^TOPIC (\d{1,2})\.(\d{1,2})\s*$", line.strip())
        if not m:
            continue
        j, parts, skip = i + 1, [], False
        while j < len(lines) and j < i + 20:
            t = lines[j].strip()
            j += 1
            if not t or t.isupper() or re.match(r"^\d", t):
                if parts and " ".join(parts).lower() in skills:
                    parts = []
                    continue
                if parts:
                    k = j
                    while k < len(lines) and not lines[k].strip():
                        k += 1
                    if re.match(r"^(\d\.[A-Z]|[A-Z]{3,4}-\d)", t) or (k < len(lines) and re.match(r"^\d\.[A-Z]\b", lines[k].strip())):
                        parts = []
                        continue
                    break
                continue
            if t.startswith("Required Course Content"):
                break
            parts.append(t)
        name = " ".join(parts)
        if ok_name(name) and not re.match(r"^(Identify|Describe|Explain|Analyze|Compare|Use|Calculate|Evaluate|Develop|Justify|Articulate|Determine|Interpret|Apply|Support|The suggested)\b", name):
            out.setdefault(m.group(1), {}).setdefault(f"{m.group(1)}.{m.group(2)}", name)
    return {u: [{"name": n} for _, n in sorted(t.items(), key=lambda kv: int(kv[0].split(".")[1]))] for u, t in out.items()}


def pdf_text(path):
    txt = path.with_suffix(".txt")
    if not txt.exists():
        try:
            subprocess.run(["flock", "-w", "120", LOCK, "systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=2G", "nice", "-n", "10", "pdftotext", "-l", "60", "-layout", str(path), str(txt)], capture_output=True, timeout=1200)
        except subprocess.TimeoutExpired:
            return ""
    return txt.read_text(errors="ignore") if txt.exists() else ""


def tidy(domains):
    for d in domains:
        w = d.pop("weightPct", None)
        if isinstance(w, tuple):
            d["weightRange"] = [w[0], w[1]]
        elif w is not None:
            d["weightPct"] = w
    return domains[:40]


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) > 2 and w not in ("the", "and", "for", "exam", "test", "certification", "certificate", "certified", "pdf", "files", "sites")}


def page_text(data):
    t = re.sub(r"(?s)<(script|style|nav|footer|header)\b.*?</\1>", " ", data.decode("utf-8", "ignore"))
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def analyse(cid, url, data, depth, name="", ctx=None):
    ctx = {} if ctx is None else ctx
    fmt = "pdf" if data[:5] == b"%PDF-" else "html"
    if fmt == "pdf":
        path = RAW / f"{cid}-{depth}.pdf"
        text = pdf_text(path)
        doms = ap_units(text)
        if doms:
            flow = ap_flow_topics(path)
            for k, d in enumerate(doms, 1):
                if flow.get(str(k)):
                    d["topics"] = flow[str(k)]
        else:
            doms = apply_table_weights(from_text(text), text)
        ctx.update(text=text, links=[], ratio=0.0)
        return fmt, tidy(doms), []
    p = Outline()
    try:
        p.feed(data.decode("utf-8", "ignore"))
    except Exception:
        return fmt, [], []
    page = data.decode("utf-8", "ignore")
    text = page_text(data)
    link_chars = sum(len(t) for _, t in p.links)
    ctx.update(text=text, links=[t for _, t in p.links], ratio=link_chars / max(len(text), 1))
    doms = from_html(p.items) if OUTLINE_WORDS.search(page) else []
    want, scored = words(name), {}
    for href, text in p.links:
        full = urljoin(url, href)
        label = text + " " + re.sub(r"[-_/.]", " ", href)
        if not full.startswith("https://") or full == url:
            continue
        lw = words(label)
        score = len(want & lw) - 0.2 * len(lw - want) + (3 if LINK_WORDS.search(label) else 0) + (1 if ".pdf" in full.lower() else 0)
        if score >= 2.5:
            scored[full] = max(score, scored.get(full, 0))
    return fmt, tidy(doms), sorted(scored, key=lambda k: -scored[k])[:4]


MARKERS = re.compile(r"content outline|exam objectives?|objective domain|domains?\b|test specifications?|exam specifications?|blueprint|weight(?:ing)?|\d{1,2}\s*%|task list|knowledge areas?|content areas?|unit \d|syllabus|test plan|areas? of operation|competenc", re.I)
QUESTION = re.compile(r"\?\s*$|^(which|what|how|why|when|who|where|is|are|does|do|can|should)\b", re.I)
NOISE = re.compile(r"eligibility|accommodations?|identification|\bid\b|check-in|test day|confidentiality|suggested skill|\bshall\b|\bmust\b|\byour?\b|create account|\$\d|exam application|prerequisite|recommended training|practice exams?|\bnews\b|announce|press release|webinar|register|renew|recertif|policy|policies|apply\b|login|log in|deadline|\b20\d\d\b|download|\.pdf\b|clarifications|poster|faq|handbook|brochure|fees?\b|schedul|contact|sample (question|item)|practice test|exam description$|course overview|at a glance", re.I)


def evidence(domains, text, link_texts, link_ratio):
    names = [d["name"] for d in domains] + [t["name"] for d in domains for t in d["topics"]]
    links = {l.lower() for l in link_texts if l}
    is_bad = lambda n: n.lower() in links or QUESTION.search(n) or NOISE.search(n) or JUNK.search(n)
    bad = [n for n in names if is_bad(n)]
    return {"markers": len(MARKERS.findall(text)), "linkRatio": round(link_ratio, 2), "names": len(names), "badNames": len(bad), "strong": len(STRONG.findall(text)), "badDomains": sum(1 for d in domains if is_bad(d["name"])), "badExamples": bad[:3]}


STRONG = re.compile(r"content outline|exam objectives?|test specifications?|exam specifications?|blueprint|exam guide|study guide|task list|\bunit \d|areas? of operation|knowledge areas?|syllabus|test plan|domain \d|\d{1,2}\s*%|course and exam description|certification standards", re.I)


def bad_domain(d):
    n = d["name"]
    return bool(QUESTION.search(n) or NOISE.search(n) or JUNK.search(n) or n[:1].islower() or len(n.split()) > 12 or re.search(r"\b(must|should|describes|will)\b", n, re.I))


def prune(domains):
    kept = [d for d in domains if d["topics"] and not bad_domain(d)]
    weighted = [d for d in kept if d.get("weightPct") is not None or d.get("weightRange")]
    numbered = lambda d: bool(re.match(r"^\d", d["name"]))
    if len(weighted) >= 3 and all(numbered(d) for d in weighted):
        return [d for d in kept if numbered(d) or d in weighted]
    return kept


def table_weights(text):
    rows = [weight(m.group(0)) for m in re.finditer(r"(?m)^\s*(?:[IVX]{1,4}|\d{1,2})\.\s+\S.*?\s\d{1,2}(?:\s*[-\u2013]\s*\d{1,2})?\s*%\s*$", text)]
    if len(rows) >= 2:
        return rows
    m = re.search(r"Percentage of(.*?)TOTAL", text, re.S)
    if m:
        return [float(x) for x in re.findall(r"(\d{1,3})%", m.group(1))]
    return []


def apply_table_weights(domains, text):
    if not domains or all(d.get("weightPct") is not None for d in domains):
        return domains
    rows = table_weights(text)
    if len(rows) == len(domains):
        for d, w in zip(domains, rows):
            d["weightPct"] = w
    return domains


def validate(rec):
    ev = rec.get("evidence") or {}
    doms = rec.get("domains") or []
    if re.search(r"bulletin|orientation|sanction|guideline|polic(y|ies)|code.of.ethics|bylaws|teletherapy|annual.report|newsletter", rec.get("sourceUrl", ""), re.I):
        return "source document is a policy or orientation text"
    names = [t["name"] for d in doms for t in d["topics"] if len(t["name"].split()) > 3]
    if len(names) >= 6 and len(set(names)) < 0.7 * len(names):
        return "topic names repeat"
    if any(not re.sub(r"^[\d.]+\s+", "", d["name"])[:1].isalpha() or d["name"][:1].islower() or len(d["name"].split()) > 12 or re.search(r"\b(must|should|describes|will)\b", d["name"], re.I) for d in doms):
        return "domain names read as sentences"
    if not ev.get("strong", 1):
        return "document carries no exam outline marker"
    topics = sum(len(d["topics"]) for d in doms)
    if len(doms) < 3 and topics < 8:
        return "fewer than 3 domains and 8 topics"
    if ev.get("markers", 0) < 2:
        return "document carries no outline markers"
    if ev.get("linkRatio", 0) > 0.5:
        return "page text is mostly links"
    if ev.get("badDomains", 0) > 0 or ev.get("badNames", 0) > 0.15 * max(ev.get("names", 1), 1):
        return "names read as links, navigation, news or questions: " + "; ".join(ev.get("badExamples", []))
    return None


def good(domains):
    return len(domains) >= 2 and sum(len(d["topics"]) for d in domains) >= 5


def code_tokens(cid, prefix):
    return [t for t in re.split(r"[-_]", re.sub(prefix, "", cid)) if t]


def label_tokens(s):
    return re.findall(r"[a-z0-9]+", s.lower().replace("%20", " "))


def code_match(code, label):
    lt = label_tokens(label)
    return all(any(w == t or (len(t) >= 3 and w.startswith(t[:3])) for w in lt) for t in code)


def page_links(url, data):
    p = Outline()
    p.feed(data.decode("utf-8", "ignore"))
    return [(urljoin(url, h), t) for h, t in p.links if h and not h.startswith(("#", "mailto:"))]


FAMILY_LINKS = {}


def family_links(fam):
    key = fam.get("body") or fam.get("stage")
    if key not in FAMILY_LINKS:
        links = []
        queue = list(fam.get("index", []))
        while queue:
            u = queue.pop(0)
            code, data = fetch(u, RAW / f"_family-{hashlib.sha1(u.encode()).hexdigest()[:10]}.html")
            if code != 200:
                continue
            found = page_links(u, data)
            links += found
            if u in fam.get("index", []) and fam.get("follow"):
                queue += [h for h, _ in dict.fromkeys(found) if re.search(fam["follow"], h) and h not in fam["index"]]
        FAMILY_LINKS[key] = list(dict.fromkeys(links))
    return FAMILY_LINKS[key]


def candidates(c, fam):
    code = code_tokens(c["id"], fam.get("strip", ""))
    if fam.get("template"):
        return [t.format(code="-".join(code)) for t in ([fam["template"]] if isinstance(fam["template"], str) else fam["template"])]
    out = []
    for href, text in family_links(fam):
        label = ("" if fam.get("matchHref") else text) + " " + re.sub(r"[-_/.]", " ", href.split("/")[-1] or href)
        if re.search(fam.get("linkPattern", "."), href + " " + text, re.I) and code_match(code, label):
            out.append(href)
    if not out and fam.get("shared"):
        out = [fam["shared"]]
    return list(dict.fromkeys(out))[:3]


def slice_for(text, code):
    tag = re.compile(r"\b" + re.escape(code.upper()) + r"\b")
    other = re.compile(r"\(Test (?!" + re.escape(code.upper()) + r"\))[A-Z]{1,2}\d{1,2}\)")
    lines = text.splitlines()
    best = ""
    for i, line in enumerate(lines):
        if tag.search(line) and "Test" in line:
            end = next((j for j in range(i + 1, min(len(lines), i + 600)) if other.search(lines[j])), min(len(lines), i + 600))
            seg = "\n".join(lines[i:end])
            if len(from_text(seg)) > len(from_text(best)):
                best = seg
    return best


def try_url(c, url, n, fam=None):
    ext = "pdf" if url.lower().split("?")[0].endswith(".pdf") else "html"
    shared = bool(fam and fam.get("shared") == url)
    dest = RAW / (f"_shared-{hashlib.sha1(url.encode()).hexdigest()[:10]}.{ext}" if shared else f"{c['id']}-{n}.{ext}")
    code, data = fetch(url, dest)
    if code != 200 or not data:
        return code, None, [], [], {}
    ctx = {}
    if shared and data[:5] == b"%PDF-":
        if dest.suffix != ".pdf":
            pdf = dest.with_suffix(".pdf")
            pdf.write_bytes(data)
            dest = pdf
        text = pdf_text(dest)
        if fam.get("parser") == "cefr":
            return code, "pdf", cefr_outline(text), [], {"framework": True, "text": text, "links": [], "ratio": 0.0}
        part = slice_for(text, code_tokens(c["id"], fam.get("strip", ""))[-1])
        return code, "pdf", tidy(from_text(part)), [], {"text": part, "links": [], "ratio": 0.0}
    fmt, doms, links = analyse(c["id"], url, data, n, c["name"], ctx)
    return code, fmt, doms, links, ctx


def build(c, today, seeds, families):
    cid = c["id"]
    fam = next((f for f in families if c["body"].startswith(f.get("body", "\0")) or c["stage"] == f.get("stage")), None)
    home = seeds.get(cid) or (c.get("syllabus") or {}).get("url") or c["sources"][0]
    cands = candidates(c, fam) if fam else []
    urls = ([seeds[cid]] if cid in seeds else []) + ([home] + cands if fam and fam.get("parser") == "cefr" else cands + [home])
    rec = {"certId": cid, "name": c["name"], "body": c["body"], "sourceUrl": home, "fetchedAt": today, "format": None, "domains": [], "provenance": "blocked", "reason": None}
    if fam and cid in fam.get("umbrella", []):
        rec["reason"] = "umbrella credential; outlines sit under its discipline certs"
        return rec
    if fam and fam.get("noOutline"):
        rec.update(provenance="none-published", reason=fam["noOutline"])
        return rec
    tried, codes, n, failed, mapped = set(), [], 0, None, None
    queue = list(dict.fromkeys(urls))
    while queue and n < 7:
        url = queue.pop(0)
        if url in tried:
            continue
        tried.add(url)
        code, fmt, doms, links, ctx = try_url(c, url, n, fam)
        n += 1
        codes.append(code)
        doms = prune(doms)
        if good(doms):
            ev = evidence(doms, ctx.get("text", ""), ctx.get("links", []), ctx.get("ratio", 0.0))
            cand = dict(rec, sourceUrl=url, format=fmt, domains=doms, evidence=ev)
            why = validate(cand)
            if ctx.get("framework") and not why:
                mapped = dict(cand, provenance="framework-mapped", reason="exam publishes no parseable specification; outline is the CEFR descriptor scales for its level " + c["level"])
            elif not why:
                cand.update(provenance="fetched", reason=None)
                return cand
            else:
                failed = failed or dict(rec, sourceUrl=url, format=fmt, provenance="unverified", reason=why, evidence=ev)
        queue += [l for l in links if l not in tried]
    if mapped:
        return mapped
    if failed:
        return failed
    rec["reason"] = (fam or {}).get("blockedReason") or ("no outline located; http " + ",".join(str(x) for x in codes))
    return rec


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    args = sys.argv[1:]
    if args and args[0] == "--check":
        print(json.dumps({Path(a).stem: validate(json.loads(Path(a).read_text())) for a in args[1:]}))
        return
    redo = "--redo" in args
    only = {a for a in args if not a.startswith("--")}
    cfg = json.loads(SOURCES.read_text())
    seeds, families = cfg["sources"], cfg.get("families", [])
    today = datetime.date.today().isoformat()
    certs = sorted(json.loads(GRAPH.read_text())["certs"], key=lambda c: (c["body"], c["id"]))
    done = 0
    for n, c in enumerate(certs):
        if only and c["id"] not in only and not any(c["body"].startswith(o) for o in only):
            continue
        path = OUT / f"{c['id']}.json"
        if path.exists() and not redo and not only and json.loads(path.read_text()).get("evidence"):
            continue
        rec = build(c, today, seeds, families)
        path.write_text(json.dumps(rec, ensure_ascii=False, indent=1) + "\n")
        done += 1
        if done % 25 == 0:
            print(n, "of", len(certs), c["id"], rec["provenance"], flush=True)
    demote_duplicates(families)
    index()


def demote_duplicates(families):
    shared = {f["shared"] for f in families if f.get("shared")}
    recs = [json.loads(p.read_text()) for p in sorted(OUT.glob("*.json")) if p.name != "index.json"]
    groups = {}
    for r in recs:
        if r["provenance"] == "fetched" and r["sourceUrl"] not in shared:
            groups.setdefault((r["sourceUrl"], json.dumps(r["domains"])), []).append(r)
    for rs in groups.values():
        if len(rs) > 2:
            for r in rs:
                r.update(provenance="unverified", domains=[], format=None, reason="source page carries one generic outline for many certs; no cert-specific outline located")
                r.pop("sha256", None)
                (OUT / f"{r['certId']}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n")


def index():
    recs = [json.loads(p.read_text()) for p in sorted(OUT.glob("*.json")) if p.name != "index.json"]
    counts = {k: sum(r["provenance"] == k for r in recs) for k in ("fetched", "framework-mapped", "unverified", "none-published", "blocked")}
    body = {}
    for r in recs:
        b = body.setdefault(r["body"], {k: 0 for k in counts})
        b[r["provenance"]] += 1
    doc = {"generated": datetime.date.today().isoformat(), "certs": len(recs), "counts": counts, "domains": sum(len(r["domains"]) for r in recs), "topics": sum(len(d["topics"]) for r in recs for d in r["domains"]), "byBody": dict(sorted(body.items())), "files": {r["certId"]: r["provenance"] for r in recs}}
    (OUT / "index.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: doc[k] for k in ("certs", "counts", "domains", "topics")}))


if __name__ == "__main__":
    main()

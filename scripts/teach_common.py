import hashlib
import html
import json
import re
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "opensources-raw" / "sections"
SOURCES = ROOT / "data" / "opensources" / "sources.json"
TIMEOUT = 20
UA = "Mozilla/5.0 (X11; Linux x86_64) bucket-foundation-teach"
EXCERPT_MAX = 6000
MIN_CHARS = 800
PD = {"PD-USGov"}
FIGURE = re.compile(r"(Figure\s+\d+[-.\d]*[^.\n]{0,160}\.?)|(\(credit[^)]{0,200}\))|(Credit:[^\n]{0,200})|(Table\s+\d+[-.\d]*[^.\n]{0,120})", re.I)
HEADING_LINE = re.compile(r"^[A-Z][A-Za-z0-9 ,/&()'\-]{3,70}$")
NOT_LESSON = re.compile(r"(^|[:\s])(introduction|prelude|summary|key terms|key concepts|review|glossary|index|preface|front matter|table of contents|references|appendix: references|full book)\b|\.S:|\(summary\)|^introduction to\b", re.I)
FAA_CATEGORY = [("helicopter", "helicopter"), ("rotorcraft", "helicopter"), ("gyroplane", "gyroplane"), ("balloon", "balloon"), ("glider", "glider"), ("weight-shift", "weight-shift"), ("powered parachute", "powered-parachute"), ("powered-lift", "powered-lift"), ("seaplane", "seaplane")]
LICENCE_LINK = re.compile(r"creativecommons\.org/licenses/([a-z-]+)/(\d\.\d)", re.I)
LICENCE_TAG = re.compile(r"licenseversion:(\d)(\d)")
CREDIT_LINE = re.compile(r"shared under (?:a|the)\s+(.{2,60}?)\s+licen[sc]e and was authored, remixed, and/or curated by\s+(.{2,200}?)\s*(?:\(| via | directly on |(?<!\b[A-Z])\.\s+(?:[A-Z][a-z]|/\*)|\.?$)", re.I)
USABLE = {"CC-BY", "CC-BY-SA", "PD-USGov", "PD"}


def sources():
    return {s["sourceId"]: s for s in json.loads(SOURCES.read_text())}


def raw_path(url):
    return RAW / hashlib.sha1(url.encode()).hexdigest()


class Fetcher:
    def __init__(self):
        self.last = {}
        self.fetched = 0

    def get(self, url):
        p = raw_path(url)
        if p.exists():
            return p
        if p.with_suffix(".err").exists():
            return None
        host = urlparse(url).netloc
        gap = 1.0 - (time.monotonic() - self.last.get(host, 0))
        if gap > 0:
            time.sleep(gap)
        self.last[host] = time.monotonic()
        tmp = p.with_suffix(".part")
        code = subprocess.run(["curl", "-sL", "--max-time", str(TIMEOUT), "-A", UA, "-o", str(tmp), "-w", "%{http_code}", url], capture_output=True, text=True).stdout
        self.fetched += 1
        if code != "200":
            tmp.unlink(missing_ok=True)
            p.with_suffix(".err").write_text(code or "0")
            return None
        tmp.rename(p)
        return p


def plain(p):
    data = p.read_bytes()
    if data[:4] == b"%PDF":
        return subprocess.run(["pdftotext", "-q", str(p), "-"], capture_output=True, text=True, timeout=120).stdout, "pdf"
    t = data.decode("utf-8", errors="ignore")
    m = re.search(r'(?is)<(?:div|section)[^>]*class="[^"]*mt-content-container[^"]*"[^>]*>(.*)', t) or re.search(r"(?is)<main[^>]*>(.*)</main>", t)
    t = m.group(1) if m else t
    t = re.sub(r"(?is)<(script|style|nav|header|footer|aside)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?i)<(h[1-6]|p|li|br|div|tr)[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = "\n".join(re.sub(r"[ \t]+", " ", line).strip() for line in t.splitlines())
    return re.sub(r"\n{2,}", "\n", t).strip(), "html"


def page_licence(p, licence):
    if licence in PD:
        return {"name": "Public domain, U.S. government work", "version": None, "url": "https://www.copyright.gov/title17/92chap1.html#105", "readFromPage": False}
    raw = html.unescape(p.read_bytes()[:600000].decode("utf-8", errors="ignore"))
    tag = LICENCE_TAG.search(raw)
    link = LICENCE_LINK.search(raw)
    version = f"{tag.group(1)}.{tag.group(2)}" if tag else (link.group(2) if link else None)
    kind = (link.group(1).upper() if link else licence.replace("CC-", "")).replace("CC-", "")
    name = f"CC {kind.replace('-', ' ')} {version}" if version else None
    url = f"https://creativecommons.org/licenses/{kind.lower()}/{version}/" if version else None
    return {"name": name, "version": version, "url": url, "kind": kind, "readFromPage": bool(version)}


def credit_line(p):
    raw = p.read_bytes().decode("utf-8", errors="ignore")
    flat = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    m = CREDIT_LINE.search(flat)
    if not m:
        return None, None
    return m.group(1).strip(), m.group(2).strip()


def licence_code(text):
    t = re.sub(r"[^A-Z0-9.]+", " ", (text or "").upper()).split()
    if "PUBLIC" in t or "CC0" in t:
        return "PD", None
    parts = [x for x in t if x in {"BY", "SA", "NC", "ND"}]
    ver = next((x for x in t if re.fullmatch(r"\d\.\d", x)), None)
    return ("CC-" + "-".join(parts)) if parts else None, ver


def skip_contents(text, a):
    leaders = [m.end() for m in re.finditer(r"\.{4,}[^\n]*\n", text[a:a + 40000])]
    return a + leaders[-1] if len(leaders) >= 5 else a


def excerpt_range(text, kind, heading):
    a, b = raw_range(text, kind, heading)
    a2 = skip_contents(text, a)
    if a2 != a:
        b = min(len(text), a2 + EXCERPT_MAX)
    return a2, b


def raw_range(text, kind, heading):
    if kind == "pdf" and heading:
        pos = 0
        start = None
        target = re.sub(r"\W+", " ", heading).lower().strip()
        for line in text.splitlines(keepends=True):
            s = line.strip()
            if start is None and re.sub(r"\W+", " ", s).lower().strip() == target:
                start = pos
            elif start is not None and pos > start + 200 and HEADING_LINE.match(s) and len(s.split()) <= 8 and not s.endswith("."):
                return start, min(pos, start + EXCERPT_MAX)
            pos += len(line)
        if start is not None:
            return start, min(len(text), start + EXCERPT_MAX)
    m = re.search(r"(?im)^(learning objectives|introduction)\b", text)
    start = m.start() if m else 0
    stop = re.search(r"(?im)^(key terms|summary|exercises|review questions|homework|references)\s*$", text[start + 200:])
    end = start + 200 + stop.start() if stop else len(text)
    return start, min(end, start + EXCERPT_MAX)


def faa_category(text):
    t = text.lower()
    return next((cat for k, cat in FAA_CATEGORY if k in t), None)


def cert_category(cert_id):
    return faa_category(cert_id.replace("-", " ")) or ("airplane" if cert_id.startswith("faa-") else None)


def check_section(section, fetcher, srcs):
    reasons = []
    url = section["url"]
    title = section.get("title") or ""
    heading = (sorted(section.get("headings") or []) or [None])[0]
    if section["family"] == "faa":
        if not url.lower().endswith(".pdf"):
            reasons.append("faa landing or index page")
        cat = faa_category(" ".join([srcs.get(section["sourceId"], {}).get("work", ""), title]))
        if cat and cat != "seaplane" and not any(cert_category(c) == cat for c in section["certs"]):
            reasons.append(f"faa {cat} handbook for a cert of another category")
    if NOT_LESSON.search(heading or title):
        reasons.append("intro, summary or reference page")
    if reasons:
        return None, reasons
    p = fetcher.get(url)
    if p is None:
        return None, ["source not fetched"]
    text, kind = plain(p)
    a, b = excerpt_range(text, kind, heading if section["family"] == "faa" else None)
    if text[a:b].count("....") >= 5:
        return None, ["excerpt is a table of contents"]
    if b - a < MIN_CHARS:
        return None, [f"stub under {MIN_CHARS} characters"]
    src = srcs.get(section["sourceId"], {})
    lic = page_licence(p, section["licence"])
    line_licence, line_credit = credit_line(p)
    if line_licence:
        code, ver = licence_code(line_licence)
        if code and ver:
            lic = {"name": f"{code.replace('-', ' ')} {ver}", "version": ver, "url": f"https://creativecommons.org/licenses/{code[3:].lower()}/{ver}/", "kind": code[3:], "readFromPage": True}
    credit = line_credit or src.get("authors") or src.get("publisher")
    if not lic["name"]:
        return None, ["licence version not on page"]
    if lic.get("kind") and re.search(r"\b(NC|ND)\b", lic["kind"].replace("-", " ")):
        return None, [f"page licence {lic['name']} is not open"]
    if not credit or (isinstance(credit, str) and re.fullmatch(r"[a-z0-9_.\-]+", credit)):
        return None, ["no real author or publisher credit"]
    ex = text[a:b]
    return {
        "format": kind,
        "textSha256": hashlib.sha256(text.encode()).hexdigest(),
        "range": [a, b],
        "excerptSha256": hashlib.sha256(ex.encode()).hexdigest(),
        "chars": b - a,
        "figureExclusions": [[a + m.start(), a + m.end()] for m in FIGURE.finditer(ex)],
        "retrieved": time.strftime("%Y-%m-%d", time.gmtime(p.stat().st_mtime)),
        "licence": lic,
        "credit": credit,
        "creditField": "page credit line" if line_credit else ("authors" if src.get("authors") else "publisher"),
        "work": src.get("work"),
    }, []

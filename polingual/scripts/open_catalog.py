#!/usr/bin/env python3
import argparse
import copy
import hashlib
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog_media
import catalog_text
import input_bundle as ib
import input_provenance as prov
import mojibake
import open_catalog_fetch as of
import open_stories as st
from catalog_approved import APPROVED
from catalog_text import modes, page_stats, span_problems, utf16

REPORTS = Path(os.environ.get("POLINGUAL_CATALOG_REPORTS", Path.home() / ".cache/polingual-catalog-v1-reports"))
OUT = Path(os.environ.get("POLINGUAL_CATALOG_DIR", Path.home() / ".cache/polingual-catalog-v1"))
LEGACY = {"stories": Path.home() / ".cache/polingual-open-stories", "news": Path.home() / ".cache/polingual-open-news"}
SCHEMA = Path(__file__).resolve().parent.parent / "src/lib/input/catalog.schema.json"
MAX_BYTES = 4_000_000
UNLISTED = frozenset({"pa"})
SOURCE = "global-storybooks"
LEVELS = {1: "A1", 2: "A1", 3: "A2", 4: "B1", 5: "B1"}
CC = re.compile(r"creativecommons\.org/licenses/(by(?:-[a-z]+)*)/(\d\.\d)")
TABLE_ROW = re.compile(r"^\[?(\d{4})\b.*$", re.M)
HERE = Path(__file__).resolve().parent
PINS, REVIEWS, RELEASE = (HERE / f"catalog_{n}.json" for n in ("pins", "reviews", "release"))
LANGS = ("ang", "ar", "cs", "de", "el", "en", "es", "fa", "fi", "fr", "grc", "he", "hi", "id", "it", "ja", "ko", "la",
         "nl", "pl", "pt", "ru", "sa", "sv", "ta", "th", "tr", "vi", "zh-Hans")
NO_ORIGINAL = "human origin unproven: no rule clears an English original"
NO_TRANSLATION = "human origin unproven: no rule clears a translation beside its text"
MODES = ("read", "listen", "watch")
BETA_BELOW = 20
MAX_CATALOG = 2_000_000
PROCESS_COMMIT = "52d214ca145b06295a4597e2fbeb98d6c06e4c83"
PROCESS_TEXT = "individually completed by human translators"
SITE_TEXT = "translated individually by human translators"
EVIDENCE_FILES = ("evidence/gsn-imagebank.md", "evidence/gsn-audio.md", "evidence/storybookscanada-faq.html")
TOKENS = "tokens.json"
MEDIA_HOSTS = {"image": frozenset({"www.storybookscanada.ca"}), "audio": frozenset({"www.storybookscanada.ca"})}
PROCESS_EVIDENCE = {
    "kind": "dated-statement", "statement": PROCESS_TEXT, "date": of.ATTESTED_UNTIL,
    "url": f"https://github.com/global-asp/guidelines-process/blob/{PROCESS_COMMIT}/README.md"}
SITE_EVIDENCE = {"kind": "statement", "statement": SITE_TEXT, "url": "https://www.storybookscanada.ca/about/faq/"}
CREDIT_LABELS = {
    "authors": ("Written by", "Skriven av"), "illustrators": ("Illustrated by", "Illustrerad av"),
    "translators": ("Translated by", "Översatt av"), "readers": ("Read by", "Uppläst av", "Läst av"),
    "level": ("Level", "Nivå"), "origin": ("Source", "Källa")}
ENTRY_COPY = ("id", "lang", "title", "source", "kind", "level", "levelBasis", "credits", "spokenLanguage", "captionLanguages")
SW_FLAGS = ("isTranslation", "isRelevelled", "isAdapted")


def story(raw):
    text = mojibake.decode(raw)
    if text is None:
        return None
    text = text.replace("\r\n", "\n")
    head, *blocks = re.split(r"^##[ \t]*$", text, flags=re.M)
    title = head.strip().removeprefix("#").strip()
    meta, pages, blank = {}, [], False
    for block in blocks:
        lines = [line.strip() for line in block.strip().splitlines()]
        if any(line.startswith("* License:") for line in lines):
            for line in lines:
                key, sep, value = line.removeprefix("* ").partition(":")
                if sep:
                    meta[key.strip().lower()] = value.strip()
            continue
        body = [line for line in lines if line and not line.startswith("![")]
        if body:
            pages.append(body)
        else:
            blank = True
    cjk = meta.get("language") in ("zh", "ja")
    pages = [("" if cjk else " ").join(lines) for lines in pages]
    return {"title": title, "pages": pages, "meta": meta, "blank": blank}


def people(value):
    return [n.strip() for n in re.split(r",|;|&|\band\b|、", value or "") if n.strip()]


def same_people(a, b):
    key = lambda ns: {unicodedata.normalize("NFC", n).casefold() for n in ns}
    return key(a) == key(b)


def credited(needed, named):
    return {n.casefold() for n in needed} <= {n.casefold() for n in named}


def plain(fragment):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def site_page(raw):
    text = mojibake.decode(raw)
    if text is None or 'id="colophon"' not in text:
        return None
    body, tail = text.split('id="colophon"', 1)
    fields = {}
    for label, value in re.findall(r'colophon-heading">([^<]*?):</span>(.*?)</h5>', tail, re.S):
        fields[plain(label)] = value
    pick = lambda role: next((fields[k] for k in CREDIT_LABELS[role] if k in fields), "")
    level = re.search(r"(\d)", plain(pick("level")))
    origin = re.search(r"africanstorybook\.org/reader\.php\?id=(\d+)", pick("origin"))
    licences = sorted({f"{n.upper()} {v}" for n, v in CC.findall(tail)})
    pages = [plain(p) for p in re.findall(r'<div class="[^"]*-txt def">\s*<h\d[^>]*>(.*?)</h\d>', body, re.S)]
    title = re.search(r'<h1[^>]*>\s*<span class="def">(.*?)</span>', body, re.S)
    images = re.findall(r'<div[^>]*id="text(\d+)"[^>]*>\s*<div[^>]*>\s*<img class="img-responsive" src="([^"]+)"', body)
    audio = re.findall(r'<audio id="audio(\d+)"[^>]*src="([^"]+)"', body)
    return {**{r: people(plain(pick(r))) for r in ("authors", "illustrators", "translators", "readers")},
            "level": int(level[1]) if level else None, "asb": origin[1] if origin else None, "licences": licences,
            "pages": pages, "title": plain(title[1]) if title else "", "audio": audio, "images": images}


def licence_table(text):
    out = {}
    for m in TABLE_ROW.finditer(text):
        found = CC.search(m[0])
        if found:
            out[m[1]] = f"{found[1].upper()} {found[2]}"
    return out


def asb_item(raw):
    text = mojibake.decode(raw) if raw else None
    if text is None:
        return None
    _, roles, lines = st.asb_page_text(text)
    lic = st.asb_licence(lines)
    return {"authors": [n for k in ("author", "contributor") for v in roles.get(k, []) for n in people(v)],
            "translators": [n for v in roles.get("translation", []) for n in people(v)],
            "licence": f"BY {lic['version']}" if lic and lic["name"] == "CC BY" and lic["version"] else None}


def rights(page, images, audio, asb):
    return {"page": page["licences"][0] if len(page["licences"]) == 1 else None, "image": images, "audio": audio,
            "original": asb["licence"] if asb else None}


def rights_problem(r):
    values = set(r.values())
    if None in values:
        return "licence version unverified at a source"
    if len(values) > 1:
        return "licence version conflict between sources"
    if not re.fullmatch(r"BY \d\.\d", values.pop()):
        return "licence bars paid use"
    return None


def encodes(char, codec):
    try:
        return len(char.encode(codec)) == 2
    except UnicodeEncodeError:
        return False


def han_script(text):
    han = {c for c in text if "一" <= c <= "鿿"}
    simplified = {c for c in han if encodes(c, "gb2312") and not encodes(c, "big5")}
    traditional = {c for c in han if encodes(c, "big5") and not encodes(c, "gb2312")}
    if simplified and not traditional:
        return "Hans"
    if traditional and not simplified:
        return "Hant"
    return "unknown"


def text_problems(title, pages):
    out = [f"corrupt text: {p}" for p in mojibake.found("\n".join([title, *pages]))]
    if not title or not pages:
        out.append("no text")
    if any(prov.text_sha(p) in prov.CAPTIONS for p in pages):
        out.append("text matches a blocked caption")
    return out


def spans(text, tokens):
    out, pos = [], 0
    for t in tokens:
        at = text.index(t["surface"], pos)
        end = at + len(t["surface"])
        out.append({"start": utf16(text[:at]), "end": utf16(text[:end]), "lemma": t["lemma"],
                    **({"unmapped": True} if t.get("unmapped") else {})})
        pos = end
    return out


class SnapshotError(ValueError):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def repo_files(repo, commit):
    run = subprocess.run(["git", "--no-replace-objects", "-C", str(of.SRC / "git" / repo), "archive", "--format=tar", commit],
                         capture_output=True, check=True)
    with tarfile.open(fileobj=io.BytesIO(run.stdout)) as tar:
        return {m.name: tar.extractfile(m).read() for m in tar if m.isfile()}


def tree_digest(files):
    return sha256(json.dumps(sorted((n, sha256(d)) for n, d in files.items())).encode())


def stories_in(files):
    found = {}
    for name, raw in sorted(files.items()):
        m = re.fullmatch(r"([a-z]+)/(\d{4})_.*\.md", name)
        if m and m[1] in st.POLINGUAL_LANGS:
            found[(m[1], m[2])] = (name, raw)
    return found


def approved_json(name, path):
    raw = path.read_bytes()
    if sha256(raw) != APPROVED.get(name):
        raise SnapshotError(f"{path.name} is not the version approved in catalog_approved.py")
    return json.loads(raw)


class Snapshot:
    def __init__(self):
        self.pins = approved_json("pins", PINS)
        self.trees = {}

    def file(self, name):
        if name not in self.pins["files"]:
            return None
        path = of.SRC / name
        if not path.is_file() or sha256(path.read_bytes()) != self.pins["files"][name]:
            raise SnapshotError(f"{name} differs from its pin")
        return path.read_bytes()

    def tree(self, repo, when):
        pin = self.pins["trees"][f"{repo} {when}"]
        key = (repo, pin["commit"])
        if key not in self.trees:
            self.trees[key] = repo_files(*key)
        if tree_digest(self.trees[key]) != pin["sha256"]:
            raise SnapshotError(f"{repo} differs from its pin")
        return self.trees[key]

    def dated_commit(self, repo, when):
        commit = self.pins["trees"][f"{repo} {when}"]["commit"]
        day = of.git(repo, "--no-replace-objects", "show", "-s", "--format=%cs", commit).decode().strip()
        if day > of.ATTESTED_UNTIL:
            raise SnapshotError(f"{repo} {when} is later than {of.ATTESTED_UNTIL}")
        return commit

    def check_statements(self):
        if self.dated_commit("guidelines-process", "dated") != PROCESS_COMMIT:
            raise SnapshotError("the process statement is pinned to another commit")
        readme = self.tree("guidelines-process", "dated")["README.md"].decode("utf-8")
        faq = plain((self.file("evidence/storybookscanada-faq.html") or b"").decode("utf-8"))
        if PROCESS_TEXT not in readme or SITE_TEXT not in faq:
            raise SnapshotError("a source statement is missing from its snapshot")


def make_pins():
    trees = {"guidelines-process dated": PROCESS_COMMIT}
    for repo in ("global-asp", "sbc-source"):
        trees[f"{repo} current"] = of.git(repo, "rev-parse", "HEAD").decode().strip()
    trees["sbc-source dated"] = of.commit_at("sbc-source", of.ATTESTED_UNTIL)
    names, originals = set(EVIDENCE_FILES) | {TOKENS}, set()
    for path in (of.SRC / "site").glob("*/*/*.html"):
        names.add(str(path.relative_to(of.SRC)))
        page = site_page(path.read_bytes())
        if page and page["asb"]:
            originals.add(f"open-stories/asb/{page['asb']}.html")
    names |= {n for n in originals if (of.SRC / n).exists()}
    names |= {str(p.relative_to(of.SRC)) for p in (of.SRC / "media").glob("*") if p.is_file()}
    return {"trees": {k: {"commit": c, "sha256": tree_digest(repo_files(k.split()[0], c))} for k, c in trees.items()},
            "files": {n: sha256((of.SRC / n).read_bytes()) for n in sorted(names) if (of.SRC / n).exists()}}


def load_candidates(snap):
    current, dated = {}, {}
    for repo in ("global-asp", "sbc-source"):
        for key, (_, raw) in stories_in(snap.tree(repo, "current")).items():
            current[key] = {"raw": raw}
    commit = snap.dated_commit("sbc-source", "dated")
    for key, (name, raw) in stories_in(snap.tree("sbc-source", "dated")).items():
        dated[key] = {"repo": "sbc-source", "name": name, "commit": commit, "raw": raw}
    return current, dated


def check_story(lang, num, current, dated, page, images, audio, asb):
    reasons, now = [], story(current["raw"]) if current else None
    if current and now is None:
        reasons.append("source bytes are not UTF-8")
    tag = (now or {"meta": {}})["meta"].get("license", "")
    if "NC" in tag:
        reasons.append("licence bars paid use")
    elif tag != "[CC-BY]":
        reasons.append("no CC BY tag")
    s = story(dated["raw"]) if dated else None
    if s is None:
        return None, reasons + ["human origin unproven: no text dated by the source's human-translation statement"], None
    if s["meta"].get("license") != "[CC-BY]":
        reasons.append("dated text has no CC BY tag")
    if s["meta"].get("language") not in (None, lang):
        reasons.append("language tag differs from folder")
    if s["blank"]:
        reasons.append("a page has no text, so page numbers could shift")
    reasons += text_problems(s["title"], s["pages"])
    if lang == "zh" and han_script(s["title"] + "".join(s["pages"])) != "Hans":
        reasons.append("script not proven Simplified")
    if page is None:
        return s, reasons + ["no item page to check credits and licence"], None
    authors, translators = people(s["meta"].get("text")), people(s["meta"].get("translation"))
    if lang == "en":
        reasons.append(NO_ORIGINAL)
    if not authors or not translators:
        reasons.append("human origin unproven: author or translator missing")
    if not same_people(authors, page["authors"]) or not same_people(translators, page["translators"]):
        reasons.append("author or translator differs between source text and item page")
    if any(st.MACHINE.search(n) for n in translators):
        reasons.append("machine translation")
    if asb and not same_people(page["authors"], asb["authors"]):
        reasons.append("author differs from the African Storybook original")
    if asb and not credited(asb["translators"], page["authors"] + page["translators"]):
        reasons.append("the original's translator is not credited on the item page")
    if page["level"] not in LEVELS:
        reasons.append("no source level")
    r = rights(page, images, audio, asb)
    problem = rights_problem(r)
    if problem:
        reasons.append(problem)
    return s, list(dict.fromkeys(reasons)), r


def level_basis(level):
    return (f"Global Storybooks level {level}, set by words per story and text per page; "
            "the CEFR band is our estimate, unchecked by a reviewer")


def text_right(lang, s, dated, page, r, url):
    licence = st.licence("CC BY", r["page"].split()[1])
    return {"license": licence["label"], "licenseUrl": licence["url"], "sourceUrl": url,
            "people": page["authors"] + people(s["meta"].get("translation")),
            "licenseChecks": dict(r), "humanStatus": "attested",
            "changes": "line breaks joined; no words changed", "humanEvidence": [
                {"kind": "dated-text", "statement": "this text existed by this date", "date": of.ATTESTED_UNTIL,
                 "url": f'https://github.com/global-asp/{dated["repo"]}/blob/{dated["commit"]}/{quote(dated["name"])}'},
                PROCESS_EVIDENCE, SITE_EVIDENCE]}


def book_file(lang, num, s, dated, page, r, tokens):
    app = "zh-Hans" if lang == "zh" else lang
    url = f"{of.SITES['sv' if lang == 'sv' else 'sbc']}/stories/{lang}/{num}/"
    original = f'{st.ASB}/reader.php?id={page["asb"]}'
    right = text_right(lang, s, dated, page, r, url)
    translators = people(s["meta"].get("translation"))
    line = f'"{s["title"]}", written by {", ".join(page["authors"])}'
    line += f', translated by {", ".join(translators)}' if translators else ""
    line += (f'. Global Storybooks, {url}. Original: African Storybook, {original}.'
             f' {right["license"]} ({right["licenseUrl"]}). Text formatted for this app; no words changed.')
    return {
        "format": "polingual-catalog-item", "version": 1, "id": f"gsb-{app}-{num}", "lang": app, "title": s["title"],
        "source": SOURCE, "kind": "story", "level": LEVELS[page["level"]], "levelBasis": level_basis(page["level"]),
        "sourceLevel": {"scale": "Global Storybooks 1-5", "value": page["level"]}, "captionLanguages": [],
        "credits": {"line": line, "url": url, "original": original, "authors": page["authors"], "translators": translators,
                    "illustrators": [], "narrators": [], "speakers": [], "captioners": []},
        "rights": {"text": right},
        "pages": [{"n": n, "text": text, "tokens": spans_}
                  for n, (text, spans_) in enumerate(zip(s["pages"], tokens), 1)],
    }


def text_key(pages):
    return sha256(json.dumps(pages, ensure_ascii=False).encode())


def stored_tokens(store, lang, num, s):
    saved = store.get(f"gsb-{lang}-{num}")
    if not saved or saved["text"] != text_key(s["pages"]) or len(saved["pages"]) != len(s["pages"]):
        return None
    pages = [[catalog_text.trim(text, t) for t in tokens] for text, tokens in zip(s["pages"], saved["pages"])]
    for text, tokens in zip(s["pages"], pages):
        if not tokens or span_problems("page", text, tokens) or uncovered(text, tokens):
            return None
    return pages


def uncovered(text, tokens):
    raw, pos, left = text.encode("utf-16-le"), 0, ""
    for t in tokens:
        left += raw[pos * 2:t["start"] * 2].decode("utf-16-le")
        pos = t["end"]
    return bool(re.search(r"[^\W\d_]", left + raw[pos * 2:].decode("utf-16-le")))


def table_people(text, num):
    row = next((m[0] for m in TABLE_ROW.finditer(text) if m[1] == num), "")
    bold = re.search(r"\*\*(.+?)\*\*", row)
    return people(bold[1]) if bold else []


def receipt_fits(raw, url, digest, kind):
    try:
        receipt = json.loads(raw or b"null")
        final = urlsplit(receipt["finalUrl"])
        return (receipt["url"] == url and final.scheme == "https" and final.hostname in MEDIA_HOSTS[kind]
                and receipt["status"] == 200 and receipt["sha256"] == digest
                and datetime.fromisoformat(receipt["fetchedAt"]).tzinfo is not None)
    except (ValueError, KeyError, TypeError, AttributeError):
        return False


def media_record(record, item, page, snap, reviews, licence):
    kind, block, problems = record.get("kind"), record.get("block"), []
    if kind not in MEDIA_HOSTS:
        return None, ["no rule derives this media kind"]
    reviewer = reviews["reviewers"].get(record.get("reviewer"))
    if not reviewer:
        problems.append("no reviewer in the registry")
    elif kind == "audio" and item["lang"] not in reviewer["languages"]:
        problems.append("the reviewer is not registered for this language")
    if record.get("method") != {"image": "viewed", "audio": "listened"}[kind]:
        problems.append("the review method does not fit")
    if kind == "audio":
        problems.append("no dated source statement covers this recording")
    listed = {int(n): urljoin(item["credits"]["url"], u) for n, u in page["images" if kind == "image" else "audio"]}
    url = listed.get(block)
    if url is None or sorted(listed) != list(range(1, len(item["pages"]) + 2)):
        problems.append("the item page does not give this block one file")
    elif urlsplit(url).scheme != "https" or urlsplit(url).hostname not in MEDIA_HOSTS[kind]:
        problems.append("the file is on a host this source does not use")
    if not same_words(page["pages"], [p["text"] for p in item["pages"]]):
        problems.append("the item page text differs, so the match is unproven")
    table = snap.file(f"evidence/gsn-{'imagebank' if kind == 'image' else 'audio'}.md").decode("utf-8")
    named = page["illustrators" if kind == "image" else "readers"]
    if kind == "image" and (not named or not same_people(named, table_people(table, item["id"][-4:]))):
        problems.append("the illustrator differs between sources")
    digest = record.get("sha256", "")
    name = f"media/{digest}.{'jpg' if kind == 'image' else 'mp3'}"
    data = snap.file(name)
    if data is None or sha256(data) != digest:
        return None, problems + ["the file is not in the pinned snapshot"]
    if not receipt_fits(snap.file(f"{name}.receipt.json"), url, digest, kind):
        problems.append("no receipt ties these bytes to the item page's file")
    media_type = "image/jpeg" if kind == "image" else "audio/mpeg"
    problems += catalog_media.problems(kind, media_type, data, record.get("durationMs"))
    if problems:
        return None, problems
    ref = {"file": name, "sha256": digest, "bytes": len(data), "type": media_type, "sourceUrl": url, "block": block,
           "match": {"status": "verified", "checkedBy": reviewer["name"], "method": record["method"]}}
    right = {"license": licence["license"], "licenseUrl": licence["licenseUrl"], "people": named,
             "sourceUrl": "https://github.com/global-asp/gsn-imagebank", "licenseChecks": licence["licenseChecks"],
             "humanStatus": "reviewed", "reviewer": reviewer["name"], "changes": "none",
             "humanEvidence": [{"kind": "statement", "statement": "illustrator named in the image table",
                                "url": "https://github.com/global-asp/gsn-imagebank"}]}
    return (ref, right, named), []


def attach_media(item, page, snap, reviews):
    refused = []
    for record in (r for r in reviews["media"] if r.get("item") == item["id"]):
        found, problems = media_record(record, item, page, snap, reviews, copy.deepcopy(item["rights"]["text"]))
        if problems:
            refused.append({"id": f"{item['id']} {record.get('kind')} {record.get('block')}", "lang": item["lang"],
                            "source": SOURCE, "reasons": problems})
            continue
        ref, right, named = found
        if ref["block"] == 1:
            item["titleImage"] = ref
        else:
            item["pages"][ref["block"] - 2]["image"] = ref
        item["rights"]["image"] = right
        item["credits"]["illustrators"] = named
    return refused


def encode_item(item):
    data = (json.dumps(item, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode()
    if len(data) > MAX_BYTES:
        raise ValueError(f"{item['id']} is {len(data)} bytes")
    digest = sha256(data)
    main = item["rights"].get("text") or item["rights"]["video"]
    entry = {**{k: item[k] for k in ENTRY_COPY if k in item}, "sourceBeta": True, "connected": True, "modes": modes(item),
             "requires": [], "humanStatus": main["humanStatus"], "license": main["license"], "pages": len(item["pages"]),
             "pageStats": [page_stats(p) for p in item["pages"]],
             "file": f"items/{item['lang']}/{item['id']}.{digest[:12]}.json", "bytes": len(data), "sha256": digest}
    return entry, data


def write_item(item, out):
    entry, data = encode_item(item)
    (out / entry["file"]).parent.mkdir(parents=True, exist_ok=True)
    (out / entry["file"]).write_bytes(data)
    return entry


def languages(entries):
    counts = {lang: dict.fromkeys(MODES, 0) for lang in LANGS}
    for e in entries:
        for mode in e["modes"]:
            counts[e["lang"]][mode] += 1
    return [{"lang": lang, "counts": c, "beta": {m: n < BETA_BELOW for m, n in c.items()}} for lang, c in counts.items()]


def assemble(entries, release):
    return {"format": "polingual-catalog", "version": 1, "revision": release["revision"],
            "withdrawn": release["withdrawn"], "languages": languages(entries), "items": entries}


def pretty(value):
    return (json.dumps(value, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode()


def release_problems(release, ids):
    found, withdrawn = [], release["withdrawn"]
    if type(release["revision"]) is not int or type(release["publishedRevision"]) is not int:
        found.append("revision is not a whole number")
    elif release["revision"] <= release["publishedRevision"]:
        found.append("revision does not rise")
    if withdrawn != sorted(set(withdrawn)):
        found.append("withdrawn ids are not sorted and unique")
    if set(withdrawn) & ids:
        found.append("a withdrawn id is listed again")
    if set(release["publishedIds"]) - ids - set(withdrawn):
        found.append("a published id left without being withdrawn")
    return found


def expected_files(snap=None):
    snap, release = snap or Snapshot(), approved_json("release", RELEASE)
    ready, excluded, listen = gsb(snap, approved_json("reviews", REVIEWS))
    found = release_problems(release, {i["id"] for i in ready})
    if found:
        raise SnapshotError("; ".join(found))
    files, entries = {}, []
    for item in ready:
        entry, data = encode_item(item)
        files[entry["file"]] = data
        entries.append(entry)
        files.update({ref["file"]: snap.file(ref["file"]) for _, _, ref in media_refs(item)})
    files["catalog.json"] = pretty(assemble(entries, release))
    if len(files["catalog.json"]) > MAX_CATALOG:
        raise ValueError("catalog.json is over its size cap")
    return files, entries, excluded, listen


class Words:
    def __init__(self, lang, a):
        self.lex = st.lexicon(lang, a)
        self.plain = st.Tokenizer(st.NullLex(), lang)

    def tokens(self, text):
        return ib.tokens_for(text, self.lex) if self.lex else self.plain.tokens(text)


def same_words(pages, others):
    key = lambda t: re.sub(r"[\s\"'“”„‟’‘‚«»]", "", unicodedata.normalize("NFC", t))
    return [key(p) for p in pages] == [key(p) for p in others]


def listen_row(lang, num, page, s, audio, reasons):
    count = len(page["audio"])
    same = bool(s) and same_words(page["pages"], s["pages"])
    return {"lang": lang, "num": num, "title": page["title"], "readers": page["readers"], "pageLicence": page["licences"],
            "audioLicence": audio, "audioFiles": count, "textPages": len(page["pages"]),
            "titleTrack": bool(page["audio"]) and page["audio"][0][0] == "01" and count == len(page["pages"]) + 1,
            "textMatchesDated": same, "firstAudio": page["audio"][0][1] if page["audio"] else None, "textReasons": reasons}


def judged(snap):
    snap.check_statements()
    images = licence_table(snap.file("evidence/gsn-imagebank.md").decode("utf-8"))
    audio = licence_table(snap.file("evidence/gsn-audio.md").decode("utf-8"))
    current, dated = load_candidates(snap)
    for lang, num in sorted(set(current) | set(dated)):
        raw = snap.file(f"site/{'sv' if lang == 'sv' else 'sbc'}/{lang}/{num}.html")
        page = site_page(raw) if raw else None
        asb = asb_item(snap.file(f"open-stories/asb/{page['asb']}.html")) if page and page["asb"] else None
        s, reasons, r = check_story(lang, num, current.get((lang, num)), dated.get((lang, num)), page,
                                    images.get(num), audio.get(num), asb)
        if lang in UNLISTED:
            reasons.append("language is unlisted")
        yield lang, num, dated.get((lang, num)), page, s, reasons, r, audio.get(num)


def gsb(snap, reviews):
    ready, excluded, listen = [], [], []
    store = json.loads(snap.file(TOKENS) or b"{}")
    for lang, num, dated, page, s, reasons, r, audio in judged(snap):
        tokens = stored_tokens(store, lang, num, s) if not reasons else None
        if not reasons and tokens is None:
            reasons.append("no complete word tokens for this text")
        if page:
            listen.append(listen_row(lang, num, page, s, audio, list(reasons)))
        if reasons:
            excluded.append({"id": f"gsb-{lang}-{num}", "lang": lang, "source": SOURCE, "reasons": reasons,
                             **({"licences": r} if r else {})})
            continue
        item = book_file(lang, num, s, dated, page, r, tokens)
        excluded += attach_media(item, page, snap, reviews)
        ready.append(item)
    known = {i["id"] for i in ready}
    excluded += [{"id": str(m.get("item")), "lang": "", "source": SOURCE, "reasons": ["media review names no cleared item"]}
                 for m in reviews["media"] if m.get("item") not in known]
    return ready, excluded, listen


def tokenize(a):
    store, words = {}, {}
    for lang, num, _, _, s, reasons, *_ in judged(Snapshot()):
        if reasons:
            continue
        if lang not in words:
            words[lang] = Words(lang, a)
        store[f"gsb-{lang}-{num}"] = {"text": text_key(s["pages"]),
                                      "pages": [spans(t, words[lang].tokens(t)) for t in s["pages"]]}
    (of.SRC / TOKENS).write_bytes(pretty(store))


def sw_reasons(lang, num, s):
    if s["meta"].get("translation"):
        return ["human origin unproven: translation process not documented for this item"]
    d = of.sw_key(lang, num)
    hits = [json.loads(p.read_text())["data"] for p in sorted(d.glob("story-*.json"))] if d.exists() else []
    hits = [h for h in hits if same_people([x["name"] for x in h.get("authors", [])], people(s["meta"].get("text")))]
    if not hits:
        return ["human origin unproven: no matching story and author at StoryWeaver"]
    if not any(all(h.get(k) is False for k in SW_FLAGS) and (h.get("originalStory") or {}).get("id") == h.get("id")
               for h in hits):
        return ["human origin unproven: StoryWeaver does not mark it as an original"]
    return ["item licence unverified: the StoryWeaver book reader needs a sign-in"]


def storyweaver():
    out = []
    for repo in ("pb-source", "global-pb"):
        for lang, num, name in of.story_files(repo, "HEAD"):
            s = story(of.git(repo, "show", f"HEAD:{name}"))
            reasons = ["source bytes are not UTF-8"] if s is None else text_problems(s["title"], s["pages"])
            if s:
                if s["meta"].get("license") != "[CC-BY]":
                    reasons.append("no CC BY tag")
                reasons += sw_reasons(lang, num, s)
            if lang in UNLISTED:
                reasons.append("language is unlisted")
            out.append({"id": f"storyweaver-{repo}-{lang}-{num}", "lang": lang, "source": "storyweaver", "reasons": reasons})
    return out


def african_storybook():
    out = []
    for r in st.parse_asb_catalog():
        if r["language"] not in st.ASB_LANGS or r["approved"] != "1":
            continue
        path, reasons = st.CACHE / "asb" / f"{int(r['id'])}.html", []
        raw = path.read_bytes() if path.exists() else None
        if raw is None:
            reasons.append("source page not fetched")
        elif mojibake.decode(raw) is None:
            reasons.append("source bytes are not UTF-8")
        else:
            pages, roles, copy = st.asb_page_html(path)
            reasons += text_problems(r["title"] or "", [p["text"] for p in pages])
            if st.asb_licence(copy) is None:
                reasons.append("licence not CC BY or CC0")
            translated = any(people(v) for v in roles.get("translation", []))
            reasons.append("human origin unproven: translation process does not rule out machine translation" if translated
                           else "human origin unproven: original status and text date not established")
        out.append({"id": f"asb-{r['id']}", "lang": st.ASB_LANGS[r["language"]], "source": "african-storybook",
                    "reasons": reasons})
    return out


def news():
    out = []
    for path in sorted(LEGACY["news"].glob("*.json")):
        bundle = json.loads(path.read_text(encoding="utf-8"))
        texts = defaultdict(list)
        for i in bundle["items"]:
            texts[i["id"].rsplit(":", 1)[0]].append(i["text"])
        for b in bundle["books"]:
            reason = ("human origin unproven: the Global Voices AI policy does not verify each article"
                      if b["source"] == "global-voices" else
                      "human origin unproven: no writing or translation record for this VOA article")
            reasons = [f"corrupt text: {p}" for p in mojibake.found("\n".join([b["title"], *texts[b["id"]]]))]
            out.append({"id": b["id"], "lang": b["lang"], "source": b["source"],
                        "reasons": reasons + [reason, "rights not rechecked at source"]})
    return out


def media_refs(item):
    refs = [("image", 1, item.get("titleImage")), ("audio", 1, item.get("titleAudio"))]
    for p in item["pages"]:
        refs += [(kind, p["n"] + 1, p.get(kind)) for kind in ("image", "audio")]
    refs.append(("video", None, item.get("video")))
    return [r for r in refs if r[2]]


def media_problems(item, out):
    found, seen, root = [], set(), out.resolve()
    for kind, block, ref in media_refs(item):
        if kind not in item["rights"]:
            found.append(f"{kind} has no rights record")
        if block is not None and item["source"] == SOURCE and ref["block"] != block:
            found.append(f"{kind} belongs to another page")
        if ref["sourceUrl"] in seen or ref["file"] in seen:
            found.append(f"{kind} file is reused on another page")
        seen |= {ref["sourceUrl"], ref["file"]}
        path = (root / ref["file"]).resolve()
        if root not in path.parents or not path.is_file():
            found.append(f"{kind} file is missing")
            continue
        data = path.read_bytes()
        found += catalog_media.problems(kind, ref["type"], data, ref.get("durationMs"))
        if kind != "image" and item["rights"].get(kind, {}).get("humanStatus") != "reviewed":
            found.append(f"{kind} is not reviewed")
        if len(data) != ref["bytes"] or hashlib.sha256(data).hexdigest() != ref["sha256"]:
            found.append(f"{kind} size or hash")
    if any(k == "audio" for k, _, _ in media_refs(item)):
        if item.get("spokenLanguage") != item["lang"]:
            found.append("spoken language differs from item language")
        if not item["credits"]["narrators"]:
            found.append("audio has no narrator credit")
    if any(k == "image" for k, _, _ in media_refs(item)) and not item["credits"]["illustrators"]:
        found.append("image has no illustrator credit")
    return found


def language_problems(item):
    found, rights_ = [], item["rights"]
    for p in item["pages"]:
        for lang in p.get("translations", {}):
            if lang == item["lang"] or lang not in rights_.get("translations", {}):
                found.append(f"translation {lang} has no rights record")
    tracks = item.get("captions", [])
    if sorted({t["lang"] for t in tracks}) != sorted(item["captionLanguages"]):
        found.append("caption languages differ from tracks")
    if len({t["id"] for t in tracks}) != len(tracks):
        found.append("duplicate caption track")
    for t in tracks:
        if t["id"] not in rights_.get("captions", {}):
            found.append(f"captions {t['id']} have no rights record")
        if (t["role"] == "spoken") != (t["lang"] == item.get("spokenLanguage")):
            found.append(f"captions {t['id']} role does not fit the spoken language")
        end = 0
        for c in t["cues"]:
            if not end <= c["startMs"] < c["endMs"]:
                found.append(f"captions {t['id']} cue order")
            end = c["endMs"]
            found += span_problems(f"captions {t['id']}", c["text"], c["tokens"])
        if "video" in item and end > item["video"]["durationMs"]:
            found.append(f"captions {t['id']} run past the video")
    if "video" in item:
        if item.get("spokenLanguage") != item["lang"]:
            found.append("spoken language differs from item language")
        if not any(t["role"] == "spoken" for t in tracks):
            found.append("video has no captions in its spoken language")
    return found


def item_problems(item, out):
    found = []
    if item["source"] == SOURCE and item["lang"] == "en":
        found.append(NO_ORIGINAL)
    if item["rights"].get("translations") or any(p.get("translations") for p in item["pages"]):
        found.append(NO_TRANSLATION)
    if [p["n"] for p in item["pages"]] != list(range(1, len(item["pages"]) + 1)):
        found.append("page order")
    texts = [p["text"] for p in item["pages"]] + [t for p in item["pages"] for t in p.get("translations", {}).values()]
    texts += [c["text"] for t in item.get("captions", []) for c in t["cues"]]
    found += text_problems(item["title"], texts)
    for p in item["pages"]:
        found += span_problems(f"page {p['n']}", p["text"], p["tokens"])
    return found + language_problems(item) + media_problems(item, out)


def strict(schema):
    if isinstance(schema, list):
        return [strict(x) for x in schema]
    if not isinstance(schema, dict):
        return schema
    out = {k: strict(v) for k, v in schema.items()}
    if out.get("type") == "object" and "properties" in out:
        out.setdefault("additionalProperties", False)
    return out


def contract_problems(out):
    import jsonschema
    schema = strict(read_json(SCHEMA))
    catalog = read_json(out / "catalog.json")
    try:
        jsonschema.validate(catalog, schema)
    except jsonschema.ValidationError as e:
        return [f"catalog schema: {e.message[:200]}"]
    ids = [e["id"] for e in catalog["items"]]
    problems = ["duplicate id"] if len(ids) != len(set(ids)) else []
    if set(ids) & set(catalog["withdrawn"]):
        problems.append("a withdrawn id is listed")
    if catalog["languages"] != languages(catalog["items"]):
        problems.append("language table differs from items")
    for e in catalog["items"]:
        path = out / e["file"]
        if not path.is_file():
            problems.append(f"{e['id']}: file is missing")
            continue
        data = path.read_bytes()
        item = json.loads(data)
        try:
            jsonschema.validate(item, {"$ref": "#/$defs/item", "$defs": schema["$defs"]})
        except jsonschema.ValidationError as err:
            problems.append(f"{e['id']}: item schema: {err.message[:200]}")
            continue
        if encode_item(item) != (e, data):
            problems.append(f"{e['id']}: catalog differs from file")
        problems += [f"{e['id']}: {p}" for p in item_problems(item, out)]
    return problems


def derived_problems(out, snap=None):
    try:
        files = expected_files(snap)[0]
    except (SnapshotError, ValueError, KeyError, OSError, subprocess.CalledProcessError) as e:
        return [f"sources: {type(e).__name__}: {str(e)[:200]}"]
    present = {str(p.relative_to(out)) for p in out.rglob("*") if p.is_symlink() or not p.is_dir()}
    found = [f"{n}: not derived from the pinned sources" for n in sorted(present - set(files))]
    for name, data in sorted(files.items()):
        path = out / name
        if path.is_symlink() or not path.is_file() or path.read_bytes() != data:
            found.append(f"{name}: differs from the pinned sources")
    return found


def verify(out):
    return derived_problems(out) + contract_problems(out)


def summary(entries, excluded):
    by = defaultdict(lambda: {"cleared": 0, "excluded": 0, "firstReason": Counter()})
    for lang in LANGS:
        by[lang]
    for e in entries:
        by[e["lang"]]["cleared"] += 1
    for e in excluded:
        row = by["zh-Hans" if e["lang"] == "zh" else e["lang"]]
        row["excluded"] += 1
        row["firstReason"][f"{e['source']}: {e['reasons'][0]}"] += 1
    return {k: {**v, "firstReason": dict(v["firstReason"].most_common())} for k, v in sorted(by.items())}


def build():
    st.CACHE = of.SRC / "open-stories"
    if OUT.resolve() in [p.resolve() for p in LEGACY.values()]:
        sys.exit("open_catalog: output folder is an input cache")
    st.check_bundles_dir(OUT)
    files, entries, excluded, listen = expected_files()
    excluded += storyweaver() + african_storybook() + news()
    for old in ("items", "media"):
        shutil.rmtree(OUT / old, ignore_errors=True)
    for name, data in files.items():
        (OUT / name).parent.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_bytes(data)
    REPORTS.mkdir(parents=True, exist_ok=True)
    dump = lambda name, value: (REPORTS / name).write_bytes(pretty(value))
    dump("excluded.json", excluded)
    dump("summary.json", summary(entries, excluded))
    dump("listen-candidates.json", listen)
    found = verify(OUT)
    if found:
        (OUT / "catalog.json").unlink()
        sys.exit(f"open_catalog: {len(found)} problems, first: {found[:5]}")
    print(json.dumps({"cleared": len(entries), "excluded": len(excluded)}))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["tokenize", "pin", "build", "verify"])
    ap.add_argument("--packs")
    ap.add_argument("--index")
    ap.add_argument("--scratch", type=Path, default=of.SRC / "scratch")
    a = ap.parse_args(argv)
    if a.cmd == "verify":
        found = verify(OUT)
        print(found or "ok")
        sys.exit(bool(found))
    if a.cmd == "pin":
        data = pretty(make_pins())
        PINS.write_bytes(data)
        print(f"pins sha256 {sha256(data)}: a reviewer must copy it into catalog_approved.py by hand")
        return
    if a.cmd == "build":
        build()
        return
    a.packs = ib.env_path(a.packs, "POLINGUAL_PACKS_DIR")
    a.index = ib.env_path(a.index, "PHOTONS_INDEX")
    a.scratch.mkdir(parents=True, exist_ok=True)
    tokenize(a)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import input_bundle as ib
import input_provenance as prov
import mojibake
import open_catalog_fetch as of
import open_stories as st

OUT = Path(os.environ.get("POLINGUAL_CATALOG_DIR", Path.home() / ".cache/polingual-catalog-v1"))
LEGACY = {"stories": Path.home() / ".cache/polingual-open-stories", "news": Path.home() / ".cache/polingual-open-news"}
SCHEMA = Path(__file__).resolve().parent.parent / "src/lib/input/catalog.schema.json"
MAX_BYTES = 4_000_000
UNLISTED = frozenset({"pa"})
SOURCE = "global-storybooks"
LEVELS = {1: "A1", 2: "A1", 3: "A2", 4: "B1", 5: "B1"}
CC = re.compile(r"creativecommons\.org/licenses/(by(?:-[a-z]+)*)/(\d\.\d)")
TABLE_ROW = re.compile(r"^\[?(\d{4})\b.*$", re.M)
PROCESS_EVIDENCE = {
    "statement": "each translation individually completed by a human translator; no machine translation",
    "url": "https://github.com/global-asp/guidelines-process/blob/52d214ca145b06295a4597e2fbeb98d6c06e4c83/README.md",
    "date": of.ATTESTED_UNTIL,
}
SITE_EVIDENCE = {"statement": "no machine translation; translated individually by human translators, then proofread",
                 "url": "https://www.storybookscanada.ca/about/faq/"}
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
    meta, pages = {}, []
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
    cjk = meta.get("language") in ("zh", "ja")
    pages = [("" if cjk else " ").join(lines) for lines in pages]
    return {"title": title, "pages": pages, "meta": meta}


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
    audio = re.findall(r'<audio id="audio(\d+)"[^>]*src="([^"]+)"', body)
    return {**{r: people(plain(pick(r))) for r in ("authors", "illustrators", "translators", "readers")},
            "level": int(level[1]) if level else None, "asb": origin[1] if origin else None, "licences": licences,
            "pages": pages, "title": plain(title[1]) if title else "", "audio": audio}


def licence_table(text):
    out = {}
    for m in TABLE_ROW.finditer(text):
        found = CC.search(m[0])
        if found:
            out[m[1]] = f"{found[1].upper()} {found[2]}"
    return out


def asb_item(raw_path):
    if not raw_path.exists() or mojibake.decode(raw_path.read_bytes()) is None:
        return None
    _, roles, copy = st.asb_page_html(raw_path)
    lic = st.asb_licence(copy)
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


def utf16(text):
    return len(text.encode("utf-16-le")) // 2


def spans(text, tokens):
    out, pos = [], 0
    for t in tokens:
        at = text.index(t["surface"], pos)
        end = at + len(t["surface"])
        out.append({"start": utf16(text[:at]), "end": utf16(text[:end]), "lemma": t["lemma"],
                    **({"unmapped": True} if t.get("unmapped") else {})})
        pos = end
    return out


def load_candidates():
    found, current = {}, {}
    for repo in ("global-asp", "sbc-source"):
        cut = of.commit_at(repo, of.ATTESTED_UNTIL)
        for lang, num, name in of.story_files(repo, "HEAD"):
            current[(lang, num)] = {"repo": repo, "name": name, "raw": of.git(repo, "show", f"HEAD:{name}")}
        for lang, num, name in of.story_files(repo, cut):
            found[(lang, num)] = {"repo": repo, "name": name, "commit": cut, "raw": of.git(repo, "show", f"{cut}:{name}")}
    return current, found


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
    reasons += text_problems(s["title"], s["pages"])
    if lang == "zh" and han_script(s["title"] + "".join(s["pages"])) != "Hans":
        reasons.append("script not proven Simplified")
    if page is None:
        return s, reasons + ["no item page to check credits and licence"], None
    authors, translators = people(s["meta"].get("text")), people(s["meta"].get("translation"))
    if not authors or (lang != "en" and not translators):
        reasons.append("human origin unproven: author or translator missing")
    if not same_people(authors, page["authors"]) or not same_people(translators, page["translators"]):
        reasons.append("author or translator differs between source text and item page")
    if any(st.MACHINE.search(n) for n in translators):
        reasons.append("machine translation")
    if asb and not same_people(page["authors"], asb["authors"]):
        reasons.append("author differs from the African Storybook original")
    if lang == "en" and asb and asb["translators"] and not same_people(asb["translators"], translators):
        reasons.append("English text has a translator credit at African Storybook only")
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
            "licenseChecks": {k: r[k] for k in ("page", "image", "audio", "original")}, "humanStatus": "verified",
            "humanEvidence": [{"statement": "this text existed by this date",
                               "url": f'https://github.com/global-asp/{dated["repo"]}/blob/{dated["commit"]}/{quote(dated["name"])}',
                               "date": of.ATTESTED_UNTIL}, PROCESS_EVIDENCE, SITE_EVIDENCE]}


def book_file(lang, num, s, dated, page, r, tokenizer):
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
        "pages": [{"n": n, "text": text, "tokens": spans(text, tokenizer.tokens(text))}
                  for n, text in enumerate(s["pages"], 1)],
    }


def add_english(items):
    english = {i["id"].rsplit("-", 1)[1]: i for i in items if i["lang"] == "en"}
    for item in items:
        en = english.get(item["id"].rsplit("-", 1)[1])
        if item["lang"] == "en" or not en:
            continue
        if not st.plausible([p["text"] for p in item["pages"]], [p["text"] for p in en["pages"]]):
            continue
        item["rights"]["translations"] = {"en": en["rights"]["text"]}
        item["credits"]["line"] += f' English text: {en["credits"]["line"]}'
        for page, source in zip(item["pages"], en["pages"]):
            page["translations"] = {"en": source["text"]}


def modes(item):
    out = ["read"] if item["pages"] else []
    if item["pages"] and all("audio" in p for p in item["pages"]):
        out.append("listen")
    return out + (["watch"] if "video" in item else [])


def write_item(item, out):
    data = (json.dumps(item, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode()
    if len(data) > MAX_BYTES:
        raise ValueError(f"{item['id']} is {len(data)} bytes")
    digest = hashlib.sha256(data).hexdigest()
    name = f"items/{item['lang']}/{item['id']}.{digest[:12]}.json"
    (out / name).parent.mkdir(parents=True, exist_ok=True)
    (out / name).write_bytes(data)
    main = item["rights"].get("text") or item["rights"]["video"]
    return {**{k: item[k] for k in ENTRY_COPY if k in item}, "sourceBeta": True, "connected": True, "modes": modes(item),
            "humanStatus": "verified", "license": main["license"], "pages": len(item["pages"]), "file": name,
            "bytes": len(data), "sha256": digest}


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


def gsb(a):
    images = licence_table((of.SRC / "evidence/gsn-imagebank.md").read_text(encoding="utf-8"))
    audio = licence_table((of.SRC / "evidence/gsn-audio.md").read_text(encoding="utf-8"))
    current, dated = load_candidates()
    ready, excluded, listen = [], [], []
    tokenizers = {}
    for lang, num in sorted(set(current) | set(dated)):
        path = of.site_path("sv" if lang == "sv" else "sbc", lang, num)
        page = site_page(path.read_bytes()) if path.exists() else None
        asb = asb_item(st.CACHE / "asb" / f"{page['asb']}.html") if page and page["asb"] else None
        s, reasons, r = check_story(lang, num, current.get((lang, num)), dated.get((lang, num)), page,
                                    images.get(num), audio.get(num), asb)
        if page:
            listen.append(listen_row(lang, num, page, s, audio.get(num), list(reasons)))
        if lang in UNLISTED:
            reasons.append("language is unlisted")
        if reasons:
            excluded.append({"id": f"gsb-{lang}-{num}", "lang": lang, "source": SOURCE, "reasons": reasons,
                             **({"licences": r} if r else {})})
            continue
        if lang not in tokenizers:
            tokenizers[lang] = Words(lang, a)
        ready.append(book_file(lang, num, s, dated[(lang, num)], page, r, tokenizers[lang]))
    add_english(ready)
    return ready, excluded, listen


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


def span_problems(where, text, tokens):
    end = 0
    for t in tokens:
        if not end <= t["start"] < t["end"] <= utf16(text):
            return [f"{where}: token span"]
        end = t["end"]
    return []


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
    if [p["n"] for p in item["pages"]] != list(range(1, len(item["pages"]) + 1)):
        found.append("page order")
    texts = [p["text"] for p in item["pages"]] + [t for p in item["pages"] for t in p.get("translations", {}).values()]
    texts += [c["text"] for t in item.get("captions", []) for c in t["cues"]]
    found += text_problems(item["title"], texts)
    for p in item["pages"]:
        found += span_problems(f"page {p['n']}", p["text"], p["tokens"])
    return found + language_problems(item) + media_problems(item, out)


def verify(out):
    import jsonschema
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    catalog = json.loads((out / "catalog.json").read_text(encoding="utf-8"))
    jsonschema.validate(catalog, schema)
    ids = [e["id"] for e in catalog["items"]]
    problems = ["duplicate id"] if len(ids) != len(set(ids)) else []
    for e in catalog["items"]:
        data = (out / e["file"]).read_bytes()
        item = json.loads(data)
        jsonschema.validate(item, {"$ref": "#/$defs/item", "$defs": schema["$defs"]})
        if len(data) != e["bytes"] or len(data) > MAX_BYTES or hashlib.sha256(data).hexdigest() != e["sha256"]:
            problems.append(f"{e['id']}: size or hash")
        if any(item.get(k) != e.get(k) for k in ENTRY_COPY) or (len(item["pages"]), modes(item)) != (e["pages"], e["modes"]) \
                or (item["rights"].get("text") or item["rights"].get("video"))["license"] != e["license"]:
            problems.append(f"{e['id']}: catalog differs from file")
        problems += [f"{e['id']}: {p}" for p in item_problems(item, out)]
    return problems


def summary(entries, excluded):
    by = defaultdict(lambda: {"cleared": 0, "excluded": 0, "firstReason": Counter()})
    for e in entries:
        by[e["lang"]]["cleared"] += 1
    for e in excluded:
        row = by["zh-Hans" if e["lang"] == "zh" else e["lang"]]
        row["excluded"] += 1
        row["firstReason"][f"{e['source']}: {e['reasons'][0]}"] += 1
    return {k: {**v, "firstReason": dict(v["firstReason"].most_common())} for k, v in sorted(by.items())}


def build(a):
    st.CACHE = of.SRC / "open-stories"
    if OUT.resolve() in [p.resolve() for p in LEGACY.values()]:
        sys.exit("open_catalog: output folder is an input cache")
    st.check_bundles_dir(OUT)
    ready, excluded, listen = gsb(a)
    excluded += storyweaver() + african_storybook() + news()
    shutil.rmtree(OUT / "items", ignore_errors=True)
    OUT.mkdir(parents=True, exist_ok=True)
    entries = [write_item(i, OUT) for i in ready]
    dump = lambda name, value: (OUT / name).write_text(
        json.dumps(value, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    dump("catalog.json", {"format": "polingual-catalog", "version": 1, "items": entries})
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
    ap.add_argument("cmd", choices=["build", "verify"])
    ap.add_argument("--packs")
    ap.add_argument("--index")
    ap.add_argument("--scratch", type=Path, default=of.SRC / "scratch")
    a = ap.parse_args(argv)
    if a.cmd == "verify":
        found = verify(OUT)
        print(found or "ok")
        sys.exit(bool(found))
    a.packs = ib.env_path(a.packs, "POLINGUAL_PACKS_DIR")
    a.index = ib.env_path(a.index, "PHOTONS_INDEX")
    a.scratch.mkdir(parents=True, exist_ok=True)
    build(a)


if __name__ == "__main__":
    main()

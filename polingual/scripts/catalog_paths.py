#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[2] / "scripts/photon"))
import catalog_feasibility as cf
import frequency_ranks
import input_segment
import open_catalog as oc

APP = oc.ib.ROOT / "learning/app"
PHOTONS = oc.HERE.parent / "data/photons.json.gz"
TARGETS = (0.90, 0.95)
PER_LESSON = (5, 10)
SHOWN = (500, 1000, 2000)
DIRECT = ("zh", "ko")
SAMPLED = ("ar", "ko", "zh-Hans")
MARK = "\n## Story Path\n"
REVIEWED_MEANING = ("meaning", "source", "sourceUrl", "license", "reviewer")
GAP_KINDS = ("known once the list is corrected", "unmapped, spelling is in the top N", "unmapped, other", "beyond the top N")


def normal(lang, word):
    return cf.fold(input_segment.lookup_key(lang)(word))


def merged_ranks(lang, table, shipped, own=None):
    found, lemma_of = {}, {}

    def add(word, lemma, rank, derived):
        key = normal(lang, word)
        if not rank or derived or not any(c.isalpha() for c in key):
            return
        lemma = normal(lang, lemma)
        if key not in found or (rank, lemma != key) < (found[key], lemma_of[key] != key):
            found[key], lemma_of[key] = rank, lemma

    for line in table.splitlines()[1:]:
        folded, surface, lemma, lemma_rank, derived = line.split("\t")
        add(folded, lemma or folded, int(lemma_rank or surface or 0), derived == "1")
    for row in shipped:
        if row[1] == lang:
            add(row[2], frequency_ranks.lemma_of(row[3] or "") or row[2], row[7], row[8])
    own = {normal(lang, w): r for w, r in sorted((own or {}).items(), key=lambda p: -p[1])}
    for key in [k for k, lemma in lemma_of.items() if lemma not in found]:
        if key in own:
            found[key], lemma_of[key] = own[key], key
        else:
            del found[key], lemma_of[key]
    head = {k: lemma if lemma in found else k for k, lemma in lemma_of.items()}
    heads = sorted({h for h in head.values() if head[h] == h}, key=lambda w: (found[w], w))
    return found, heads, head


def direct_ranks(pairs):
    found = {w: r for w, r in frequency_ranks.ranks_from_counts(pairs).items() if any(c.isalpha() for c in w)}
    return found, sorted(found, key=lambda w: (found[w], w)), {}


def surface_pairs(lang, row):
    import wordfreq
    size = row["source"].split()[-1]
    path = Path(str(wordfreq.available_languages(size)[lang]))
    if hashlib.sha256(path.read_bytes()).hexdigest() != row["source_sha256"]:
        sys.exit(f"catalog_paths: {lang} wordfreq list differs from the tracked manifest")
    return wordfreq.get_frequency_dict(lang, size).items()


def resolve(lang, word, found, head):
    key = normal(lang, word)
    if lang == "ko" and key not in found and key.endswith("다") and key[:-1] in found:
        return key[:-1]
    for _ in range(3):
        if head.get(key, key) == key:
            break
        key = head[key]
    return key


def surface(page, token):
    return page["text"].encode("utf-16-le")[token["start"] * 2:token["end"] * 2].decode("utf-16-le")


def corrected(lang, page, found, head):
    out = []
    for t in page["tokens"]:
        text = surface(page, t)
        word = text if lang == "zh" else t["lemma"]
        out.append(("unmapped", cf.fold(t["lemma"])) if t.get("unmapped") else ("word", resolve(lang, word, found, head)))
    return out


def cards(lang):
    out = []
    for atom in oc.read_json(APP / "corpus/lang-core.json")["atoms"]:
        word = (atom["forms"].get(lang) or {}).get("word")
        if word:
            out.append({"word": word, "meaning": atom["gloss"]})
    path = APP / f"polingual/top1000/{lang}.json"
    return out + (oc.read_json(path) if path.exists() else [])


def meaning_cleared(card):
    return all(isinstance(card.get(k), str) and card[k].strip() for k in REVIEWED_MEANING)


def card_sets(lang, key):
    every = cards(lang)
    return ({key(c["word"]) for c in every if str(c.get("meaning") or "").strip()},
            {key(c["word"]) for c in every if meaning_cleared(c)})


def words_needed(tokens, known, target, teachable=None, page_order=False):
    have = sum(t[0] == "word" and t[1] in known for t in tokens)
    counts = Counter(t[1] for t in tokens if t[0] == "word" and t[1] not in known)
    order = list(counts) if page_order else sorted(counts, key=lambda w: (-counts[w], w))
    chosen = []
    if not tokens:
        return None
    for word in [None, *(w for w in order if teachable is None or w in teachable)]:
        if word is not None:
            have += counts[word]
            chosen.append(word)
        if have / len(tokens) >= target:
            return chosen
    return None


def lessons(count, per):
    return None if count is None else 0 if count == 0 else math.ceil(count / per) + 1


def median(values):
    found = cf.percentile([math.inf if v is None else v for v in values], 50) if values else math.inf
    return None if found == math.inf else found


def measure(tokens, known, with_card, cleared):
    row = {"tokens": len(tokens), "raw": cf.raw_coverage(tokens, lambda t: float(t[0] == "word" and t[1] in known))}
    for target in TARGETS:
        need = words_needed(tokens, known, target)
        ordered = words_needed(tokens, known, target, page_order=True)
        size = lambda words: None if words is None else len(words)
        row[f"{target:.2f}"] = {
            "words": size(need), "inPageOrder": size(ordered),
            "haveCard": None if need is None else sum(w in with_card for w in need),
            "haveClearedMeaning": None if need is None else sum(w in cleared for w in need),
            "onlyCards": size(words_needed(tokens, known, target, with_card)),
            "onlyClearedMeanings": size(words_needed(tokens, known, target, cleared)),
            "lessonsLowerBound": {str(per): lessons(size(need), per) for per in PER_LESSON}}
    return row


def spans(pages):
    for start in range(len(pages)):
        tokens = []
        for end in range(start, len(pages)):
            tokens = tokens + pages[end]
            if len(tokens) > cf.MAX_TOKENS:
                break
            if len(tokens) >= cf.MIN_TOKENS:
                yield start + 1, end + 1, tokens


def gap(lang, stories, before, after, known_before, known_after, top):
    counts, samples = Counter(), defaultdict(Counter)
    for pages, old, new in zip(stories, before, after):
        for page, a, b in zip(pages, old, new):
            for token, x, y in zip(page["tokens"], a, b):
                if x[0] == "word" and x[1] in known_before:
                    if y[0] != "word" or y[1] not in known_after:
                        counts["no longer known"] += 1
                    continue
                text = surface(page, token)
                if y[0] == "word" and y[1] in known_after:
                    kind = GAP_KINDS[0]
                elif y[0] == "unmapped":
                    kind = GAP_KINDS[1] if cf.fold(text) in top or normal(lang, text) in top else GAP_KINDS[2]
                else:
                    kind = GAP_KINDS[3]
                counts[kind] += 1
                samples[kind][f"{text} ({token['lemma']})" if x[0] == "word" else text] += 1
    return counts, {k: v.most_common(10) for k, v in samples.items()}


def language(lang, entries, out, manifest, shipped):
    pack = "zh" if lang == "zh-Hans" else lang
    row = manifest["languages"][pack]
    raw = gzip.decompress((cf.RANKS / f"{pack}.tsv.gz").read_bytes()).decode("utf-8")
    ranks, heads = cf.load_ranks(pack, manifest)
    pairs = surface_pairs(pack, row)
    surface_rank, order, _ = direct_ranks(pairs)
    found, fixed, head = direct_ranks(pairs) if pack in DIRECT else merged_ranks(pack, raw, shipped, surface_rank)
    stories = [oc.read_json(out / e["file"])["pages"] for e in entries]
    models = {
        "original": ([[cf.keys(p) for p in s] for s in stories], ranks, heads, cf.fold),
        "corrected": ([[corrected(pack, p, found, head) for p in s] for s in stories], found, fixed,
                      lambda w: resolve(pack, w, found, head))}
    result = {"gate": {}, "stories": [], "runs": [], "gap": {}, "samples": {}}
    for model, (tokens, model_ranks, words, key) in models.items():
        with_card, cleared = card_sets(pack, key)
        result["gate"][model] = {n: cf.simulate(tokens, model_ranks, words, n) for n in cf.SIZES}
        for n in cf.SIZES:
            known = set(words[:n])
            for entry, pages in zip(entries, tokens):
                base = {"id": entry["id"], "lang": lang, "model": model, "known": n}
                result["stories"].append({**base, **measure([t for p in pages for t in p], known, with_card, cleared)})
                for first, last, run in spans(pages):
                    result["runs"].append({**base, "pages": [first, last], **measure(run, known, with_card, cleared)})
    for n in cf.SIZES:
        counts, samples = gap(pack, stories, models["original"][0], models["corrected"][0], set(heads[:n]),
                              set(fixed[:n]), set(order[:n]))
        result["gap"][n] = dict(counts)
        if n == 1000:
            result["samples"] = samples
    return result


def collect(out):
    found = oc.verify(out)
    if found:
        sys.exit(f"catalog_paths: catalog fails verify: {found[:3]}")
    manifest, shipped = oc.read_json(cf.MANIFEST), json.loads(gzip.decompress(PHOTONS.read_bytes()))
    by = defaultdict(list)
    for entry in oc.read_json(out / "catalog.json")["items"]:
        by[entry["lang"]].append(entry)
    return {lang: language(lang, entries, out, manifest, shipped) for lang, entries in sorted(by.items())}


def show(value):
    return "not reachable" if value is None else str(value)


def summary_row(rows, target):
    cells = [r[f"{target:.2f}"] for r in rows]
    need = [c["words"] for c in cells]
    reached = [c for c in cells if c["words"] is not None]
    total = sum(c["words"] for c in reached)
    return (f"{show(median(need))} | {show(median([c['inPageOrder'] for c in cells]))} | {len(reached)}/{len(cells)} | "
            f"{sum(c['haveCard'] for c in reached)}/{total} | {sum(c['haveClearedMeaning'] for c in reached)}/{total} | "
            f"{sum(c['onlyCards'] is not None for c in cells)} | {sum(c['onlyClearedMeanings'] is not None for c in cells)} | "
            + " | ".join(show(median([c["lessonsLowerBound"][str(p)] for c in cells])) for p in PER_LESSON))


COLUMNS = ("Median words | Median words in page order | Reachable | Needed words with a card | Needed words with a cleared "
           "meaning | Reachable with existing cards | Reachable with cleared meanings | Median lessons at 5 words, lower bound | "
           "Median lessons at 10 words, lower bound |")


def report(results, data, digest):
    stories = [r for v in results.values() for r in v["stories"]]
    runs = [r for v in results.values() for r in v["runs"]]
    pick = lambda rows, **kw: [r for r in rows if all(r[k] == v for k, v in kw.items())]
    total = lambda model, n, key: sum(v["gate"][model][n][key] for v in results.values())
    count = len({r["id"] for r in stories})
    lines = [f"Catalog: {count} items in {len(results)} languages, sha256 `{digest}`.", "", "Measurement only. It tests no learning and approves no design. Thresholds are unchanged. "
             f"Every story and run is in `{data}`.", "",
             "Original means the word list and matching used above. Corrected means the fixed list described under "
             "Matching Check. Unmapped words stay unknown in both.", "", "### Gate With the Corrected List", "",
             "| Known words | Items at 0.90, original | Corrected | Items with a unit, original | Corrected | Start pages with a unit, original | Corrected |",
             "|---:|---:|---:|---:|---:|---:|---:|"]
    for n in cf.SIZES:
        cells = [total(m, n, k) for k in ("itemsMatched", "itemsWithUnit", "units") for m in ("original", "corrected")]
        lines.append(f"| {n} | " + " | ".join(map(str, cells)) + " |")
    for title, rows, note in (
            ("Whole Stories", stories, f"Each of the {count} stories counts once."),
            ("Page Runs", runs, "Every run of whole pages with 40 to 120 tokens counts. Runs overlap, so long stories count more.")):
        lines += ["", f"### {title}", note, "", "| Words known | List | Target | " + COLUMNS,
                  "|---:|---|---:|" + "---:|" * 9]
        for n in cf.SIZES:
            for model in ("original", "corrected"):
                for target in TARGETS:
                    lines.append(f"| {n} | {model} | {target:.2f} | {summary_row(pick(rows, known=n, model=model), target)} |")
    lines += ["", "### Whole Stories by Language, Corrected List", "", "| Language | Words known | Target | " + COLUMNS,
              "|---|---:|---:|" + "---:|" * 9]
    for lang in results:
        for n in SHOWN:
            for target in TARGETS:
                rows = pick(stories, lang=lang, known=n, model="corrected")
                lines.append(f"| {lang} | {n} | {target:.2f} | {summary_row(rows, target)} |")
    lines += ["", "### Matching Check",
              "Share of the tokens that the original run counted as unknown. The first two columns are matching or mapping "
              "losses. The second is an upper limit, because a frequent spelling can be a name or a different word. Wrong "
              "lemmas inside the other columns are not counted.", "",
              "| Language | Words known | Unknown tokens | Fixed by the list | Unmapped, frequent spelling | Unmapped, other | Beyond the top N | Known before, unknown after |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    every = {n: dict(sum((Counter(v["gap"][n]) for v in results.values()), Counter())) for n in cf.SIZES}
    for lang, v in [("all", {"gap": every}), *results.items()]:
        for n in SHOWN:
            g = v["gap"][n]
            unknown = sum(g.get(k, 0) for k in GAP_KINDS)
            lines.append(f"| {lang} | {n} | {unknown} | "
                         + " | ".join(f"{g.get(k, 0)} ({100 * g.get(k, 0) / max(1, unknown):.0f}%)" for k in GAP_KINDS)
                         + f" | {g.get('no longer known', 0)} |")
    lines += ["", "Samples at 1,000 words, most frequent first, as text (lemma) and count:"]
    for lang in SAMPLED:
        for kind in GAP_KINDS:
            found = results[lang]["samples"].get(kind, []) if lang in results else []
            lines.append(f"- {lang}, {kind}: " + (", ".join(f"{w} {c}" for w, c in found) or "none"))
    lines += ["", "What the check found:",
              "- All table languages: the `_intake` tables hold pack words and leave out words shipped in the tracked "
              "`photons.json.gz`, such as German wir and Arabic هذا. The original list missed them. The corrected list "
              "joins both sources.",
              "- A joined list can push a word just past N, so some words known before become unknown. Some base-deck "
              "forms, such as German eine and einen, carry their group's rank and take places in N. This makes the "
              "corrected result lower. The list was not changed again for this.",
              "- The first corrected draft gave words with a bad lemma their group's rank. German lost 970 known tokens "
              "at 500 words. The fix makes the code follow the rule set before the run: those words use their own "
              "wordfreq rank. It was made after the draft results were seen and it raises the German results, so it is a "
              "disclosed bug fix and the corrected run is not blind. The draft was not kept, so its effect cannot be "
              "audited. A test covers the fix.",
              "- Chinese: lemmas are in Traditional characters and the wordfreq list is in Simplified. The corrected run "
              "matches the Simplified story text to wordfreq. Words split differently from wordfreq can still miss.",
              "- Korean: wordfreq counts word parts, and lemmas are dictionary forms. The corrected run also tries a verb "
              "without its final 다. N counts parts such as endings, so it is not a count of dictionary words. A short "
              "stem can match a different part, which raises the result. Particles such as 를 and 에서 have no mapping.",
              "- Arabic: lemmas and table words lose their vowel marks before matching. Common verb forms such as كانت have "
              "no mapping. Some lemmas are wrong: the name سكيما maps to كيما, and يمكن maps to يم.",
              "- Wordfreq source files match the sha256 values in the tracked manifest. `photons.json.gz` is read as "
              "tracked; the manifest's hash for it predates later pronunciation changes.", "",
              "### Story Path Limits",
              "- Median words is the smallest number of words that reaches the target, most frequent in the story first. "
              "The page-order column teaches missing words as they appear, as the proposal says. Lesson counts use the "
              "smallest number, so page order can need more.",
              "- A taught word becomes known only after a second showing in a later lesson. Lessons = words divided by "
              "5 or 10, rounded up, plus one. Every lesson count is a lower bound. It leaves out review time and "
              "assumes no forgetting.",
              "- Reachable counts include stories and runs already at the target, which need 0 words. Every one "
              "reachable with cleared meanings is of this kind.",
              "- Unmapped words cannot be taught. Names among them can make a target impossible. Medians rank an "
              "unreachable story last, by nearest rank.",
              "- Existing cards are the 244 core words and each language's `top1000` list, matched by the same key as "
              "each run. A card is not proof that its meaning fits the sentence, and some meanings are wrong for common "
              "use: German das is \"obsolete spelling of dass\".",
              "- A cleared meaning needs its own source, source link, licence and named reviewer. The files name "
              "Wiktionary and CC-CEDICT as shared sources, but no card has all of these, so none is cleared."]
    return MARK + "\n" + "\n".join(lines) + "\n"


def original_section(text, digest):
    original = text.split(MARK)[0].rstrip("\n") + "\n"
    if f"sha256 `{digest}`" not in original:
        sys.exit("catalog_paths: the original run covers another catalog; run catalog_feasibility.py first")
    return original


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=Path, default=oc.OUT)
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--data", type=Path, default=oc.REPORTS / "story-paths.json")
    a = ap.parse_args(argv)
    digest = oc.sha256((a.catalog / "catalog.json").read_bytes())
    original = original_section(a.report.read_text(encoding="utf-8"), digest)
    results = collect(a.catalog)
    a.data.parent.mkdir(parents=True, exist_ok=True)
    a.data.write_text(json.dumps({"catalogSha256": digest, "languages": results}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    shown = str(a.data).replace(os.path.expanduser("~"), "~")
    a.report.write_text(original + report(results, shown, digest), encoding="utf-8")


if __name__ == "__main__":
    main()

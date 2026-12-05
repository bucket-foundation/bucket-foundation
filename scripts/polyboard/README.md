# Polyboard Word Lists

`build_words.py` writes one gzipped word list per language to `src/lib/academy/polyboard-words/`. The match server checks every claimed word against the list for its claimed language. The app builds its board dictionary from the same corpus files, so a word the app accepts is in the server list.

Run it from the repo root after the corpus changes:

```
python3 scripts/polyboard/build_words.py
```

## Sources

| File in `apple/Shared/Corpus` | Source | License |
|---|---|---|
| `lexicon/<lang>.tsv.z` | English Wiktionary via kaikki.org wiktextract data, ordered by the `wordfreq` lists | CC BY-SA 3.0 |
| `lang-core.json` | English Wiktionary translation tables via kaikki.org | CC BY-SA 3.0 |
| `lang-layers.json`, `forms` | English Wiktionary via kaikki.org | CC BY-SA 3.0 |

Each word is folded to lowercase a to z with accents removed, and kept at 2 to 15 letters. Words with letters that do not fold to a to z, such as ß, ø, æ and ł, are left out. A language ships only with at least 1,000 words.

## Word Counts

| Language | Words |
|---|---|
| ang | 25,083 |
| cs | 33,679 |
| de | 22,078 |
| en | 7,820 |
| es | 27,511 |
| fi | 28,546 |
| fr | 27,223 |
| id | 16,053 |
| it | 23,058 |
| la | 29,363 |
| nl | 22,774 |
| pl | 22,496 |
| pt | 25,877 |
| sv | 29,841 |
| tr | 24,193 |
| vi | 1,992 |

## Thin Lists

A list under 5,000 words is too thin to judge a word. For those languages the server accepts any well-formed word of 2 to 15 letters (`THIN_LIST` in `src/lib/academy/polyboard-words.ts`). Today that is `vi` only. English has 7,820 words and the server rejects English words outside them.

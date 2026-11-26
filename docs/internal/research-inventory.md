# Research Inventory

Program bkt-9f19q. Each area scores one point for each of five parts: verified works corpus, hte campaign, Lean model, real-data study, paper. Counts taken on 2026-11-26 from `origin/dev` at 93b1c6f459 with `wc -l` and `ls`; branch-only work listed in the last column.

| Rank | Area | Score | Corpus | hte | Lean | Study | Paper | On branches |
|---|---|---|---|---|---|---|---|---|
| 1 | History | 5 | `_intake/history/wikidata-sacred/2026-09-23/timeline-events.jsonl`, 74 rows; `tools/hypothesis-engine/predictions/ledger.jsonl`, 75 rows | `runs/sacred-history`, `runs/quantum-history` | `papers/history-hypothesis-engine/lean/Bucket/*` | `_intake/sacred-history-corpus/` | `papers/history-hypothesis-engine` | |
| 2 | Learning science | 5 | `learning/corpus/works.jsonl`, 667 rows; `claims.jsonl`, 306 | `runs/realsweep/education-atlas` | `lean/BucketMath/Learning*`, `Fsrs` | `learning/corpus/progressions/tables/` | `papers/human-ai-multiplier` | abstracts 570 of 1,204 on `feat/learning-abstracts` |
| 3 | Research OS | 3 | none | partial, `realsweep/production` | `Backtest` in the paper | `learning/research-os/statistics-project/` | `papers/solvability-frontier` | |
| 4 | Linguistics | 3 | none as works.jsonl | none | `papers/polingual-three-way-embeddings/lean/Bucket/Embed` | `_intake/photons/`, root graph | `papers/polingual-three-way-embeddings` | `papers/root-graph`, `papers/cognate-coverage` on `docs/root-graph`; amendment 3 on `docs/root-graph-amend3` |
| 5 | Knowledge-field history | 3 | Wikidata field forest, 4,605 fields | forest exported to hte data | none | T1, T2 on `feat/hte-knowledge-fields` | none | all on `feat/hte-knowledge-fields` |
| 6 | Canon branches 01 to 07 | 1 | `_intake/canon-claims-raw/raw-claims.jsonl`, 661 rows | none | none | none | none | |
| 7 | Philosophy | 1 | `learning/corpus/sources/epistemics-impact.jsonl`, 125; `gap-methods-epistemics.jsonl`, 178 | none | none | none | none | |
| 8 | Longevity and biophysics | 0 | media manifest only, 294 rows | none | none | none | none | |
| 9 | Younger Dryas | 0 | 10 videos | none | none | none | none | |

## Philosophy

Founder named it on 2026-11-25. No Lean file in `lean/` mentions modal, epistemic, syllogism or propositional logic. First steps, in order:

1. Lean: propositional and first-order validity for argument maps, then Kripke frames for modal and epistemic logic (S4, S5, KD45) in `lean/BucketMath/Logic/`.
2. Corpus: argument units from the 303 epistemics rows, each premise and conclusion as a record with its source.
3. Study: share of extracted arguments that check as valid in Lean, by source tier.
4. Canon branch 07-mind takes the verified forms.

## Next Areas

Learning science and history need the paper refresh and abstracts. Linguistics and knowledge-field history need their papers built from the branch data. Canon, longevity and philosophy need a works corpus first.

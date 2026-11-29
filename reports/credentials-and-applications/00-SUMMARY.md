# Credential Research

Sources and tables: `01-language-exams.md`, `02-credential-catalog.md`, `03-application-areas.md`. Cells marked [unsourced] need a citation before outside use.

## Findings

- Credentials that pay are the ones a gatekeeper reads: a level on a military language test, a court interpreter certification, Canadian immigration points, a nursing visa at B2, an actuarial exam. A general bilingual wage premium is 2% to 3%.
- Most bilingual job demand is in jobs that need no degree: 60% of the top bilingual roles. Domain Spanish fits that buyer.
- Bucket credentials already use Open Badges 3.0 with `alignment[]`. Each badge can name a CEFR level, an O*NET job code and an exam outline (SOA P, CLEP Calculus, DELE B1) without a schema change.
- Language atoms in the graph have no domain or CEFR field yet. That is the one model change needed.

## Graph Model

A track is a path through atoms: `polingual/<lang>/<domain>/<scenario>` with a CEFR level, prerequisites in the general deck, and a badge aligned to a job code and, where one exists, an external exam. Science and math tracks follow the same shape: `math/trades/electrician/ohms-law` aligned to the licensing exam outline.

## First Ten Tracks

| Rank | Track | Gatekeeper or proof |
|---|---|---|
| 1 | Spanish for healthcare | Hospital bilingual pay, CCHI or NBCMI path |
| 2 | Spanish for construction | OSHA 10 in Spanish, site safety briefings |
| 3 | German B2 for nurses | Visa requirement, Goethe or telc B2 |
| 4 | Physics for HVAC | EPA 608, state licensing |
| 5 | Math for electricians | Journeyman exam |
| 6 | Spanish for police | State police Spanish requirements |
| 7 | French for Canada's public service | Second language evaluation, 105,547 bilingual posts |
| 8 | Aviation English | ICAO Level 4 |
| 9 | Spanish for agriculture | Farm supervisor roles, 77% Hispanic workforce |
| 10 | Statistics for nurses | Nursing degree prerequisites, CLEP |

## Next Steps

1. Add `domain` and `cefr` to language atoms.
2. Build a pilot Spanish for construction deck at A2, with the badge aligned to OSHA 10 Spanish and an O*NET construction code.
3. Map Polingual levels to the levels of the exams people pay for, so a user sees "ready for DELE B1".
4. Source the [unsourced] cells.

# Certification Graph Data

`curated-certs.json` holds the hand-entered certs, levels and the editorial mappings. Every other row comes from a public source that `scripts/build-certgraph.py` reads from `data/certgraph-raw/`, which git ignores.

## Fetch

Run each download under the shared heavy-job lock:

```bash
cd data/certgraph-raw
curl -O https://www.onetcenter.org/dl_files/database/db_30_2_text.zip && unzip db_30_2_text.zip
curl -O https://nces.ed.gov/ipeds/cipcode/Files/CIPCode2020.csv
curl -O https://nces.ed.gov/ipeds/cipcode/Files/CIP2020_SOC2018_Crosswalk.xlsx
curl -O https://nces.ed.gov/ipeds/datacenter/data/C2024_A.zip && unzip C2024_A.zip
curl -o esco-onet.csv "https://esco.ec.europa.eu/system/files/2023-08/ONET_%28Occupations%29_0_updated.csv"
python3 ../../scripts/fetch-esco-skills.py
mkdir -p kelly && for l in en it ru ar zh; do curl -o kelly/$l.xls https://ssharoff.github.io/kelly/${l}_m3.xls; done
curl -o kelly/sv.xls https://svn.spraakbanken.gu.se/sb-arkiv/pub/lexikon/kelly/Swedish-Kelly_M3_CEFR.xls
python3 ../../scripts/certgraph-kelly.py
curl -L -e https://data.widcenter.org/wfinfodb/License -o COSFlatExport.zip https://data.widcenter.org/wfinfodb/License/COSFlatExport.zip
unzip COSFlatExport.zip -d cos && mdb-export cos/COSFlatExport.mdb FlatExport > cos/flat.csv
```

`certgraph-kelly.py` needs `xlrd`; `mdb-export` comes from `mdbtools`. Polingual pack manifests are read from `~/agfarms/.polingual-packs`.

## Current Numbers

Counts as of 2026-11-28, checked by `scripts/test-academy-cert-pages.ts` against the shipped data.

- Certifications: 896. Exam outlines: 178 published or framework-mapped, 718 with no outline found.
- Academy atom links: 24 of 896 certs link at least one atom. On 102 labelled cert-atom edges the builder's own review found 101 right, precision 0.99.
- Jobs reached by a certification: 886 of 1,016. Two routes overlap. 693 jobs link a cert directly or through O*NET related occupations (316 direct, 658 related, 281 both). 805 jobs reach a certificate-level CIP field. 612 jobs have both routes.
- Topic coverage: the matcher fails its preregistered holdout v2 (precision 0.80 against a 0.85 floor, recall 0.0 against 0.5) and its gold recall floor (0.556 against 0.6). Pages hide coverage percentages, weight shares and gap rankings until those floors pass.
- Independent precision: a reviewer outside the builder scored sampled topic matches at 0.83, 0.85 and 0.70 over three rounds (bkt-5hm1y). The builder's tuned gold-set figure is higher and was tuned on its own labels, so the independent range, 0.70 to 0.85, is the one to quote.

## Provenance

Rows marked `editorial` are Bucket judgments: the O*NET education to ISCED map, the IPEDS award to ISCED map, the knowledge-to-branch map with its 3.5 threshold, and every cert-to-SOC and cert-to-branch link. All other links come from a named source.

## Licenses

Shipped CEFR levels come from the Swedish Kelly list alone, CC BY 4.0. The Kelly lists for English, Italian, Russian, Arabic and Chinese are CC BY-NC-SA 2.0; the builder reads them only into `data/certgraph-raw/cefr-analysis.json`. CareerOneStop names no license and its footer reads Copyright State of Minnesota, so license rows stay in `data/certgraph-raw/licenses-local.json` and jobs link out to the License Finder.

## Source Checks

On 2026-11-26 five cert URLs answered GET with 403 to a scripted browser: NAPLEX, the CEFR global scale table, FMCSA CDL, Goethe exams and PMI PMP. All five load in a browser. The remaining URLs answered 200.

## Links

`scripts/certgraph-polingual-summary.py` reads bucket-pgvector and the Polingual `roots.sqlite` read only and writes `polingual-summary.json` with counts per language, root family and etymology pair. Run it before the build when those stores change.

`scripts/certgraph_links.py` runs inside the build. It matches each cert's syllabus topics in `syllabi.json` to Academy atoms, fills CIP fields that have no crosswalk row, links jobs to the certs of their O*NET related occupations, adds canon branches, figures and works, and writes the typed node and edge lists to `src/lib/academy/certgraph/unified.json`. A cert with no syllabus entry matches on its name. Every edge carries `prov`, sourced or editorial.

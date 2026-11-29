# Application Areas

Catalog of why people learn, mapped to Polingual language tracks and Bucket STEM tracks. Rows marked [unsourced] carry estimates from general knowledge and need a citation pass before any external use.

## Current Model

1. The unit is the Concept Atom: markdown plus YAML front matter with `id`, `branch`, `shell`, `type`, `requires`, `unlocks`, `mastery_signal`, `sources`, `canon_ref` (`learning/KNOWLEDGE-ARCHITECTURE.md` section 2).
2. Atoms form a directed dependency graph per branch; `requires` and `unlocks` are the edges.
3. Each branch has three shells: prerequisite, nucleus, frontier. A learning path is a topological walk through them.
4. Mastery signals climb recall, apply, derive, teach.
5. Branch ingest config lives in `learning/branches/branches.json`; the extracted corpus lives in `learning/corpus/` as `claims`, `definitions`, `mechanisms`, `methods`, `works` JSONL plus `progressions/` and `alignment/`.
6. Polingual today is a 107-atom toy deck (`learning/app/corpus/lang-core.json`, keys `meta` and `atoms`) over a 45,000-row photon index in 27 languages, all `kind=word`, `tier=functional`, with empty `relations` (`learning/research/ux/POLINGUAL-PLAN.md` section 0).
7. There is no domain, scenario or CEFR level field on language atoms yet. Topic structure is absent.
8. Credentials are Open Badges 3.0 Verifiable Credentials (`src/lib/academy/credential/types.ts`): an `OpenBadgeCredential` whose subject holds `Achievement[]`.
9. Each `Achievement` carries `alignment[]` (`targetCode`, `targetFramework`, `targetUrl`), plus Bucket extensions `ns#branch` and `ns#demonstratedDepth`.
10. Verification checks signature, issuer trust, revocation, and a per-concept consistency check (`perConcept[].stillHeld`), so a credential can be re-tested against the live graph.

## Spanish Workplace Tracks, United States

US base: about 44.9 million people age 5+ speak Spanish at home ([USAFacts, ACS](https://usafacts.org/answers/how-many-people-speak-spanish-at-home/country/united-states/)). Direction of learning varies by track: English speakers learning Spanish to serve or supervise, and Spanish speakers learning English or trade vocabulary.

| Area | Target learner | Market size | Existing courses and price | Vocabulary and scenarios | Proposed node, CEFR |
|---|---|---|---|---|---|
| Construction | Foremen, superintendents, safety officers | Hispanic share of construction workers 16.5% in 2000 to 34% in 2023; drywall 75%, roofing 64% ([CPWR via ASSP](https://www.assp.org/news-and-articles/better-protecting-the-safety-and-health-of-hispanic-construction-workers)); Hispanic construction deaths more than doubled 2011 to 2022 ([Safety+Health](https://safetyandhealthmagazine.com/articles/26416-report-details-surge-in-hispanic-construction-worker-deaths)) | OSHA 10 in Spanish, Constructing Spanish, ed2go Spanish for construction; $100 to $300 [unsourced: price range aggregated across vendors, no single page] | Fall protection, PPE, toolbox talk, trench, ladder, heat illness, measurements | `polingual/es/construction/safety-briefing` A2; `.../jobsite-instructions` A2; `.../incident-report` B1 |
| Healthcare, nursing | RNs, CNAs, front desk | 3.4M RN jobs in 2024 ([BLS OOH](https://www.bls.gov/ooh/healthcare/registered-nurses.htm)) | UCF Spanish for Medical Professionals $135 ([UCF](https://www.ce.ucf.edu/ucf/course/course.aspx?catId=161)); Canopy; CCHI CHI-Spanish interpreter certification, NCCA accredited ([CCHI](https://cchicertification.org/)) | Pain scale, triage, history, meds, consent, discharge | `polingual/es/healthcare/patient-intake` A2; `.../pain-assessment` A2; `.../discharge-teaching` B1 |
| Law enforcement | Patrol officers, dispatchers | 705,000 police officers, 24.2% Hispanic, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | TEEX LET410 $129, meets Texas TCOLE Spanish mandate ([TEEX](https://teex.org/class/LET410)); UCF $129; Command Spanish [unsourced: vendor page returned no content] | Traffic stop, Miranda, commands, domestic call | `polingual/es/law-enforcement/traffic-stop` A1; `.../miranda` A2 |
| Firefighters, EMS | FF, EMT, paramedics | 352,000 employed firefighters, volunteers not counted, plus 252,000 EMTs and paramedics, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | Command Spanish for fire and EMS [unsourced: vendor page returned no content] | Scene safety, patient assessment, evacuation | `polingual/es/ems/patient-assessment` A2 |
| Agriculture, farm management | Farm managers, crew leaders | 77% of farmworkers Hispanic, NAWS 2017 to 2018 ([DOL NAWS](https://www.dol.gov/resource-library/findings-national-agricultural-workers-survey-naws-2017-2018-demographic-and)) | Extension service Spanish for ag managers, $50 to $200 [unsourced: price range aggregated across extension services] | Pesticide WPS training, harvest, animal handling, heat | `polingual/es/agriculture/wps-safety` A2; `.../dairy-milking` A2 |
| Hospitality, restaurants | Kitchen managers, owners | 8.29M food preparation and serving workers, 30.1% Hispanic, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | ServSafe Manager exam offered in Spanish at US sites ([ServSafe](https://knowledgecenter.servsafe.com/kb/guide/en/what-languages-are-offered-to-take-the-exam-with-pearson-vue-rtlWaCiBU7/Steps/4006776)) | Prep, allergens, sanitation, shift scheduling | `polingual/es/hospitality/kitchen-line` A1 |
| Landscaping | Crew leaders, owners | 1.11M landscaping and groundskeeping workers, 47.5% Hispanic, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | Industry association courses [unsourced: no named course verified] | Equipment, plants, irrigation, safety | `polingual/es/landscaping/crew-day` A1 |
| Warehouse, logistics | Shift supervisors | 6,917,800 hand laborer and material mover jobs, 2025 ([BLS OOH](https://www.bls.gov/ooh/transportation-and-material-moving/hand-laborers-and-material-movers.htm)) | Employer in-house training [unsourced: judgement, internal programs unpublished] | Forklift, picking, lockout/tagout | `polingual/es/logistics/forklift-safety` A2 |
| Manufacturing, oil and gas, mining | Supervisors, safety staff | 7.89M production workers, 25.9% Hispanic, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | MSHA refresher modules in Spanish, e.g. 30 CFR Part 56 standards ([HSI](https://hsi.com/courses/msha-mandatory-health-and-safety-standards-spanish)) | LOTO, confined space, H2S, ground control | `polingual/es/industrial/lockout-tagout` A2 |
| Trucking | Drivers, dispatchers | 3.58M driver/sales workers and truck drivers, 25.8% Hispanic, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | English proficiency violations enter the CVSA out-of-service criteria from June 25, 2025, per FMCSA guidance of May 20, 2025 ([FMCSA guidance, archived copy](https://web.archive.org/web/2025/https://www.fmcsa.dot.gov/sites/fmcsa.dot.gov/files/2025-05/FMCSA%20ELP%20Guidance%20with%20Attachments%20Final%20(5-20-2025)_Redacted.pdf)) | Road signs, inspection, logbook | `polingual/en-for-es/trucking/roadside-inspection` A2 |
| Real estate, insurance, banking, sales, retail, call centers | Agents, reps | 30.6M sales and office workers, 19.4% Hispanic, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | Bilingual pay differential common [unsourced: judgement, no primary pay survey] | Disclosures, claims, account opening, objection handling | `polingual/es/finance/account-opening` B1 |
| Courts, social work | Clerks, caseworkers, interpreters | 816,100 social worker jobs, 2025 ([BLS OOH](https://www.bls.gov/ooh/community-and-social-service/social-workers.htm)); 97,000 interpreters and translators, 44.2% Hispanic, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | State court oral exams built on the NCSC Court Interpreter Oral Examination, Spanish included ([Arizona courts](https://azcourts.gov/interpreter/Arizona-Court-Interpreter-Credentialing-Program/Exam-Information/Oral-Exam-Information)) | Rights, hearings, home visits, intake | `polingual/es/courts/hearing-notice` B2 |
| Teaching, ESL, education admin | Teachers, office staff | 9.45M education, training and library workers, 13.4% Hispanic, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | District PD courses [unsourced: judgement, district catalogs vary] | Parent conference, enrollment, IEP | `polingual/es/education/parent-conference` B1 |
| Childcare, home care, nannies | Caregivers and parent employers | 1.11M childcare workers, 28.3% Hispanic; 726,000 home health aides, 28.7% Hispanic, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | Few formal options [unsourced: judgement] | Routines, meals, medication, emergencies | `polingual/es/care/daily-routine` A1 |
| Dental, veterinary, pharmacy | Hygienists, techs, pharmacists | 373,000 pharmacy technicians, 365,000 pharmacists, 203,000 dental hygienists, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | Niche CE courses [unsourced: judgement] | Dosing, counseling, procedures | `polingual/es/pharmacy/counseling` A2 |
| Faith, missions | Missionaries, church staff | 405,000 clergy, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | Mission language schools [unsourced: judgement] | Liturgy, community service | `polingual/es/faith/service` A2 |
| Travel, expat, retirement | Travelers, retirees in Mexico, Costa Rica, Spain | [unsourced: no federal count of US residents abroad by country] | Consumer apps, $60 to $170 per year [unsourced: price range aggregated across apps] | Housing, banking, medical, bureaucracy | `polingual/es/expat/residency-paperwork` B1 |
| Heritage speakers, family, partner | Second generation, partners | Overlaps 44.9M home speakers above | Few targeted products [unsourced: judgement] | Family register, literacy, formal writing | `polingual/es/heritage/literacy` B1 |
| Military, diplomacy | Service members, FSOs | [unsourced: DoD and State headcounts not fetched] | DLI, FSI programs; Foreign Language Proficiency Bonus under DoDI 1340.27, DLPT for listening and reading, $50 to $400 a month per skill, capped at $12,000 a year ([USMC FLPB](https://semper-admin-portal.app.cloud.gov/marines/foreign-language-proficiency-bonus/)) | Mission, liaison, protocol | `polingual/es/government/liaison` B2 |

## English for Specific Purposes

| Area | Target learner | Market size | Credential and price | Node |
|---|---|---|---|---|
| Aviation | Non-native pilots and ATC | ICAO Level 4 required for international operations; tests set by each provider, 112 EUR to $229 ([Flying Academy](https://flyingacademy.com/easa-icao-english-exam-online/), [Talkdrill](https://www.talkdrill.com/blog/exams/aviation-english/fees-booking-and-results/)); [ICAO FAQ](https://www4.icao.int/aelts/Home/About?Tab=FAQ) | Recurrent every 3 to 4 years | `polingual/en/aviation/radiotelephony` ICAO 4 |
| Maritime | Seafarers | STCW requires working English [unsourced: STCW Code text paywalled, IMO overview silent on language] | ICS Marlins English Language Test for Seafarers ([Marlins](https://support.marlins.co.uk/support/solutions/articles/1000028642-what-are-marlins-english-language-tests-)) | `polingual/en/maritime/smcp` B1 |
| Tech, remote work | Developers outside anglophone markets | [unsourced: no primary count of non-anglophone developers] | Business English subscriptions [unsourced: judgement] | `polingual/en/tech/standup` B1 |

## Other Languages

| Language and area | Target learner | Market signal | Credential | Node |
|---|---|---|---|---|
| French, Canada federal jobs | Anglophone public servants | 41.4% of core public administration positions bilingual, 105,547 positions, March 2023 ([TBS](https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/briefing-documents-treasury-board-canada-secretariat/parliamentary-committee/president-treasury-board-ollo-official-languages-2022-23-december-2024.html)); PSC tests required | PSC SLE levels A, B, C | `polingual/fr/gc-public-service/oral-interaction` SLE B |
| French, Africa, NGOs | Aid workers, diplomats | [unsourced: no primary count] | DELF B2 [unsourced: France Education international blocked fetch] | `polingual/fr/ngo/field-coordination` B2 |
| German, nursing visas | Nurses from Philippines, India, Balkans | B2 required for recognition in most states ([Make it in Germany](https://www.make-it-in-germany.com/en/looking-for-foreign-professionals/entering/admission-labour-market/nursing-and-care-professionals)); Goethe-Test PRO Pflege accepted as B2 ([Goethe](https://www.goethe.de/ins/de/en/fku/gtp.html)) | Goethe, telc Pflege B1 to B2 | `polingual/de/nursing/handover` B2 |
| German, engineering | Engineers relocating | [unsourced: judgement, no primary count] | Goethe B1 to C1 | `polingual/de/engineering/technical-spec` B2 |
| Japanese, JET | ALTs, CIRs | 5,933 participants from 54 countries in FY2025 ([MIC](https://www.soumu.go.jp/menu_news/s-news/01gyosei05_02000239.html)) | JLPT N5 to N1 | `polingual/ja/jet/classroom` N4 |
| Japanese, anime and manufacturing | Fans, plant engineers | [unsourced: judgement, no primary count] | JLPT, BJT | `polingual/ja/manufacturing/kaizen-floor` N3 |
| Mandarin, business and supply chain | Sourcing managers | [unsourced: judgement, no primary count] | HSK 1 to 6 | `polingual/zh/supply-chain/factory-audit` HSK3 |
| Arabic, intelligence and energy | Analysts, energy engineers | [unsourced: judgement, no primary count] | DLPT, ILR | `polingual/ar/energy/site-meeting` ILR 2 |
| Korean, K-culture and semiconductors | Fans, fab engineers | [unsourced: judgement, no primary count] | TOPIK 1 to 6 | `polingual/ko/semiconductor/cleanroom` TOPIK 3 |
| Portuguese, Brazil ag and energy | Agribusiness, energy staff | [unsourced: judgement, no primary count] | Celpe-Bras | `polingual/pt-br/agribusiness/grain-trade` B1 |

## Bucket STEM Applications

| Area | Target learner | Market size | Existing credential | Core atoms | Node |
|---|---|---|---|---|---|
| Math for electricians | Apprentices | 818,700 electrician jobs, 2024 ([BLS OOH](https://www.bls.gov/ooh/construction-and-extraction/Electricians.htm)) | Journeyman exam, NEC calcs | Ohm's law, power, voltage drop, conduit fill, trig for bends | `bucket/math/trades/electrical/voltage-drop` |
| Math for machinists | CNC operators | 344,900 machinist and tool and die maker jobs, 2025 ([BLS OOH](https://www.bls.gov/ooh/production/machinists-and-tool-and-die-makers.htm)) | NIMS credentials | Trig, tolerances, feeds and speeds | `bucket/math/trades/machining/trig-for-setup` |
| Physics for HVAC | Technicians | 11% growth 2025 to 2035 ([BLS OOH](https://www.bls.gov/ooh/installation-maintenance-and-repair/heating-air-conditioning-and-refrigeration-mechanics-and-installers.htm)) | EPA 608 | Ideal gas law, refrigeration cycle, psychrometrics, heat transfer | `bucket/physics/hvac/refrigeration-cycle` |
| Statistics for nurses | RNs, BSN students | 3.4M RNs ([BLS](https://www.bls.gov/ooh/healthcare/registered-nurses.htm)) | EBP coursework | Sensitivity, specificity, NNT, p-values, CI | `bucket/statistics/nursing/diagnostic-tests` |
| Chemistry for pharmacy techs | Techs | 471,200 pharmacy technician jobs, 2025 ([BLS OOH](https://www.bls.gov/ooh/healthcare/pharmacy-technicians.htm)) | PTCB CPhT | Molarity, dilution, dosage calc, acids and bases | `bucket/chemistry/pharmacy/dilution` |
| Biology for EMT | EMTs | 252,000 EMTs and paramedics, 2025 ([BLS CPS table 11](https://www.bls.gov/cps/cpsaat11.htm)) | NREMT | Cardiac cycle, O2 transport, shock | `bucket/biology/ems/shock-physiology` |

## Graph Attachment

Domain tracks sit as a fourth layer on top of the existing shells: a scenario atom that `requires` general atoms (core vocabulary, grammar, or nucleus concepts) plus domain lexemes.

Atom ID: `polingual/<lang>/<domain>/<scenario>` and `bucket/<branch>/<domain>/<topic>`. Add three front-matter fields: `domain`, `level` (CEFR, JLPT, HSK, ICAO, ILR, or SLE code), `scenario_type` (briefing, intake, inspection, negotiation).

Lexeme edges: scenario atoms point into the photon index with `uses: [photon ids]`, which fills the empty `relations` field from the domain side.

Credentials: one `Achievement` per scenario cluster. `alignment[]` carries two targets: the proficiency framework (`targetFramework: CEFR`, `targetCode: A2`) and the occupational frame (`targetFramework: O*NET-SOC`, `targetCode: 47-2061` for construction laborers; or OSHA standard numbers). `ns#branch` becomes the domain path. The existing `perConcept` consistency check re-tests each scenario, which lets an employer confirm the skill is still held.

Employer bundle: a track badge (for example "Jobsite Spanish A2") issues after all scenario achievements in that domain pass at `apply`, and its alignment cites the O*NET code so ATS and HR systems can read it.

## Top 10 Tracks

Scores 1 to 5; rank by product. Market and WTP scores are judgment calls grounded in the cited sizes above.

| Rank | Track | Market | WTP | Fit | Score | Why |
|---|---|---|---|---|---|---|
| 1 | Spanish for healthcare | 5 | 4 | 5 | 100 | 3.4M RNs, CE budgets, patient safety stakes |
| 2 | Spanish for construction safety | 5 | 4 | 5 | 100 | 34% Hispanic workforce, rising fatalities, employer pays for OSHA training |
| 3 | German B2 for nurses | 4 | 5 | 4 | 80 | Visa gate, Goethe Pflege test, agencies pay |
| 4 | Physics for HVAC | 4 | 4 | 5 | 80 | Nucleus atoms map to EPA 608, high fit with Bucket's foundations thesis |
| 5 | Math for electricians | 4 | 4 | 5 | 80 | 818,700 jobs, licensing exam math |
| 6 | Spanish for law enforcement | 3 | 5 | 5 | 75 | Agency budgets, Texas TCOLE mandate, $129 anchor |
| 7 | French SLE for Canada public service | 3 | 5 | 4 | 60 | 105,547 bilingual positions, pay and promotion tied to SLE |
| 8 | Aviation English ICAO 4 | 3 | 5 | 4 | 60 | Mandatory, recurrent, $200 to $400 tests |
| 9 | Spanish for agriculture | 4 | 3 | 5 | 60 | 77% Hispanic farmworkers, ties to DerbyFish and AGFarms ag networks |
| 10 | Statistics for nurses | 5 | 3 | 4 | 60 | Same 3.4M base, BSN coursework demand |

Build order: healthcare and construction Spanish first, since both share an A2 command and safety core and attach to OSHA and O*NET alignments the credential type already supports.

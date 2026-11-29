# Certification Launch

## Positioning

Bucket maps 896 certifications to their published exam outlines and builds a free study path for each from open textbooks: OpenStax, LibreTexts, Wikibooks and FAA handbooks. Bucket is a nonprofit; no paywall, no ads.

One-line message: **Free study paths for your certification exam, built from open textbooks and mapped to the official outline.**

## Audiences

Coverage is the share of outline topics with at least one matched open section. Independent precision of the matcher sits between 70 and 85 percent, so every number below is an estimate. 178 certs have a usable outline; 15 sit above 50 percent and 1 above 80.

| Audience | Certs and estimated coverage |
|---|---|
| Student and career pilots | Instrument 83%, Private 78%, Commercial 78%, CFI 74%, ATP 71%, AMT 54%, Part 107 43% |
| AP science students | Chemistry 79%, Physics 1 72%, Biology 70%, Physics 2 68%, Physics C Mechanics 63%, Physics C E&M 63%, Environmental Science 52% |
| AP math, economics and CS students | Macroeconomics 62%, Precalculus 55%, Computer Science A 50%, Microeconomics 42% |
| Engineers and finance or audit entrants | FE Electrical and Computer 46%, SIE 42%, FE Other Disciplines 38%, CGEIT 37%, CISA 35% |

Pilots lead: the FAA handbooks are public domain.

## Claims

Allowed:
- "Free study path mapped to the official exam outline."
- "Built from open textbooks," naming the source.
- "Estimated coverage: N percent of outline topics," always with the word estimate and a link to the method.

Banned:
- Pass rates, score gains or any outcome promise.
- "Complete prep," "everything you need," "guaranteed."
- A coverage number without the word estimate.
- AI-written lessons or explanations presented as content. Study paths point to human-written open texts; lessons ship only after human review.
- Any suggestion of endorsement by the FAA, College Board, NCEES, FINRA or ISACA. Each page states no affiliation; exam names are used only to identify the exam.

## Channels

**SEO.** The 896 pages are static. Each carries `Course` and `BreadcrumbList` schema, a canonical URL and an entry in the sitemap. Pages with no outline stay `noindex` until they have one.

**Communities.** Post only where the rules allow self-promotion:
- r/flying and r/studentpilot, plus the PilotsofAmerica forum: weekly threads or mod-approved posts.
- r/APStudents: resource threads before May exams.
- r/FE_Exam and r/PE_Exam, r/FinancialCareers for SIE, r/ITCareerQuestions for ISACA.
One account, a named human, answers questions first, links second.

**Partnerships.**
- OpenStax and LibreTexts: ask to be listed as a downstream user.
- Community colleges, through their OER librarians.
- Workforce boards: SIE and Part 107 as entry credentials for funded training.
- Public libraries: a link on their test-prep page.

## Landing Page

Outline for `/academy/certifications`:
1. Headline with the one-line message; subhead names the open sources and the nonprofit.
2. Search box over all 896 certs.
3. Four audience tiles from the table, each with its top certs and coverage estimates.
4. "How coverage is estimated": the method in four sentences, the precision range, a link to `data/certgraph/coverage.json`.
5. Source credits, links to `/academy/graph` and Research OS Learn, no-affiliation footer.

The page is static, with a long `s-maxage`. The coverage data ships as a hashed static file and never inlines into the RSC payload. Cert links use `prefetch={false}`.

## Launch Sequence

1. Human review of the first lessons for the four FAA pilot certs above 70 percent and AP Chemistry. Nothing below ships before this sign-off.
2. One production deploy carries the landing page, schema and sitemap. Check Vercel usage first and hold above 70 percent of any Hobby cap.
3. Week 1: sitemap to Search Console; pilot posts.
4. Week 2: AP posts; OpenStax and LibreTexts emails.
5. Weeks 3 and 4: partner outreach; engineering and finance communities.
6. Each later batch of reviewed lessons rides the next daily deploy. No preview deploys unless a person opens them.

## Metrics

- Indexed cert pages and impressions per audience, from Search Console.
- Clicks from a cert page into an open textbook section.
- Study paths started in Research OS Learn, and the share that reach a second section.
- Referral visits per community and per partner.
- Vercel Fast Origin Transfer per week, against the 10 GB cap.

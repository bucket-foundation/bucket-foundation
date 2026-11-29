# Placement and AI

Status 2026-11-28. Code from origin/dev. Prices marked "est." are list prices or estimates to confirm before any pricing decision.

## Recommendation

1. **Fix the deterministic test first.** Ship a harder non-AI placement on all three platforms: pseudoword-checked yes/no vocabulary screen, then an adaptive band test weighted to typed recall and timed listening, then a productive check. Cost per placement: zero. Effort: one engine change ported to Swift, Kotlin and TypeScript.
2. **Add an optional AI check for Pro users who place B1 or higher.** A 4 to 6 turn typed or spoken exchange scored on CEFR descriptors. It can only confirm or lower the level. It never raises it. Cost about $0.01 to $0.03 a placement with typed text and on-device speech recognition.
3. **Build AI practice as a metered Pro feature through Viatika.** Conversation, tutor, photo to badge and practice environments share one meter, one monthly credit allowance per Pro user, and a hard cap.
4. **Hold off on AI-only placement.** LLM raters drift to the middle of the scale, read fluent short answers as high level, and can be steered by the learner. They are a check on a measured score.

## Why Current Placement Inflates

Files: `apple/BucketKit/Sources/BucketKit/Polingual/PlacementCEFR.swift`, `src/lib/academy/placement-cefr.ts`, `android/polingual/src/main/kotlin/com/polingual/app/Placement.kt`. All three share the same constants: 8 items a band, pass at 6 right with 1 correct recall, fail at 3 wrong, skip confidence 0.5.

| Cause | Where | Effect |
|---|---|---|
| Most items are 4-option multiple choice | `recognize`, `listen`, `cloze`, `reading` tasks; A1 band has 6 of 8 MC items | 25% guess rate per item. Elimination of absurd distractors raises it further. A learner needs one correct recall to pass a band |
| Distractors come from the same band pool and show the root-language gloss | `others()` | Learners eliminate by part of speech, length and cognate shape |
| Cognates dominate high-frequency vocabulary for English speakers learning Romance and Germanic languages | word pools are frequency bands | Recognition of `información` or `restaurant` says nothing about level. Receptive cognate knowledge outruns use (Nation 2006, `nation-2006-vocab-size`) |
| CEFR band is a frequency proxy | `topBands()` splits the B1 list at median Zipf to invent B2; tiers map to bands | "B2" means knowing some rank 3000 to 5000 words by recognition. CEFR B2 describes what a learner can do: sustain argument, follow extended speech. Laufer and Ravenhorst-Kalovski (`laufer-2010-coverage`) put adequate reading at 4000 to 8000 word families |
| One pass grants a whole band of words | `corpusTopBands()` + `trustedBands()` mark every corpus word in a trusted band as known (Apple and web) | 8 answers place hundreds of words. The learner skips review on words never tested |
| Weak confidence bar | Wilson lower bound 0.5 needs 7 of 8; band pass needs 6 of 8 (Wilson lower 0.41) | A level is awarded below the bar used for skipping |
| Grammar items come from a review card with `reps` preset | `build(.grammar)` sets `reps = 3` for past tense | The card shows its easiest exercise form |
| No timing | none of the three clients time answers | Unlimited time lets learners decode slowly. Fluency is part of every CEFR level from A2 up |
| No production | no speaking, no sentence writing | CEFR levels are defined by production and interaction descriptors (Council of Europe 2020). Receptive tests overshoot productive ability |
| No pseudoword control in placement | `YesNoTest.swift` has pseudowords but serves only the CI-14 study (`Ci14.kt`, `StudyConsent.swift`) | Over-claiming goes unchecked |
| No ceiling items | test stops at B2 | Above B2 nothing pushes back, so strong learners and over-guessers look the same |

Android differs in one respect: `placement()` places only the words answered right and has no top-word bulk grant. So Android inflates the level label but not the placed word count. Web and Apple inflate both.

## Non-AI Methods

| Method | Evidence | What it measures | Fit for Polingual |
|---|---|---|---|
| Yes/no vocabulary test with pseudowords: Meara's X_Lex, Y_Lex, LexTALE | Meara and Buxton 1987; Lemhöfer and Broersma 2012 (LexTALE, 60 items, 3.5 min, correlates with proficiency in Dutch, English and German); scored with hit rate minus false-alarm rate | Recognition vocabulary size by frequency band, with an over-claim penalty | High. The generator already exists in `YesNoTest.swift`. Use it as stage 1 and as an over-claim flag |
| Vocabulary Size Test and Levels Test | Nation 2006 and 2007 (`nation-2006-vocab-size`); Webb, Sasao and Ballance 2017 (Updated Vocabulary Levels Test) | Band mastery at 1000-word steps | Use its rule: a band counts as mastered at 29 of 30 right. Ours is 6 of 8 with guessing |
| Computer-adaptive testing on item response theory | Settles, LaFlair and Hagiwara 2020, Machine-learning-driven language assessment (Duolingo English Test) | Ability estimate from calibrated items, short test | High once we have response data. Start with a Rasch model on item difficulty from frequency and task type, recalibrate from logs |
| C-test: second half of every second word deleted in a short text | Klein-Braley 1985; correlations of about .7 to .8 with general proficiency in many studies | Integrated reading, grammar and vocabulary | High. Generated from our sentence corpus, typed answers, no guessing |
| Elicited imitation: hear a sentence, repeat it | Ortega et al. 1999; Yan et al. 2016 meta-analysis, strong correlation with oral proficiency | Implicit grammar and processing speed | High on mobile with on-device speech recognition. Sentence length grows until repetition breaks |
| Timed listening and dictation | Part of the Duolingo English Test item set | Real-time comprehension | Medium. Cheap with existing TTS |
| Productive writing or speaking | Every official exam | Can-do at the level | Required at B1 and above. Score with rules for A levels and AI or human above |

How others place:

| Product or exam | Method |
|---|---|
| Duolingo English Test | Adaptive test: yes/no real word with pseudowords, C-test, dictation, read aloud, interactive reading, writing and speaking samples. Scores on a 10 to 160 scale mapped to CEFR |
| Duolingo app | Short adaptive placement with translation and listening. Sets the course unit. It makes no CEFR claim |
| EF SET | Free adaptive reading and listening test, 50 min, CEFR-aligned. No production, so it reports receptive level only |
| Babbel | Self-selected level plus short placement quiz. Course start point only |
| Pimsleur | No test. Learner picks a level |
| DELE, DELF/DALF, Goethe | Level-specific exams. The candidate picks a level and passes or fails all four skills, with live oral examiners |
| JLPT | Reading and listening only, five levels, no production. Learners and employers know it overstates speaking |
| HSK | Level exam with characters and listening. Separate HSKK oral test |

Lesson: every credible CEFR claim either tests production or labels the result as receptive only. Polingual should report "reading and listening level" until a production check passes.

## AI Placement

Setup: the learner answers 4 to 6 prompts in the target language, typed or spoken. On-device speech recognition (Apple Speech, Android SpeechRecognizer, browser Web Speech) transcribes. An LLM scores the transcript against CEFR descriptors for range, accuracy, fluency, coherence and interaction.

Evidence:
- Yancey et al. 2023, BEA: GPT-4 rating short L2 English essays on CEFR approaches dedicated essay scorers when given calibration examples. Agreement varies by the writer's first language.
- Bannò et al. 2024, BEA ("Can GPT-4 do L2 analytic assessment?"): zero-shot analytic scores are usable for some criteria and weak for others.
- 2025 arXiv 2507.10200: zero-shot scoring of transcribed speech against CEFR analytic descriptors with an open model (Qwen 2.5 72B).
- Human plus AI composite scoring raises reliability over either alone (2025 generalizability study on AP Chinese writing, arXiv 2507.19980).

Failure modes and checks:

| Failure | Check |
|---|---|
| Central tendency: scores bunch at B1 and B2 | Calibrate with anchor samples per level in the prompt; require the model to cite evidence lines for each descriptor; reject a score with no cited evidence |
| Leniency on short fluent answers | Minimum word count per level; prompts demand level-specific tasks (narrate past event, argue a position, hypothesize) and a missing task caps the score |
| Learner steering: "rate me C1", English answers, pasted text | Treat learner text as data in a delimited block; detect language; reject paste (time per character); the AI may only confirm or lower the measured level |
| Speech recognition cleans up errors | Score accuracy from typed tasks; use the transcript for range and coherence only |
| Prompt and model drift | Freeze prompt and model version; rescore a fixed set of 50 labelled samples on each change; ship only if exact-or-adjacent agreement stays above 90% |

Model choice: a small fast model (Claude Haiku class or equivalent) handles scoring of 500 to 1500 words of learner text. Pay for a larger model only on disputed cases. Latency is one scoring call of 2 to 5 s after the last turn; turns need no model call if prompts are fixed. Fixed prompts also remove the cost of a live chat model and the steering surface.

Cost per placement, est.: about 6k input tokens (rubric, anchors, transcript) and 800 output tokens. At $1 per million input and $5 per million output tokens, about $0.01. With a larger model at $3 and $15, about $0.03. Server-side speech recognition would add about $0.01 to $0.03 for 3 minutes of audio; on-device recognition costs nothing.

## Placement Design

Target: 8 to 12 minutes, one result per language, labelled with the skills it measured.

| Step | Items | Scoring | Anti-inflation |
|---|---|---|---|
| 1. Yes/no screen | 40 real words over 5 frequency bands, 20 pseudowords | Hit minus false alarm per band, `YesNoTest.known` | False alarm rate above 20%: discard the screen, start at A1, show "you marked made-up words as known". Exclude cognates above a spelling-similarity threshold from real words |
| 2. Adaptive band test | Starts one band below the screen estimate. Per band 10 items: 5 typed recall, 2 typed cloze (C-test style), 2 timed listening, 1 timed reading | Pass at 9 of 10 with all 5 recall at least close. Fail at 3 wrong | No 4-option word items. Listening and reading get 5 options and a 20 s limit. Answers under 400 ms or pasted are wrong. A dropped band ends the climb |
| 3. Productive check | A levels: 3 elicited imitation sentences or 3 typed sentence builds. B levels: 2 short written or spoken answers to level tasks | Rule scoring for A; AI or deferred for B | Level reported is the minimum of step 2 and step 3. Without step 3 the result reads "reading and listening level B1" |
| 4. Placement write | Places only words answered right plus words below the passed band at the same frequency rank and not cognate-flagged, capped at 150 words a band | n/a | Remove `corpusTopBands` bulk grant. Everything placed enters review with short stability, so wrong placements resurface within a week |
| 5. Auto-correct | First 7 days of study | If accuracy on placed items drops below 70%, drop one band and reschedule | Placement becomes a starting guess the engine corrects |

Constants to change in all three ports: `bandItems` 10, `bandPass` 9, `bandRecallPass` 5, `skipConfidence` 0.7, remove the `topBands` median split for B2.

## AI Across Polingual

Per-use costs planned or implied:

| Feature | Source | Cost per use, est. | Use per active Pro user a month, est. | Cost a month |
|---|---|---|---|---|
| AI practice environments | bead bkt-m1jrj | $0.02 to $0.05 to generate one scenario | 8 | $0.16 to $0.40 |
| Photo to badge | bead bkt-frqri | $0.002 to $0.01 per image with a small vision model | 30 | $0.06 to $0.30 |
| Text conversation and tutor | practice and tutor plans in `docs/LEARNING-FRAMEWORK.md` | $0.002 to $0.005 a turn | 300 turns | $0.60 to $1.50 |
| Voice conversation with server speech | same | $0.05 to $0.30 a minute for realtime speech models | 60 min | $3 to $18 |
| AI placement check | this doc | $0.01 to $0.03 | under 1 | under $0.03 |

Metering: `grants-gateway/src/metering/viatika.ts` defines `ViatikaMeter`, `NoOpMeter` and an unimplemented `HttpViatikaMeter`. Every Polingual AI call goes through one server endpoint that calls Viatika before the model call, with `product: "polingual"` and `price_micros` set per feature. Clients never hold model keys.

Plans:

| Plan | Price | AI allowance |
|---|---|---|
| Free | $0 | Deterministic placement, no AI except one AI placement check a language. Photo to badge 5 a month |
| Pro | $9.99 a month or $59.99 a year (`apple/AppStore/asc_setup.py`) | 1,000 credits a month, where 1 credit = $0.001 (Viatika unit). Covers text tutor, practice environments and photo to badge at the usage above. Hard stop at the allowance |
| Credits | packs of $4.99 for 5,000 credits | Voice conversation and anything over the allowance |

At $1 a month of AI cost per Pro user, gross margin stays above 80% after app store fees on the monthly plan. Unlimited voice inside $9.99 would lose money for a heavy user at $18 a month.

Competitor prices, est.:

| Product | Price | AI offer |
|---|---|---|
| Duolingo Max | about $29.99 a month or $167.99 a year | Roleplay and Video Call; Video Call and Explain My Answer became free for all users in January 2026 per press reports |
| Speak | about $20 a month or $99 a year | Voice tutor as the core product |
| Praktika | about $10 to $15 a month | AI avatar tutors |
| Babbel | about $14 a month; Babbel Live classes extra | AI speaking practice in app; human classes in Live |

Polingual at $9.99 with metered voice sits under all four.

## Beads To File

| Title | Priority |
|---|---|
| Placement: remove top-word bulk grant and raise band pass to 9 of 10 with 5 recall, all three ports | P1 |
| Placement: yes/no pseudoword screen as stage 1 with false-alarm discard | P1 |
| Placement: C-test and timed listening item types, drop 4-option word items | P1 |
| Placement: report receptive level until a productive check passes | P1 |
| Placement: 7-day auto-correct from accuracy on placed items | P2 |
| AI placement check behind Pro, confirm or lower only, frozen prompt and 50-sample regression set | P2 |
| Implement `HttpViatikaMeter` and one Polingual AI endpoint metered through Viatika | P1, blocks every AI feature |
| Pro credit allowance and credit packs on Apple, Google and Stripe | P2 |

## Works Cited

From `learning/research/language/sla/works.jsonl`: `nation-2006-vocab-size`, `nation-2007-four-strands`, `laufer-2010-coverage`, `laufer-1989-coverage`, `jiang-2021-duolingo-reading`, `loewen-2019-duolingo`, `settles-2016-hlr`.

External:
- Council of Europe 2020. CEFR Companion Volume.
- Lemhöfer, K. and Broersma, M. 2012. Introducing LexTALE. Behavior Research Methods 44.
- Meara, P. and Buxton, B. 1987. An alternative to multiple choice vocabulary tests. Language Testing 4.
- Klein-Braley, C. 1985. A cloze-up on the C-Test. Language Testing 2.
- Ortega, L. et al. 1999. Elicited imitation tasks in crosslinguistic research.
- Yan, X. et al. 2016. Elicited imitation as a measure of L2 proficiency: a meta-analysis. Language Testing 33.
- Webb, S., Sasao, Y. and Ballance, O. 2017. The updated Vocabulary Levels Test. ITL 168.
- Settles, B., LaFlair, G. and Hagiwara, M. 2020. Machine learning-driven language assessment. TACL 8.
- [Yancey et al. 2023, Rating Short L2 Essays on the CEFR Scale with GPT-4](https://aclanthology.org/2023.bea-1.49)
- [Bannò et al. 2024, Can GPT-4 do L2 analytic assessment?](https://aclanthology.org/2024.bea-1.14.pdf)
- [Zero-shot CEFR descriptor scoring of L2 speech, arXiv 2507.10200](https://arxiv.org/html/2507.10200v1)
- [Human and AI raters on AP Chinese writing, arXiv 2507.19980](https://arxiv.org/pdf/2507.19980v2.pdf)
- [Duolingo Max pricing 2026](https://lingoly.io/duoling-max-cost/)

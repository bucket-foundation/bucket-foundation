import Foundation
import Testing
@testable import BucketKit

@Test func everyLanguageHasAFlagWithoutEmoji() {
    for code in Lang.codes {
        let flag = D8Flag.table[code]
        #expect(flag != nil, "missing flag for \(code)")
        if let glyph = flag?.emblem?.glyph {
            #expect(!glyph.unicodeScalars.contains { $0.properties.isEmojiPresentation }, "emoji emblem for \(code)")
        }
    }
}

@Test func tileFitRules() {
    #expect(!D8Fit.long("siete"))
    #expect(D8Fit.long("embarazada"))
    #expect(!D8Fit.wide("embarazada"))
    #expect(D8Fit.wide("Geschwindigkeitsbegrenzung"))
    #expect(D8Fit.wide("¿Dónde está?"))
}

@Test func translateOptionsComeFromTheOtherLanguages() throws {
    let corpus = buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"))
    let system = try createSystem("en", ["fr", "es", "it"], [], now: 0)
    let item = try #require(corpus.items.first { it in Set(["fr", "es", "it"].compactMap { it.form($0) }).count == 3 })
    var ex = Exercise(kind: .choose, itemId: item.id, lang: "es", root: "en", prompt: item.form("en") ?? "", promptLang: "en", answer: item.form("es")!, answerLang: "es")
    ex.options = [item.form("es")!, "uno", "dos", "tres"]
    var rng = Rng(seed: 7)
    let out = crossLanguageOptions(ex, item, system, &rng)
    let options = try #require(out.options)
    #expect(options.count == 4)
    #expect(Set(options).count == 4)
    #expect(options.contains(item.form("es")!))
    #expect(options.contains(item.form("fr")!))
    #expect(options.contains(item.form("it")!))
    #expect(out.optionLangs?[item.form("fr")!] == "fr")
    #expect(out.optionLangs?[item.form("es")!] == "es")
}

@Test func singleLanguageSystemsKeepSameLanguageOptions() throws {
    let corpus = buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"))
    let system = try createSystem("en", ["es"], [], now: 0)
    let item = try #require(corpus.items.first { $0.form("es") != nil })
    var ex = Exercise(kind: .choose, itemId: item.id, lang: "es", root: "en", prompt: "x", promptLang: "en", answer: item.form("es")!, answerLang: "es")
    ex.options = [item.form("es")!, "uno", "dos", "tres"]
    var rng = Rng(seed: 7)
    let out = crossLanguageOptions(ex, item, system, &rng)
    #expect(out.options == ex.options)
    #expect(out.optionLangs == nil)
}

@Test func italianAndFrenchArticlesFollowTheNoun() {
    #expect(Lang.contextualArticle("it", "m", "zero") == "lo")
    #expect(Lang.contextualArticle("it", "m", "studente") == "lo")
    #expect(Lang.contextualArticle("it", "m", "gnomo") == "lo")
    #expect(Lang.contextualArticle("it", "m", "amico") == "l'")
    #expect(Lang.contextualArticle("it", "f", "acqua") == "l'")
    #expect(Lang.contextualArticle("it", "m", "libro") == nil)
    #expect(Lang.contextualArticle("it", "m", "sole") == nil)
    #expect(Lang.contextualArticle("fr", "f", "eau") == "l'")
    #expect(Lang.contextualArticle("es", "f", "agua") == "el")
    #expect(Lang.contextualArticle("es", "f", "casa") == nil)
}

@Test func articleWordMatchesTheWebEngine() {
    #expect(Lang.articleWord("it", "m", "libro") == "il")
    #expect(Lang.articleWord("it", "m", "zero") == "lo")
    #expect(Lang.articleWord("it", "f", "acqua") == "l'")
    #expect(Lang.articleWord("it", "m", "hotel") == "il")
    #expect(Lang.articleWord("fr", "m", "homme") == "l'")
    #expect(Lang.articleWord("fr", "m", "haricot") == "le")
    #expect(Lang.articleWord("es", "f", "agua") == "el")
    #expect(Lang.articleWord("de", "f", "Kirche") == "die")
    #expect(Lang.articleWord("en", "m", "x") == nil)
}

@Test func flagMissCountersSurviveAReload() {
    var st = EngineState()
    st = FlagMisses.recording(st, "fr")
    st = FlagMisses.recording(st, "fr")
    st = FlagMisses.recording(st, "it")
    let reloaded = EngineState(js: st.js)
    #expect(FlagMisses.count(reloaded, "fr") == 2)
    #expect(FlagMisses.count(reloaded, "it") == 1)
    #expect(FlagMisses.count(reloaded, "es") == 0)
}

@Test func namelessFlagMissLeavesTheWordUnratedAndCounts() {
    let pairs = [LangWord(lang: "fr", word: "nuit"), LangWord(lang: "es", word: "noche"), LangWord(lang: "it", word: "notte")]
    var st = EngineState()
    for _ in 0..<FlagMisses.hitsToHideName { st = FlagMisses.recordingHit(st, "it") }
    #expect(!FlagMisses.showsName(st, "it") && FlagMisses.showsName(st, "fr"))
    let out = FlagMisses.gradeMatch(pairs, ["fr": "it", "it": "fr", "es": "es"], st)
    #expect(out.ratings.first { $0.lang == "fr" }?.rating == nil)
    #expect(out.ratings.first { $0.lang == "it" }?.rating == 1)
    #expect(out.ratings.first { $0.lang == "es" }?.rating == 3)
    #expect(FlagMisses.count(out.state, "it") == 1)
    #expect(FlagMisses.showsName(out.state, "it"))
}

@Test func namedFlagsGradeLikeGradeMatch() {
    let pairs = [LangWord(lang: "fr", word: "nuit"), LangWord(lang: "es", word: "noche"), LangWord(lang: "it", word: "notte")]
    for assign in [["fr": "fr", "es": "es", "it": "it"], ["fr": "es", "es": "fr", "it": "it"], ["fr": "it", "es": "fr", "it": "es"]] {
        let plain = gradeMatch(pairs, assign).map { $0.correct ? 3 : 1 }
        let flags = FlagMisses.gradeMatch(pairs, assign, EngineState()).ratings.map { $0.rating }
        #expect(flags == plain.map { Optional($0) })
    }
}

@Test func flagMatchGradingMatchesTheWebGolden() throws {
    struct Case: Decodable {
        let name: String
        let hits: [String: Int]
        let misses: [String: Int]
        let assign: [String: String]
    }
    func fixture(_ name: String) throws -> Data {
        let url = try #require(Bundle.module.url(forResource: name, withExtension: "json", subdirectory: "Fixtures/lang"))
        return try Data(contentsOf: url)
    }
    let cases = try JSONDecoder().decode([Case].self, from: fixture("flag-match-cases"))
    let golden = try JSONDecoder().decode([[String]].self, from: fixture("flag-match-golden"))
    #expect(cases.count == golden.count)
    let langs = ["fr", "es", "it"]
    let pairs = langs.map { LangWord(lang: $0, word: "w-\($0)") }
    func table(_ m: [String: Int]) -> JSValue { .object(JSObject(m.sorted { $0.key < $1.key }.map { ($0.key, .number(Double($0.value))) })) }
    func render(_ v: JSValue?) -> String {
        guard let o = v?.object else { return "" }
        return o.keys.sorted().map { "\($0)=\(Int(o[$0]?.number ?? 0))" }.joined(separator: ",")
    }
    for (c, want) in zip(cases, golden) {
        var st = EngineState()
        if !c.hits.isEmpty { st.settingsExtra["flagHits"] = table(c.hits) }
        if !c.misses.isEmpty { st.settingsExtra["flagMisses"] = table(c.misses) }
        let out = FlagMisses.gradeMatch(pairs, c.assign, st)
        let ratings = langs.map { l in "\(l)=\(out.ratings.first { $0.lang == l }?.rating.map(String.init) ?? "none")" }.joined(separator: ",")
        let shows = langs.map { "\($0)=\(FlagMisses.showsName(out.state, $0))" }.joined(separator: ",")
        let got = [c.name, ratings, render(out.state.settingsExtra["flagHits"]), render(out.state.settingsExtra["flagMisses"]), shows]
        #expect(got == want, "\(c.name)")
    }
}

@Test func flagCountersFromTwoDevicesBothSurviveTheMerge() {
    var phone = EngineState()
    phone = FlagMisses.recordingHit(phone, "fr")
    phone = FlagMisses.recordingHit(phone, "fr")
    phone = FlagMisses.recording(phone, "it")
    var ipad = EngineState()
    ipad = FlagMisses.recordingHit(ipad, "es")
    ipad = FlagMisses.recordingHit(ipad, "fr")
    ipad = FlagMisses.recording(ipad, "de")
    for merged in [mergeState(phone, ipad), mergeState(ipad, phone)] {
        #expect(FlagMisses.hits(merged, "fr") == 2)
        #expect(FlagMisses.hits(merged, "es") == 1)
        #expect(FlagMisses.count(merged, "it") == 1)
        #expect(FlagMisses.count(merged, "de") == 1)
    }
    let roundTrip = mergeState(EngineState(js: phone.js), EngineState(js: ipad.js))
    #expect(FlagMisses.hits(roundTrip, "es") == 1 && FlagMisses.count(roundTrip, "it") == 1)
}

@Test func aMissOnOneDeviceBeatsStaleHitsFromAnother() {
    var stale = EngineState()
    for _ in 0..<3 { stale = FlagMisses.recordingHit(stale, "it") }
    var fresh = stale
    fresh = FlagMisses.recording(fresh, "it")
    #expect(!FlagMisses.showsName(stale, "it"))
    #expect(FlagMisses.showsName(fresh, "it"))
    for merged in [mergeState(stale, fresh), mergeState(fresh, stale)] {
        #expect(FlagMisses.count(merged, "it") == 1)
        #expect(FlagMisses.hits(merged, "it") == 0)
        #expect(FlagMisses.showsName(merged, "it"))
    }
    var later = fresh
    later = FlagMisses.recordingHit(later, "it")
    let tie = mergeState(fresh, later)
    #expect(FlagMisses.count(tie, "it") == 1 && FlagMisses.hits(tie, "it") == 1)
}

@Test func flagMergeMatchesTheWebGolden() throws {
    let url = try #require(Bundle.module.url(forResource: "flag-merge-golden", withExtension: "json", subdirectory: "Fixtures/lang"))
    let root = try #require(JSONSerialization.jsonObject(with: Data(contentsOf: url)) as? [String: Any])
    func settings(_ side: Any?) -> JSObject {
        let side = side as? [String: [String: Int]] ?? [:]
        return JSObject(side.keys.sorted().map { k in (k, .object(JSObject((side[k] ?? [:]).sorted { $0.key < $1.key }.map { ($0.key, .number(Double($0.value))) }))) })
    }
    func ints(_ v: JSValue?) -> [String: Int] {
        var out: [String: Int] = [:]
        for k in v?.object?.keys ?? [] { out[k] = Int(v?.object?[k]?.number ?? 0) }
        return out
    }
    func merged(_ sides: [JSObject]) -> JSObject {
        sides.dropFirst().reduce(sides[0]) { acc, next in
            var out = JSObject()
            FlagMisses.mergeSynced(&out, acc, next)
            return out
        }
    }
    func orders(_ xs: [JSObject]) -> [[JSObject]] {
        xs.count <= 1 ? [xs] : xs.indices.flatMap { i in orders(Array(xs[..<i] + xs[(i + 1)...])).map { [xs[i]] + $0 } }
    }
    let cases = [root] + (root["cases"] as? [[String: Any]] ?? [])
    #expect(cases.count == 4)
    for c in cases {
        let want = c["synced"] as? [String: [String: Int]] ?? [:]
        let sides = ["a", "b", "c"].compactMap { c[$0] }.map(settings)
        for order in orders(sides) {
            let out = merged(order)
            #expect(ints(out["flagHits"]) == want["flagHits"] ?? [:], "\(c["name"] ?? "root")")
            #expect(ints(out["flagMisses"]) == want["flagMisses"] ?? [:], "\(c["name"] ?? "root")")
        }
    }
    #expect((root["synced"] as? [String: [String: Int]])?["flagHits"]?["it"] == 0)
}

@Test func frenchHAspireBlocksElision() {
    #expect(Lang.isHAspire("haricot") && Lang.isHAspire("haricots") && Lang.isHAspire("hiboux"))
    #expect(Lang.isHAspire("Homard") && Lang.isHAspire(" haut de gamme"))
    #expect(!Lang.isHAspire("homme") && !Lang.isHAspire("heure") && !Lang.isHAspire("hôtels"))
    #expect(Lang.isHAspire("hot-dog") && Lang.isHAspire("haut-parleur") && Lang.isHAspire("hors-d'œuvre") && !Lang.isHAspire("hallucination"))
    #expect(Lang.articleWord("fr", "m", "haricot") == "le" && Lang.articleWord("fr", "f", "hache") == "la")
    #expect(Lang.articleWord("fr", "m", "homme") == "l'" && Lang.articleWord("fr", "f", "heure") == "l'")
}

@Test func aStreakShowsOnlyThroughTheDayAfterTheLastStudy() {
    let utc = TimeZone(identifier: "UTC")!
    let day = 86_400_000.0
    let monday = 1_761_523_200_000.0
    var st = EngineState()
    st.streak = 6
    st.lastStudyDay = dayKey(monday, tz: utc)
    #expect(liveStreak(st, now: monday + 3_600_000, tz: utc) == 6)
    #expect(liveStreak(st, now: monday + day + 82_800_000, tz: utc) == 6)
    #expect(liveStreak(st, now: monday + 2 * day + 60_000, tz: utc) == 0)
    #expect(liveStreak(EngineState(), now: monday, tz: utc) == 0)
}

@Test func aStreakSurvivesTheShortSpringForwardDay() throws {
    let ny = try #require(TimeZone(identifier: "America/New_York"))
    var cal = Calendar(identifier: .gregorian)
    cal.timeZone = ny
    let studied = try #require(cal.date(from: DateComponents(year: 2026, month: 3, day: 8, hour: 12)))
    let afterMidnight = try #require(cal.date(from: DateComponents(year: 2026, month: 3, day: 9, hour: 0, minute: 30)))
    var st = EngineState()
    st.streak = 5
    st.lastStudyDay = dayKey(studied.timeIntervalSince1970 * 1000, tz: ny)
    #expect(liveStreak(st, now: afterMidnight.timeIntervalSince1970 * 1000, tz: ny) == 5)
}

@Test func reminderForecastsDropALapsedStreak() {
    let utc = TimeZone(identifier: "UTC")!
    let monday = 1_761_523_200_000.0
    var st = EngineState()
    st.streak = 8
    st.lastStudyDay = dayKey(monday, tz: utc)
    let tuesday = Date(timeIntervalSince1970: (monday + 86_400_000 + 18 * 3_600_000) / 1000)
    let thursday = Date(timeIntervalSince1970: (monday + 3 * 86_400_000) / 1000)
    let friday = Date(timeIntervalSince1970: (monday + 4 * 86_400_000) / 1000)
    #expect(ReminderPlan.streak([st, EngineState()], at: tuesday, tz: utc) == 8)
    #expect(ReminderPlan.streak([st], at: thursday, tz: utc) == 8)
    #expect(ReminderPlan.streak([st], at: friday, tz: utc) == 0)
    let due = [(due: monday, label: Optional("nuit"))]
    #expect(ReminderPlan.forecast(due: due, at: friday, streak: ReminderPlan.streak([st], at: friday, tz: utc)).streak == 0)
    #expect(ReminderPlan.forecast(due: due, at: tuesday, streak: ReminderPlan.streak([st], at: tuesday, tz: utc)).streak == 8)
}

@Test func theHundredDayGoalCountsDownAndHolds() {
    #expect(StreakGoal(streak: 6) == StreakGoal(streak: 6.0))
    let six = StreakGoal(streak: 6)
    #expect(six.day == 6 && six.left == 94 && !six.reached && abs(six.fraction - 0.06) < 1e-9)
    let zero = StreakGoal(streak: 0)
    #expect(zero.day == 0 && zero.left == 100)
    let done = StreakGoal(streak: 130)
    #expect(done.reached && done.left == 0 && done.fraction == 1 && done.day == 130)
}

@Test func theHundredDayGoalTurnsOverAtDay100AndSurvivesBadNumbers() {
    let ninetyNine = StreakGoal(streak: 99)
    #expect(ninetyNine.day == 99 && ninetyNine.left == 1 && !ninetyNine.reached && abs(ninetyNine.fraction - 0.99) < 1e-9)
    let hundred = StreakGoal(streak: 100)
    #expect(hundred.day == 100 && hundred.left == 0 && hundred.reached && hundred.fraction == 1)
    for bad in [Double.nan, .infinity, -.infinity, -4] {
        let g = StreakGoal(streak: bad)
        #expect(g.day == 0 && g.left == 100 && !g.reached && g.fraction == 0)
    }
    var st = EngineState()
    st.streak = .nan
    st.lastStudyDay = dayKey(1_761_566_400_000, tz: TimeZone(identifier: "UTC")!)
    #expect(ReminderPlan.streak([st], at: Date(timeIntervalSince1970: 1_761_566_400), tz: TimeZone(identifier: "UTC")!) == 1)
}

@Test func a311CardPlacementPileSpreadsOnceAtMost25ADay() {
    let now = 1_792_508_400_000.0
    var st = EngineState()
    for i in 0..<311 {
        var c = Card(state: "review")
        c.reps = 1
        c.stability = 3.2
        c.lastReview = now - 3 * DAY_MS
        c.due = now
        c.placed = true
        st.cards["fr:w\(i)"] = c
    }
    var seen = Card(state: "review")
    seen.reps = 2
    seen.due = now
    seen.placed = true
    st.cards["fr:seen"] = seen
    let spread = spreadingUntouchedPlaced(st, now: now)
    var perDay: [Int: Int] = [:]
    for (id, c) in spread.cards.entries where id != "fr:seen" {
        let day = Int(((c.due ?? 0) - now) / DAY_MS)
        #expect(day >= 1)
        perDay[day, default: 0] += 1
    }
    #expect(perDay.values.allSatisfy { $0 <= PLACED_PER_DAY })
    #expect(perDay.keys.filter { $0 <= PLACED_SPREAD_DAYS }.count == PLACED_SPREAD_DAYS)
    #expect(spread.cards["fr:seen"] == seen)
    #expect(spreadingUntouchedPlaced(spread, now: now + 5 * DAY_MS) == spread)
    #expect(EngineState(js: spread.js).cards["fr:w0"]?.spread == true)
}

func placedPile(_ count: Int, now: Double) -> EngineState {
    var st = EngineState()
    for i in 0..<count {
        var c = Card(state: "review")
        c.reps = 1
        c.stability = 3.2
        c.lastReview = now - 3 * DAY_MS
        c.due = now
        c.placed = true
        st.cards["fr:w\(i)"] = c
    }
    return st
}

func placedDays(_ st: EngineState, now: Double) -> [Int: Int] {
    var perDay: [Int: Int] = [:]
    for (_, c) in st.cards.entries { perDay[Int(((c.due ?? 0) - now) / DAY_MS), default: 0] += 1 }
    return perDay
}

@Test(arguments: [PLACED_PER_DAY * PLACED_SPREAD_DAYS, PLACED_PER_DAY * PLACED_SPREAD_DAYS + 1, PLACED_PER_DAY * PLACED_SPREAD_DAYS + PLACED_PER_DAY + 1])
func placedSpreadFillsEveryDayToTheCapBeforeOverflowing(count: Int) {
    let now = 1_792_508_400_000.0
    let perDay = placedDays(spreadingUntouchedPlaced(placedPile(count, now: now), now: now), now: now)
    let window = (1...PLACED_SPREAD_DAYS).map { perDay[$0] ?? 0 }
    #expect(window == Array(repeating: PLACED_PER_DAY, count: PLACED_SPREAD_DAYS))
    let overflow = count - PLACED_PER_DAY * PLACED_SPREAD_DAYS
    let late = perDay.filter { $0.key > PLACED_SPREAD_DAYS }
    #expect(late.values.reduce(0, +) == overflow)
    #expect(late.values.allSatisfy { $0 <= PLACED_PER_DAY })
    #expect(late.isEmpty || late.keys.min() == PLACED_SPREAD_DAYS + 1)
}

@Test func twoDevicesSpreadingTheSamePileAgreeAfterSync() {
    let t0 = 1_792_508_400_000.0
    let pile = placedPile(311, now: t0)
    let phone = spreadingUntouchedPlaced(pile, now: t0)
    let tablet = spreadingUntouchedPlaced(pile, now: t0 + 2 * 3_600_000)
    let onPhone = spreadingUntouchedPlaced(mergeState(phone, tablet), now: t0 + DAY_MS)
    let onTablet = spreadingUntouchedPlaced(mergeState(tablet, onPhone), now: t0 + DAY_MS)
    #expect(onPhone.cards == onTablet.cards)
    #expect(onPhone.cards.entries.allSatisfy { $0.value.spread == true })
    #expect(placedDays(onPhone, now: t0 + 2 * 3_600_000).values.allSatisfy { $0 <= PLACED_PER_DAY })
}

@Test func placedReviewsAreCappedBehindRealReviews() throws {
    let corpus = buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"))
    let utc = TimeZone(identifier: "UTC")!
    let now = 1_792_508_400_000.0
    let sys = try createSystem("en", ["fr"], [], now: now)
    let items = corpus.items.filter { $0.form("fr") != nil }.prefix(40)
    var st = EngineState()
    for (i, item) in items.enumerated() {
        var c = Card(state: "review")
        c.reps = i < 3 ? 4 : 1
        c.placed = i < 3 ? nil : true
        c.due = now - Double(40 - i) * 60_000
        st.cards[cardId("fr", item.id)] = c
    }
    let plan = planSession(sys, corpus, st, now: now, size: 40, tz: utc)
    let reviewed = plan.filter { st.cards.has(cardId($0.lang, $0.itemId)) }
    #expect(reviewed.prefix(3).map(\.itemId) == items.prefix(3).map(\.id))
    #expect(reviewed.count == 3 + PLACED_PER_DAY)
}

@Test func everyGenderedNounHasAnArticle() throws {
    let corpus = buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"))
    var checked = 0
    for item in corpus.items where item.kind == .gender {
        for (lang, g) in item.gender.entries {
            let noun = item.forms[lang] ?? ""
            #expect(Lang.articleWord(lang, g, noun) != nil, "\(item.id) \(lang) \(g)")
            checked += 1
        }
    }
    #expect(checked > 0)
    #expect(Lang.articleWord("de", "pl", "Kleider") == "die")
}

@Test func unplaceTurnsPlacedCardsBackIntoNewWords() {
    let now = 1_792_508_400_000.0
    var st = EngineState()
    for i in 0..<40 {
        var c = Card(state: "review")
        c.reps = i % 2 == 0 ? 1 : 4
        c.stability = 30
        c.lastReview = now - 3 * DAY_MS
        c.due = now + 20 * DAY_MS
        c.placed = true
        st.cards["fr:w\(i)"] = c
        st.cards["es:w\(i)"] = c
    }
    var studied = Card(state: "review")
    studied.reps = 3
    studied.stability = 30
    studied.lastReview = now - DAY_MS
    st.cards["fr:studied"] = studied
    let out = unplace(st, "fr", now: now)
    #expect(out.cards["fr:studied"] == studied)
    #expect(out.cards["es:w0"] == st.cards["es:w0"])
    #expect((0..<40).allSatisfy { !out.cards.started("fr:w\($0)") && out.cards.has("fr:w\($0)") })
    #expect(out.cards.started("fr:studied"))
    let merged = mergeState(out, st)
    #expect((0..<40).allSatisfy { !merged.cards.started("fr:w\($0)") })
    let graded = gradeCard(out, "fr", "w0", 3, now: now + 1000)
    #expect(graded.cards.started("fr:w0") && graded.cards["fr:w0"]?.reps == 1 && graded.cards["fr:w0"]?.introduced != nil)
}

@Test func matchPickRotatesAcrossSeeds() throws {
    let corpus = buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"))
    let system = LangSystem(id: "s", name: "G", root: "en", targets: ["de", "sv", "nl"], createdAt: 0)
    let ids = corpus.items.filter { isVocab($0) && $0.form("de") != nil && $0.form("sv") != nil && $0.form("nl") != nil }.prefix(40).map(\.id)
    let picks = Set((0..<30).compactMap { matchPick(Array(ids), system, corpus, inSession: [], seed: "s|2026-10-\($0)|\($0 * 3)") })
    #expect(picks.count >= 5)
    let session = Set(ids.suffix(3))
    #expect(session.contains(matchPick(Array(ids), system, corpus, inSession: session, seed: "x")!))
}

@Test func newerPlacementResetBeatsOlderHigherTier() {
    var server = LangSystem(id: "s", name: "R", root: "en", targets: ["fr", "es"], createdAt: 10, placement: ["fr": 99, "es": 3])
    server.updatedAt = 100
    var reset = server
    reset.placement = ["fr": 0]
    reset.placedAt = ["fr": 200]
    reset.updatedAt = 200
    let a = mergeSystems(SystemsDoc(systems: [server]), SystemsDoc(systems: [reset])).systems[0]
    let b = mergeSystems(SystemsDoc(systems: [reset]), SystemsDoc(systems: [server])).systems[0]
    #expect(a.placement == ["fr": 0, "es": 3])
    #expect(b.placement == a.placement)
    var tie = reset
    tie.updatedAt = 100
    tie.placement = ["fr": 4]
    tie.placedAt = nil
    #expect(mergeSystems(SystemsDoc(systems: [server]), SystemsDoc(systems: [tie])).systems[0].placement["fr"] == 99)
    var stale = server
    stale.placement = ["es": 5, "fr": 7]
    stale.placedAt = ["es": 900, "fr": 100]
    stale.updatedAt = 900
    let m = mergeSystems(mergeSystems(SystemsDoc(systems: [server]), SystemsDoc(systems: [reset])), SystemsDoc(systems: [stale])).systems[0]
    #expect(m.placement == ["fr": 0, "es": 5])
}

@Test func placementWithoutPlacedCardsIsStale() {
    let system = LangSystem(id: "s", name: "R", root: "en", targets: ["fr", "es"], createdAt: 0, placement: ["fr": 99, "es": 3])
    var st = EngineState()
    var c = Card(state: "review")
    c.placed = true
    st.cards["es:w1"] = c
    st.cards["fr:w1"] = Card(state: "new")
    let corpus = buildLangCorpus(core: try! langFixture("core"), cognates: try! langFixture("cognates"), phrases: try! langFixture("phrases"), layers: try! langFixture("layers"))
    #expect(stalePlacements(system, st, corpus) == ["fr"])
    #expect(stalePlacements(system, EngineState(), corpus).isEmpty)
    st.cards["fr:w2"] = c
    #expect(stalePlacements(system, st, corpus).isEmpty)
}

@Test func placementNewerThanLocalStudyWaitsForPlacedCards() {
    var system = LangSystem(id: "s", name: "R", root: "en", targets: ["fr"], createdAt: 0, placement: ["fr": 99])
    var st = EngineState()
    var c = Card(state: "review")
    c.lastReview = 500
    st.cards["fr:w1"] = c
    let corpus = buildLangCorpus(core: try! langFixture("core"), cognates: try! langFixture("cognates"), phrases: try! langFixture("phrases"), layers: try! langFixture("layers"))
    system.placedAt = ["fr": 900]
    #expect(stalePlacements(system, st, corpus).isEmpty)
    system.placedAt = ["fr": 500]
    #expect(stalePlacements(system, st, corpus) == ["fr"])
    system.placedAt = ["fr": 100]
    #expect(stalePlacements(system, st, corpus) == ["fr"])
    st.cards["fr:w1"] = Card(state: "new")
    #expect(stalePlacements(system, st, corpus).isEmpty)
    system.placedAt = nil
    #expect(stalePlacements(system, st, corpus) == ["fr"])
}

@Test func longPhrasesShrinkToFitWordTiles() {
    #expect(D8Fit.wraps("einen Moment, bitte"))
    #expect(D8Fit.wraps("もう一度言ってください"))
    #expect(!D8Fit.wraps("Straße"))
    #expect(D8Fit.tileFont("ja bitte", side: 190) > D8Fit.tileFont("einen Moment, bitte", side: 190))
    let side: CGFloat = 190
    for phrase in ["parlez lentement, s'il vous plaît", "говорите медленнее, пожалуйста", "क्या आप मेरी मदद कर सकते हैं?", "もう一度言ってください", "kannst du das wiederholen?"] {
        let font = D8Fit.tileFont(phrase, side: side)
        #expect(font >= side * 0.085, "\(phrase) at \(font)")
        #expect(font < side * 0.2, "\(phrase) at \(font)")
    }
}

@Test func pickThenCheckGradesTheCheckedOption() {
    var ex = Exercise(kind: .choose, itemId: "night", lang: "es", root: "en", prompt: "night", promptLang: "en", answer: "noche", answerLang: "es")
    ex.options = ["noche", "nuit", "notte", "día"]
    ex.optionLangs = ["noche": "es", "nuit": "fr", "notte": "it", "día": "es"]
    #expect(choiceGrade(ex, picked: "noche", slow: false) == ChoiceGrade(rating: 3, slip: nil))
    #expect(choiceGrade(ex, picked: "noche", slow: true) == ChoiceGrade(rating: 2, slip: nil))
    #expect(choiceGrade(ex, picked: "día", slow: false) == ChoiceGrade(rating: 1, slip: nil))
}

@Test func crossLanguageDistractorRatesAgainAndBringsTheNameBack() {
    var ex = Exercise(kind: .choose, itemId: "night", lang: "es", root: "en", prompt: "night", promptLang: "en", answer: "noche", answerLang: "es")
    ex.options = ["noche", "nuit", "notte"]
    ex.optionLangs = ["noche": "es", "nuit": "fr", "notte": "it"]
    let grade = choiceGrade(ex, picked: "nuit", slow: false)
    #expect(grade == ChoiceGrade(rating: 1, slip: "fr"))
    var st = EngineState()
    for _ in 0..<FlagMisses.hitsToHideName { st = FlagMisses.recordingHit(st, "fr") }
    #expect(!FlagMisses.showsName(st, "fr"))
    st = FlagMisses.recording(st, grade.slip!)
    #expect(FlagMisses.showsName(st, "fr"))
    #expect(FlagMisses.count(st, "fr") == 1)
}

@Test func acceptedAlternativesGradeRightWithoutOptionLanguages() {
    var ex = Exercise(kind: .choose, itemId: "car", lang: "es", root: "en", prompt: "car", promptLang: "en", answer: "coche", answerLang: "es")
    ex.accept = ["coche", "carro"]
    ex.options = ["carro", "casa", "perro"]
    #expect(choiceGrade(ex, picked: "carro", slow: false) == ChoiceGrade(rating: 3, slip: nil))
    #expect(choiceGrade(ex, picked: "casa", slow: false) == ChoiceGrade(rating: 1, slip: nil))
}

@Test func todayWordsMatchesWhatLessonsCanServeToday() throws {
    let corpus = buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"))
    let utc = TimeZone(identifier: "UTC")!
    let now = 1_792_508_400_000.0
    let sys = try createSystem("en", ["fr"], [], now: now)
    let items = corpus.items.filter { $0.form("fr") != nil }.prefix(40)
    var st = EngineState()
    for (i, item) in items.enumerated() {
        var c = Card(state: "review")
        c.reps = i < 3 ? 4 : 1
        c.placed = i < 3 ? nil : true
        c.due = i < 38 ? now - 60_000 : now + DAY_MS
        st.cards[cardId("fr", item.id)] = c
    }
    let words = todayWords(sys, corpus, st, now: now, tz: utc)
    #expect(words.due == 3 + PLACED_PER_DAY)
    #expect(words.new <= langNewLeft(sys, st, now: now, tz: utc))
    let served = planSession(sys, corpus, st, now: now, size: 1_000, tz: utc).filter { !st.cards.started(cardId($0.lang, $0.itemId)) }.count
    #expect(words.new == served)
}

@Test func todayWordsCountsOnlyNewWordsALessonCanReach() throws {
    let corpus = buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"))
    let utc = TimeZone(identifier: "UTC")!
    let now = 1_792_508_400_000.0
    var sys = try createSystem("en", ["fr"], [], now: now)
    sys.placement["fr"] = 1_000
    let words = todayWords(sys, corpus, EngineState(), now: now, tz: utc)
    let served = planSession(sys, corpus, EngineState(), now: now, size: 1_000, tz: utc).count
    #expect(words.new == served)
    #expect(words.new < langNewLeft(sys, EngineState(), now: now, tz: utc))
    #expect(words.lessons == (words.words + SessionMix.roundSize - 1) / SessionMix.roundSize)
}

@Test(arguments: [(0, 0), (1, 1), (14, 1), (15, 2), (153, 11)])
func lessonsRoundUpToWholeLessons(words: Int, lessons: Int) {
    #expect(TodayWords(due: words, new: 0).lessons == lessons)
}

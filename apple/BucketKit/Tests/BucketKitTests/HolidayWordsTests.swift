import Foundation
import Testing
@testable import BucketKit

@Suite struct SeasonTests {
    var calendar: Calendar {
        var c = Calendar(identifier: .gregorian)
        c.timeZone = TimeZone(identifier: "America/New_York")!
        return c
    }

    func day(_ y: Int, _ m: Int, _ d: Int, hour: Int = 12) -> Date {
        calendar.date(from: DateComponents(year: y, month: m, day: d, hour: hour))!
    }

    @Test func holidaysRunFromDecemberFirstToJanuarySixth() {
        #expect(Season.at(day(2026, 11, 30, hour: 23), calendar: calendar) == .plain)
        #expect(Season.at(day(2026, 12, 1, hour: 0), calendar: calendar) == .holidays)
        #expect(Season.at(day(2026, 12, 25), calendar: calendar) == .holidays)
        #expect(Season.at(day(2027, 1, 6, hour: 23), calendar: calendar) == .holidays)
        #expect(Season.at(day(2027, 1, 7, hour: 0), calendar: calendar) == .plain)
        #expect(Season.at(day(2027, 7, 4), calendar: calendar) == .plain)
    }

    @Test func greetingTurnsToNewYearOnDecemberThirtyFirst() {
        #expect(Season.greeting(day(2026, 12, 30), calendar: calendar) == .holidays)
        #expect(Season.greeting(day(2026, 12, 31), calendar: calendar) == .newYear)
        #expect(Season.greeting(day(2027, 1, 3), calendar: calendar) == .newYear)
        #expect(Season.greeting(day(2027, 2, 1), calendar: calendar) == nil)
    }

    @Test func greetingKeyFollowsTheDate() {
        let cases: [(Date, String?)] = [
            (day(2026, 12, 1), "hol-happy-holidays"),
            (day(2026, 12, 30, hour: 23), "hol-happy-holidays"),
            (day(2026, 12, 31, hour: 0), "hol-happy-new-year"),
            (day(2027, 1, 6, hour: 23), "hol-happy-new-year"),
            (day(2027, 1, 7), nil),
            (day(2026, 11, 30), nil),
        ]
        for (date, id) in cases {
            #expect(Season.greeting(date, calendar: calendar).map(HolidayWords.greetingId) == id, "\(date)")
        }
    }

    @Test func launchArgumentParsesToNoonOfThatDay() throws {
        let date = try #require(Season.date(argument: "2026-12-20", calendar: calendar))
        let c = calendar.dateComponents([.year, .month, .day, .hour], from: date)
        #expect(c.year == 2026 && c.month == 12 && c.day == 20 && c.hour == 12)
        #expect(Season.date(argument: "2026-13-01", calendar: calendar) == nil)
        #expect(Season.date(argument: "december", calendar: calendar) == nil)
        #expect(Season.date(argument: nil, calendar: calendar) == nil)
    }
}

@Suite struct HolidayWordsTests {
    static let repo = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
    static let bundled = repo.appending(path: "apple/Shared/Corpus/lang-holiday.json")
    static let authored = repo.appending(path: "learning/app/polingual/holiday.json")
    static let modern = ["en", "es", "fr", "it", "pt", "de", "nl", "sv", "pl", "fi", "cs", "tr", "id", "vi", "ru", "el", "ar", "hi", "he", "fa", "zh", "ko", "ja", "th", "ta"]
    let now = 1_797_000_000_000.0

    func corpus() throws -> LangCorpus {
        let holiday = try JSON.parse(Data(contentsOf: Self.bundled))
        return buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"), holiday: holiday)
    }

    @Test func appCopyMatchesTheAuthoredFile() throws {
        guard FileManager.default.fileExists(atPath: Self.authored.path) else { return }
        #expect(try Data(contentsOf: Self.bundled) == Data(contentsOf: Self.authored))
    }

    @Test func everyAppLanguageHasThirtyWords() throws {
        let c = try corpus()
        #expect(c.holiday.count == 30)
        for lang in Self.modern {
            #expect(HolidayWords.items(c, root: "en", lang: lang).count == 30, "\(lang)")
        }
        for lang in Lang.info.keys where !Self.modern.contains(lang) {
            #expect(HolidayWords.items(c, root: "en", lang: lang).count >= 15, "\(lang)")
        }
        #expect(Set(c.holiday.map(\.id)).count == c.holiday.count)
        #expect(c.holiday.allSatisfy { $0.category == HolidayWords.category && $0.id.hasPrefix("hol-") })
        #expect(c.holiday.filter { $0.kind == .phrase }.count == 5)
    }

    @Test func holidayWordsStayOutOfTheMainCourse() throws {
        let c = try corpus()
        #expect(!c.items.contains { $0.category == HolidayWords.category })
        #expect(c.byId["hol-snowman"]?.form("de") == "Schneemann")
        #expect(c.byId["hol-snowman"]?.readings["ja"]?.roman == "yukidaruma")
        #expect(HolidayWords.greeting(c, lang: "es", kind: .holidays) == "felices fiestas")
        #expect(HolidayWords.greeting(c, lang: "es", kind: .newYear) == "feliz Año Nuevo")
    }

    @Test func everyModernLanguageHasBothGreetings() throws {
        let c = try corpus()
        for lang in Self.modern {
            #expect(HolidayWords.greeting(c, lang: lang, kind: .holidays) != nil, "\(lang)")
            #expect(HolidayWords.greeting(c, lang: lang, kind: .newYear) != nil, "\(lang)")
        }
        #expect(HolidayWords.greeting(c, lang: "ja", kind: .holidays) == "よいお年を")
        #expect(HolidayWords.greeting(c, lang: "he", kind: .holidays) == "חגים שמחים")
    }

    @Test func roundIntroducesHolidayWordsInTheChosenLanguage() throws {
        let c = try corpus()
        let sys = try createSystem("en", ["es", "fr"], [], now: now)
        let q = HolidayWords.queue(sys, lang: "es", c, EngineState(), now: now)
        let intros = q.filter { $0.stage == .intro }
        #expect(intros.count == BandStudy.newPerRound)
        #expect(q.allSatisfy { $0.lang == "es" && $0.itemId.hasPrefix("hol-") })
        #expect(HolidayWords.queue(sys, lang: "ja", c, EngineState(), now: now).isEmpty)
    }

    @Test func gradedWordsCountAsStarted() throws {
        let c = try corpus()
        let sys = try createSystem("en", ["fr"], [], now: now)
        var state = EngineState()
        for e in HolidayWords.queue(sys, lang: "fr", c, state, now: now) where e.stage == .check {
            state = gradeCard(state, "fr", e.itemId, 3, now: now, tz: "UTC")
        }
        let p = HolidayWords.progress(sys, lang: "fr", c, state)
        #expect(p.started == BandStudy.newPerRound)
        #expect(p.total == 30)
        let next = HolidayWords.queue(sys, lang: "fr", c, state, now: now)
        #expect(next.filter { $0.stage == .intro }.allSatisfy { e in !state.cards.started(cardId("fr", e.itemId)) })
    }

    @Test func holidayChoicesComeFromTheHolidaySet() throws {
        let c = try corpus()
        let item = try #require(c.byId["hol-candle"])
        var rng = Rng(seed: 7)
        let options = distractors(c, item, "es", "en", &rng)
        let holidayForms = Set(c.holiday.compactMap { $0.form("es") })
        #expect(options.count == 3)
        #expect(options.allSatisfy(holidayForms.contains))
    }

    @Test func holidayActivityRoundTrips() {
        let a = TodayActivity.holiday("es")
        #expect(a.ref == "activity:holiday:es")
        #expect(TodayActivity(ref: a.ref) == a)
    }
}

import Foundation
import Testing
@testable import BucketKit

@Suite struct AccountStreakDisplayTests {
    let utc = TimeZone(identifier: "UTC")!
    let day = 86_400_000.0

    func at(_ key: String) -> Double {
        let f = DateFormatter()
        f.calendar = Calendar(identifier: .gregorian)
        f.locale = Locale(identifier: "en_US_POSIX")
        f.timeZone = utc
        f.dateFormat = "yyyy-MM-dd HH"
        return f.date(from: "\(key) 12")!.timeIntervalSince1970 * 1000
    }

    func state(_ streak: Double, last: String, from: String, to: String, missing: Set<String> = [], games: [String: Int] = [:]) -> EngineState {
        var s = EngineState()
        s.streak = streak
        s.lastStudyDay = dayKey(at(last), tz: utc)
        let skip = Set(missing.map { dayKey(at($0), tz: utc) })
        var t = at(from)
        while t <= at(to) {
            let key = dayKey(t, tz: utc)
            if !skip.contains(key) { s.history[key] = DayStats(new: 0, reviews: 1) }
            t += day
        }
        var ledger = GameLedger(s)
        for (key, hits) in games { ledger.days[dayKey(at(key), tz: utc)] = hits }
        s.settingsExtra[GameLedger.key] = ledger.js
        return s
    }

    func november(_ days: [Int]) -> [String: Int] {
        Dictionary(uniqueKeysWithValues: days.map { (String(format: "2026-11-%02d", $0), 1) })
    }

    func twoSets() -> [EngineState] {
        [
            state(39, last: "2026-11-28", from: "2026-10-21", to: "2026-11-28",
                  missing: ["2026-11-05", "2026-11-19", "2026-11-21", "2026-11-22", "2026-11-25", "2026-11-27"],
                  games: november([6, 7, 8, 11, 15, 16, 19, 21, 22, 23, 24, 25, 27, 28])),
            state(28, last: "2026-11-24", from: "2026-10-20", to: "2026-11-19",
                  missing: ["2026-10-26", "2026-11-14"], games: november([7, 11, 23, 24])),
        ]
    }

    @Test func gameDaysAcrossSetsKeepAFortyDayStreak() {
        let sets = twoSets()
        let before = sets
        let last = LiveStreak(sets, now: at("2026-11-28"), tz: utc)
        #expect(last.days == 40 && last.countsToday)
        let pending = LiveStreak(sets, now: at("2026-11-29"), tz: utc)
        #expect(pending.days == 40 && pending.pending)
        #expect(sets == before)
        for i in sets.indices {
            var next = sets
            next[i] = markStudyDay(next[i], now: at("2026-11-29"), tz: "UTC")
            let studied = LiveStreak(next, now: at("2026-11-29"), tz: utc)
            #expect(studied.days == 41 && studied.countsToday)
        }
    }

    @Test func widgetsAndRemindersShowTheSameStreak() {
        let sets = twoSets()
        let now = Date(timeIntervalSince1970: at("2026-11-29") / 1000)
        #expect(combinedStreak(sets, now: at("2026-11-29"), tz: utc).days == 40)
        #expect(ReminderPlan.streak(sets, at: now, tz: utc) == 40)
    }

    @Test func aGameWithNoHitsAddsNoDay() {
        let one = state(1, last: "2026-11-26", from: "2026-11-26", to: "2026-11-26", games: ["2026-11-27": 0])
        #expect(LiveStreak([one], now: at("2026-11-27"), tz: utc).countsToday == false)
        let hit = state(1, last: "2026-11-26", from: "2026-11-26", to: "2026-11-26", games: ["2026-11-27": 1])
        #expect(LiveStreak([hit], now: at("2026-11-27"), tz: utc).days == 2)
    }

    @Test func aValidSavedCountKeepsItsFullLength() {
        let holes: Set<String> = ["2026-11-10", "2026-11-15", "2026-11-20"]
        let cases: [(Double, String, Set<String>)] = [
            (100, "2026-11-15", []), (300, "2026-08-21", []), (39, "2026-10-21", holes),
            (100, "2026-08-21", holes), (20, "2026-11-09", holes), (10, "2026-11-19", ["2026-11-23"]),
        ]
        for (run, from, missing) in cases {
            let s = state(run, last: "2026-11-28", from: from, to: "2026-11-28", missing: missing)
            #expect(LiveStreak([s], now: at("2026-11-28"), tz: utc).days == run)
        }
    }

    @Test func anImpossibleSavedCountAddsNothing() {
        for bad in [Double.nan, .infinity, -5, 0, 3651] {
            let s = state(bad, last: "2026-11-28", from: "2026-11-27", to: "2026-11-28")
            #expect(LiveStreak([s], now: at("2026-11-28"), tz: utc).days == 2)
        }
    }

    @Test func sixtyGameDaysKeepTheStreak() {
        var sets = twoSets()
        for i in 1...60 {
            let now = at("2026-11-28") + Double(i) * day
            sets[0] = GameLedger.finishing(sets[0], GameResult(game: "flags", hits: 3, missed: []), now: now, tz: "UTC")
            #expect(LiveStreak(sets, now: now, tz: utc).days == Double(40 + i))
        }
        #expect(GameLedger(sets[0]).days.count == GameLedger.keptDays)
    }

    @Test func savingGameDaysKeepsReviewCounts() {
        let before = twoSets()[0]
        let after = GameLedger.finishing(before, GameResult(game: "flags", hits: 3, missed: []), now: at("2026-11-29"), tz: "UTC")
        for key in before.history.keys { #expect(after.history[key] == before.history[key]) }
        let added = Set(after.history.keys).subtracting(before.history.keys)
        #expect(added == ["2026-11-19", "2026-11-21", "2026-11-22", "2026-11-25", "2026-11-27", "2026-11-29"])
        for key in added { #expect(after.history[key] == DayStats(new: 0, reviews: 0)) }
        for merged in [mergeState(before, after), mergeState(after, before)] {
            for key in after.history.keys { #expect(merged.history[key] == after.history[key]) }
        }
    }

    @Test func aMissOnlyGameSavesNoDay() {
        let before = state(1, last: "2026-11-26", from: "2026-11-26", to: "2026-11-26")
        let after = GameLedger.finishing(before, GameResult(game: "flags", hits: 0, missed: ["es:agua"]), now: at("2026-11-27"), tz: "UTC")
        #expect(after.history.keys == before.history.keys)
        #expect(after.streak == before.streak && after.lastStudyDay == before.lastStudyDay)
    }

    @Test func readingDaysCountTheSameEverywhere() {
        let s = state(1, last: "2026-11-28", from: "2026-11-20", to: "2026-11-28", missing: ["2026-11-22", "2026-11-23", "2026-11-24"])
        let reading = ["2026-11-22", "2026-11-23", "2026-11-24", "2026-11-29"]
        let now = at("2026-11-29")
        let date = Date(timeIntervalSince1970: now / 1000)
        let live = LiveStreak([s], inputDays: reading, now: now, tz: utc)
        #expect(live.days == 10 && live.countsToday)
        #expect(combinedStreak([s], inputDays: reading, now: now, tz: utc).days == 10)
        #expect(ReminderPlan.streak([s], inputDays: reading, at: date, tz: utc) == 10)
        #expect(ReminderPlan.studied([s], inputDays: reading, at: date, tz: utc))
        #expect(!ReminderPlan.studied([s], at: date, tz: utc))
    }

    @Test func readingDaysNeverShortenTheStreak() {
        let s = state(1, last: "2026-11-10", from: "2026-11-01", to: "2026-11-10", missing: ["2026-11-04", "2026-11-05"])
        let now = at("2026-11-10")
        let alone = LiveStreak([s], now: now, tz: utc).days
        #expect(alone == 8)
        #expect(LiveStreak([s], inputDays: ["2026-10-30"], now: now, tz: utc).days == alone)
    }

    @Test func syncKeepsGameDaysItPrunes() {
        func ledger(_ days: ClosedRange<Int>) -> EngineState {
            var s = EngineState()
            var l = GameLedger(s)
            for d in days { l.days["2026-11-\(d)"] = 2 }
            s.settingsExtra[GameLedger.key] = l.js
            return s
        }
        var web = ledger(1...14)
        web.history["2026-11-3"] = DayStats(new: 1, reviews: 4)
        let phone = ledger(15...28)
        for merged in [mergeState(web, phone), mergeState(phone, web)] {
            #expect(GameLedger(merged).days.count == GameLedger.keptDays)
            #expect(Set(merged.history.keys) == Set((1...28).map { "2026-11-\($0)" }))
            #expect(merged.history["2026-11-3"] == DayStats(new: 1, reviews: 4))
            #expect(merged.history["2026-11-4"] == DayStats(new: 0, reviews: 0))
            #expect(LiveStreak([merged], now: at("2026-11-28"), tz: utc).days == 28)
            let again = mergeState(merged, web)
            #expect(Set(again.history.keys) == Set(merged.history.keys))
            #expect(again.history["2026-11-3"] == DayStats(new: 1, reviews: 4))
        }
    }

    @Test func badDayKeysAreIgnored() {
        var s = state(1, last: "2026-11-28", from: "2026-11-27", to: "2026-11-28")
        s.history["99999999999999999-11-28"] = DayStats(new: 1, reviews: 0)
        s.history["12-11-28"] = DayStats(new: 1, reviews: 0)
        #expect(LiveStreak([s], now: at("2026-11-28"), tz: utc).days == 2)
    }
}

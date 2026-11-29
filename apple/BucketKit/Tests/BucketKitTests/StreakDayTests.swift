import Foundation
import Testing
@testable import BucketKit

@Suite struct StreakDayTests {
    let utc = TimeZone(identifier: "UTC")!
    let now = 1_700_000_000_000.0
    let day = 86_400_000.0

    func state(_ streak: Double, last: Double?) -> EngineState {
        var s = EngineState()
        s.streak = streak
        s.lastStudyDay = last.map { dayKey($0, tz: utc) }
        return s
    }

    @Test func aPendingDayShowsTheDayInPlay() {
        let g = StreakGoal(streak: 27, pending: true)
        #expect(g.day == 27 && g.today == 28 && g.pending)
        #expect(g.left == 73 && g.fraction == 0.27)
        #expect(StreakGoal(streak: 27).today == 27)
        let fresh = StreakGoal(streak: 0, pending: true)
        #expect(!fresh.pending && fresh.today == 0)
        let last = StreakGoal(streak: 99, pending: true)
        #expect(last.today == StreakGoal.target && last.todayReached && !last.reached)
        #expect(!StreakGoal(streak: 98, pending: true).todayReached)
    }

    @Test func theFlameLightsOnlyAfterTodayCounts() {
        #expect(!StreakGoal(streak: 28, pending: true).lit)
        #expect(StreakGoal(streak: 29).lit)
        #expect(!StreakGoal(streak: 0).lit && !StreakGoal(streak: 0, pending: true).lit)
    }

    @Test func yesterdaysStreakIsPendingUntilTodayCounts() {
        let before = LiveStreak([state(27, last: now - day)], now: now, tz: utc)
        #expect(before.days == 27 && !before.countsToday && before.pending)
        let after = LiveStreak([state(28, last: now)], now: now, tz: utc)
        #expect(after.days == 28 && after.countsToday && !after.pending)
    }

    @Test func anyLanguageStudiedTodayExtendsTheStreak() {
        let mixed = LiveStreak([state(27, last: now - day), state(3, last: now)], now: now, tz: utc)
        #expect(mixed.days == 28 && !mixed.pending)
        let staggered = LiveStreak([state(28, last: now), state(28, last: now - day)], now: now, tz: utc)
        #expect(staggered.days == 29 && !staggered.pending)
        let held = LiveStreak([state(40, last: now - 3 * day)], now: now, tz: utc)
        #expect(held.days == 40 && held.freezes == 0 && held.pending)
        let broken = LiveStreak([state(40, last: now - 4 * day)], now: now, tz: utc)
        #expect(broken.days == 0 && !broken.pending)
        #expect(!LiveStreak([], now: now, tz: utc).pending)
    }

    @Test func languagesStudiedOnDifferentDaysShareOneStreak() {
        var langs = (0..<6).map { _ in EngineState() }
        for o in 0..<39 {
            let key = dayKey(now - Double(o) * day, tz: utc)
            langs[o % 6].history[key] = DayStats(new: 1, reviews: 0)
            langs[o % 6].lastStudyDay = langs[o % 6].lastStudyDay ?? key
        }
        #expect(langs.map { liveStreak($0, now: now, tz: utc) }.max() == 1)
        let all = LiveStreak(langs, now: now, tz: utc)
        #expect(all.days == 39 && all.countsToday)
        #expect(ReminderPlan.streak(langs, at: Date(timeIntervalSince1970: now / 1000), tz: utc) == 39)
    }

    @Test func aStoredCounterCoversDaysMissingFromHistory() {
        var s = state(39, last: now)
        for o in 0..<4 { s.history[dayKey(now - Double(o) * day, tz: utc)] = DayStats(new: 1, reviews: 0) }
        #expect(LiveStreak([s], now: now, tz: utc).days == 39)
    }

    @Test func aMergedCounterCannotFillAGapThatHistoryRecords() {
        var merged = state(39, last: now)
        merged.history[dayKey(now, tz: utc)] = DayStats(new: 1, reviews: 0)
        merged.history[dayKey(now - 5 * day, tz: utc)] = DayStats(new: 1, reviews: 0)
        #expect(LiveStreak([merged], now: now, tz: utc).days == 1)
    }

    @Test func theUnionUsesTheLearnersDayBoundary() {
        let ny = TimeZone(identifier: "America/New_York")!
        let lateEvening = now - 3 * 3_600_000
        var a = EngineState()
        a.lastStudyDay = dayKey(lateEvening - day, tz: ny)
        a.streak = 3
        var b = EngineState()
        b.lastStudyDay = dayKey(lateEvening, tz: ny)
        b.streak = 1
        b.history[dayKey(lateEvening, tz: ny)] = DayStats(new: 1, reviews: 0)
        let s = LiveStreak([a, b], now: lateEvening, tz: ny)
        #expect(s.days == 4 && s.countsToday)
    }

    func studied(_ offsets: [Double]) -> EngineState {
        var s = EngineState()
        for o in offsets { s.history[dayKey(now - o * day, tz: utc)] = DayStats(new: 1, reviews: 0) }
        s.lastStudyDay = offsets.min().map { dayKey(now - $0 * day, tz: utc) }
        return s
    }

    @Test func freezesLeftFollowTheLongestStreak() {
        let fresh = LiveStreak([studied([1, 2, 3])], now: now, tz: utc)
        #expect(fresh.days == 3 && fresh.freezes == 2)
        let oneMissed = LiveStreak([studied([2, 3, 4])], now: now, tz: utc)
        #expect(oneMissed.days == 3 && oneMissed.freezes == 1 && oneMissed.pending)
        let mixed = LiveStreak([studied([0, 2, 3, 4]), studied([0])], now: now, tz: utc)
        #expect(mixed.days == 4 && mixed.freezes == 1 && mixed.countsToday)
        let gone = LiveStreak([studied([4, 5])], now: now, tz: utc)
        #expect(gone.days == 0 && gone.freezes == nil)
        #expect(LiveStreak([state(27, last: now - day)], now: now, tz: utc).freezes == 2)
    }
}

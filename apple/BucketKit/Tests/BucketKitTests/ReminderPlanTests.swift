import Foundation
import Testing
@testable import BucketKit

@Suite struct ReminderPlanTests {
    var cal: Calendar {
        var c = Calendar(identifier: .gregorian)
        c.timeZone = TimeZone(identifier: "America/New_York")!
        return c
    }

    func at(_ day: Int, _ hour: Int, _ minute: Int = 0) -> Date {
        cal.date(from: DateComponents(year: 2026, month: 10, day: day, hour: hour, minute: minute))!
    }

    @Test func firesTodayWhenNotYetStudiedAndStillAhead() {
        let d = ReminderPlan.fireDates(now: at(21, 9), minute: 19 * 60, lastStudy: at(20, 19), calendar: cal)
        #expect(d.first == at(21, 19))
    }

    @Test func skipsTodayAfterStudying() {
        let d = ReminderPlan.fireDates(now: at(21, 9), minute: 19 * 60, lastStudy: at(21, 8), calendar: cal)
        #expect(d.first == at(22, 19))
    }

    @Test func atMostOnePerDay() {
        let d = ReminderPlan.fireDates(now: at(21, 9), minute: 19 * 60, lastStudy: at(21, 8), calendar: cal)
        #expect(Set(d.map { cal.startOfDay(for: $0) }).count == d.count)
    }

    @Test func goesQuietAWeekAfterTheLastOpen() {
        let d = ReminderPlan.fireDates(now: at(21, 9), minute: 19 * 60, lastStudy: at(16, 19), calendar: cal)
        #expect(d.count == 7)
        #expect(d.allSatisfy { $0 < at(28, 0) })
    }

    @Test func aLapsedUserWhoOpensTheAppGetsRemindersAgain() {
        let d = ReminderPlan.fireDates(now: at(21, 9), minute: 19 * 60, lastStudy: at(1, 19), calendar: cal)
        #expect(d.first == at(21, 19))
    }

    @Test func saverFiresAtTenThisEveningWhenNothingIsDone() {
        let a = ReminderPlan.riskAlerts(now: at(21, 9), streak: 5, studiedToday: false, calendar: cal)
        #expect(a == [RiskAlert(date: at(21, 22), streak: 5)])
    }

    @Test func saverMovesToTomorrowOnceTodayIsDone() {
        let a = ReminderPlan.riskAlerts(now: at(21, 9), streak: 5, studiedToday: true, calendar: cal)
        #expect(a == [RiskAlert(date: at(22, 22), streak: 5)])
    }

    @Test func saverStaysSilentWithNoStreakOrAfterTen() {
        #expect(ReminderPlan.riskAlerts(now: at(21, 9), streak: 0, studiedToday: false, calendar: cal).isEmpty)
        #expect(ReminderPlan.riskAlerts(now: at(21, 22, 30), streak: 5, studiedToday: false, calendar: cal).isEmpty)
    }

    @Test func returnFiresTwentyThreeAndAHalfHoursAfterTheLastSession() {
        let a = ReminderPlan.returnAlert(now: at(21, 11), lastStudy: at(21, 10), streak: 4, calendar: cal)
        #expect(a == RiskAlert(date: at(22, 9, 30), streak: 4))
        #expect(ReminderPlan.returnAlert(now: at(21, 9), lastStudy: at(21, 8), streak: 4, calendar: cal) == RiskAlert(date: at(22, 8), streak: 4))
        #expect(ReminderPlan.returnAlert(now: at(21, 23), lastStudy: at(21, 22), streak: 4, calendar: cal) == RiskAlert(date: at(23, 8), streak: 4))
        #expect(ReminderPlan.returnAlert(now: at(23, 9), lastStudy: at(21, 8), streak: 4) == nil)
        #expect(ReminderPlan.returnAlert(now: at(21, 9), lastStudy: at(21, 8), streak: 0) == nil)
        #expect(ReminderPlan.returnAlert(now: at(21, 9), lastStudy: nil, streak: 4) == nil)
    }

    @Test func freezesCoverMissedDaysFromTheStreakStart() {
        #expect(freezeStreak(days: ["2026-11-8", "2026-11-10", "2026-11-12"], today: "2026-11-12") == FrozenStreak(streak: 3, studiedToday: true, freezes: 0))
        #expect(freezeStreak(days: ["2026-11-9"], today: "2026-11-12") == FrozenStreak(streak: 1, studiedToday: false, freezes: 0))
        #expect(freezeStreak(days: ["2026-11-8"], today: "2026-11-12") == FrozenStreak(streak: 0, studiedToday: false, freezes: 2))
        #expect(freezeStreak(days: ["2026-11-1", "2026-11-5", "2026-11-6"], today: "2026-11-6") == FrozenStreak(streak: 2, studiedToday: true, freezes: 2))
        let week = ["2026-11-1", "2026-11-3", "2026-11-5", "2026-11-6", "2026-11-7", "2026-11-8", "2026-11-9"]
        #expect(freezeStreak(days: week, today: "2026-11-9") == FrozenStreak(streak: 7, studiedToday: true, freezes: 2))
        #expect(freezeStreak(days: Array(week.prefix(6)), today: "2026-11-8") == FrozenStreak(streak: 6, studiedToday: true, freezes: 0))
    }

    @Test func studiedReadsTheLastStudyDayOfAnyState() {
        var a = EngineState()
        a.lastStudyDay = dayKey(at(21, 9).timeIntervalSince1970 * 1000, tz: cal.timeZone)
        #expect(ReminderPlan.studied([EngineState(), a], at: at(21, 22), tz: cal.timeZone))
        #expect(!ReminderPlan.studied([EngineState(), a], at: at(22, 9), tz: cal.timeZone))
    }

    @Test func medianStudyTime() {
        #expect(ReminderPlan.median([20 * 60, 7 * 60, 19 * 60], fallback: 0) == 19 * 60)
        #expect(ReminderPlan.median([], fallback: 1140) == 1140)
    }

    @Test func messagesNameARealItem() {
        #expect(ReminderPlan.message(ReviewForecast(count: 1, example: "Entropy", streak: 0)) == "Your streak is at zero. Start a lesson to light it again. Entropy is due. One quick review keeps it.")
        #expect(ReminderPlan.message(ReviewForecast(count: 0, example: nil, streak: 0)) == "Your streak is at zero. Start a lesson to light it again. New words are ready. Five minutes today keeps the habit.")
        #expect(ReminderPlan.message(ReviewForecast(count: 12, example: "Entropy", streak: 4)) == "Entropy and 11 more are due. A few minutes keeps them in long-term memory. Your streak is 4 days.")
        #expect(ReminderPlan.message(ReviewForecast(count: 0, example: nil, streak: 5)) == "New words are ready. Five minutes today keeps the habit. Your streak is 5 days.")
        #expect(ReminderPlan.message(ReviewForecast(count: 3, example: nil, streak: 1)) == "3 reviews are due. A few minutes keeps them in long-term memory. Your streak is 1 day.")
    }

    @Test func forecastCountsDueByTheFireTimeAndNamesTheEarliest() {
        let fire = at(22, 19)
        let ms = { (d: Date) in d.timeIntervalSince1970 * 1000 }
        let due: [(due: Double, label: String?)] = [(ms(at(22, 8)), "Entropy"), (ms(at(21, 8)), "Boltzmann"), (ms(at(23, 8)), "Later"), (ms(at(20, 8)), nil)]
        let f = ReminderPlan.forecast(due: due, at: fire, streak: 3)
        #expect(f.count == 3)
        #expect(f.example == "Boltzmann")
        #expect(f.streak == 3)
    }

    @Test func forecastWithNothingDueIsEmpty() {
        let f = ReminderPlan.forecast(due: [(at(25, 8).timeIntervalSince1970 * 1000, "Later")], at: at(22, 19), streak: 0)
        #expect(f.count == 0 && f.example == nil)
    }

    @Test func keepsTheLocalHourAcrossTheClockChange() {
        let d = ReminderPlan.fireDates(now: at(30, 9), minute: 19 * 60, lastStudy: at(30, 8), calendar: cal)
        #expect(d.count >= 3)
        #expect(d.allSatisfy { cal.component(.hour, from: $0) == 19 && cal.component(.minute, from: $0) == 0 })
    }
}

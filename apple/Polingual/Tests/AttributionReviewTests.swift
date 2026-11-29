import Foundation
import Testing
@testable import Polingual

@Test func enjoyAskWaitsForDayThreeOrAWeekStreak() {
    let day = EnjoyAsk.day
    let start = 1_000_000.0
    #expect(!EnjoyAsk.due(streak: 1, graded: 5, correct: 5, firstOpen: start, last: 0, now: start + day))
    #expect(EnjoyAsk.due(streak: 1, graded: 5, correct: 5, firstOpen: start, last: 0, now: start + 2 * day))
    #expect(EnjoyAsk.due(streak: 7, graded: 5, correct: 5, firstOpen: start, last: 0, now: start + day))
    #expect(!EnjoyAsk.due(streak: 7, graded: 10, correct: 6, firstOpen: start, last: 0, now: start + day))
    #expect(!EnjoyAsk.due(streak: 7, graded: 0, correct: 0, firstOpen: start, last: 0, now: start + day))
    #expect(!EnjoyAsk.due(streak: 9, graded: 5, correct: 5, firstOpen: start, last: start + 3 * day, now: start + 100 * day))
    #expect(EnjoyAsk.due(streak: 9, graded: 5, correct: 5, firstOpen: start, last: start + 3 * day, now: start + 123 * day))
}

import Foundation
import Testing
@testable import BucketKit

struct DrillSelectionTests {
    static let start = Date(timeIntervalSince1970: 1_000)

    static func at(_ seconds: TimeInterval) -> Date { start.addingTimeInterval(seconds) }

    @Test func checkAndFinishNeedTheStepBeforeThem() {
        var s = DrillSelection()
        let early = (s.check(at: Self.at(1)), s.finish())
        #expect(early == (false, false))
        #expect(s == DrillSelection())
        s.pick("a", at: Self.at(2))
        #expect(s.canCheck && !s.checked)
        let finished = s.finish()
        #expect(!finished)
    }

    @Test func aChangedPickKeepsTheFirstPickTime() {
        var s = DrillSelection()
        s.pick("a", at: Self.at(2))
        s.pick("b", at: Self.at(8))
        #expect(s.selected == "b")
        #expect(s.firstPickAt == Self.at(2))
        s.check(at: Self.at(12))
        #expect(s.excluded == 10)
    }

    @Test func theAnswerLocksAtCheck() {
        var s = DrillSelection()
        s.pick("a", at: Self.at(1))
        s.check(at: Self.at(2))
        let changed = s.pick("b", at: Self.at(3))
        let checkedAgain = s.check(at: Self.at(9))
        #expect(!changed && !checkedAgain)
        #expect(s.selected == "a")
        #expect(s.checkedAt == Self.at(2))
    }

    @Test func aDoubleTapFinishesOnce() {
        var s = DrillSelection()
        s.pick("a", at: Self.at(1))
        s.pick("a", at: Self.at(2))
        s.check(at: Self.at(3))
        let first = s.finish()
        let second = s.finish()
        #expect(first && !second)
        #expect(s.excluded == 2)
    }

    @Test func aClockSetBackExcludesNothing() {
        var s = DrillSelection()
        s.pick("a", at: Self.at(5))
        s.check(at: Self.at(1))
        #expect(s.excluded == 0)
    }

    @Test(arguments: [14.0, 15.0, 16.0], [false, true])
    func theGapFromFirstPickToCheckIsNotCounted(_ counted: Double, _ changes: Bool) {
        var s = DrillSelection()
        s.pick(changes ? "b" : "a", at: Self.at(6))
        if changes { s.pick("a", at: Self.at(13)) }
        s.check(at: Self.at(16))
        let slow = DrillSelection.slow(started: Self.start, now: Self.at(counted + 10), excluded: s.excluded)
        #expect(DrillSelection.rating(right: s.selected == "a", helped: false, slow: slow) == (counted == 16 ? 2 : 3))
    }

    @Test func otherCardsCountTheWholeTime() {
        #expect(!DrillSelection.slow(started: Self.start, now: Self.at(15)))
        #expect(DrillSelection.slow(started: Self.start, now: Self.at(16)))
    }

    @Test func ratingValuesStayTheSame() {
        #expect(DrillSelection.rating(right: true, helped: false, slow: false) == 3)
        #expect(DrillSelection.rating(right: true, helped: true, slow: false) == 2)
        #expect(DrillSelection.rating(right: true, helped: false, slow: true) == 2)
        #expect(DrillSelection.rating(right: false, helped: false, slow: false) == 1)
    }
}

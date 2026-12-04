import Testing
@testable import BucketKit

@Suite struct TodayChainTests {
    @Test func pickMixesStudyReadAndPlay() {
        let items: [(id: String, kind: TodayStepKind)] = [("a", .study), ("b", .study), ("g", .play), ("r", .read)]
        #expect(TodayChain.pick(items) == ["a", "r", "g"])
    }

    @Test func pickFillsFromPlanOrderWhenAKindIsMissing() {
        let items: [(id: String, kind: TodayStepKind)] = [("a", .study), ("b", .study), ("c", .other), ("d", .study)]
        #expect(TodayChain.pick(items) == ["a", "b", "c"])
    }

    @Test func chainAdvancesOnlyOnProgress() {
        var c = TodayChain(["a", "b", "c"])!
        #expect(c.current == "a")
        c.began()
        let stalled = c.returned(progressed: false)
        #expect(!stalled && c.paused && c.current == "a")
        c.began()
        let second = c.returned(progressed: true)
        #expect(second && !c.paused && c.current == "b" && c.position == 2)
        c.began()
        let third = c.returned(progressed: true)
        c.began()
        let after = c.returned(progressed: true)
        #expect(third && !after)
        #expect(c.finished && c.current == nil)
    }

    @Test func aSecondReturnWithoutABeginDoesNotSkip() {
        var c = TodayChain(["a", "b", "c"])!
        c.began()
        let first = c.returned(progressed: true)
        let echo = c.returned(progressed: true)
        #expect(first && !echo && c.current == "b")
    }

    @Test func aReturnBeforeAnyBeginIsIgnored() {
        var c = TodayChain(["a", "b"])!
        let ignored = c.returned(progressed: true)
        #expect(!ignored && c.current == "a" && !c.paused)
    }

    @Test func chainGoesStaleOnANewDay() {
        let c = TodayChain(["a"], day: "2026-12-04")!
        #expect(!c.stale(today: "2026-12-04"))
        #expect(c.stale(today: "2026-12-05"))
    }

    @Test func emptyChainIsNil() {
        #expect(TodayChain([]) == nil)
        #expect(TodayChain(["a", "b", "c", "d"])?.ids == ["a", "b", "c"])
    }

    @Test func readingRefRoundTrips() {
        let a = TodayActivity.reading("es")
        #expect(a.ref == "activity:reading:es")
        #expect(TodayActivity(ref: a.ref) == a)
    }
}

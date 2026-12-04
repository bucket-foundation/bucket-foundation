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
        let stalled = c.returned(progressed: false)
        #expect(!stalled && c.paused && c.current == "a")
        let second = c.returned(progressed: true)
        #expect(second && !c.paused && c.current == "b" && c.position == 2)
        let third = c.returned(progressed: true)
        let after = c.returned(progressed: true)
        #expect(third && !after)
        #expect(c.finished && c.current == nil)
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

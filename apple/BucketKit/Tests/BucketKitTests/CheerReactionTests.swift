import Testing
@testable import BucketKit

@Suite struct CheerReactionTests {
    @Test func noStreakHidesNiceStreak() {
        #expect(CheerReaction.shown(streak: 0) == [.highFive, .raceYou, .keepGoing])
    }

    @Test func liveStreakKeepsEveryReaction() {
        #expect(CheerReaction.shown(streak: 4) == CheerReaction.allCases)
    }
}

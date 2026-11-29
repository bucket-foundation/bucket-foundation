import Testing
@testable import Polingual

struct StreakFreezeLineTests {
    let card = StreakGoalCard(streak: 5)

    @Test func countsFreezesLeft() {
        #expect(card.freezeLine(nil) == nil)
        #expect(card.freezeLine(2) == "2 streak freezes cover missed days.")
        #expect(card.freezeLine(1) == "1 streak freeze covers a missed day.")
        #expect(card.freezeLine(0) == "No streak freezes left.")
    }
}

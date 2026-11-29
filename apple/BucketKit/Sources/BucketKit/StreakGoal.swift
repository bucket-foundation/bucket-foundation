import Foundation

public struct StreakGoal: Equatable, Sendable {
    public static let target = 100

    public let day: Int
    public let left: Int
    public let reached: Bool
    public let fraction: Double
    public let pending: Bool

    public var today: Int { pending ? day + 1 : day }
    public var todayReached: Bool { today >= Self.target }
    public var lit: Bool { day > 0 && !pending }

    public init(streak: Double, pending: Bool = false) {
        day = streak.isFinite ? max(0, Int(min(streak, 1_000_000))) : 0
        self.pending = pending && day > 0
        left = max(0, Self.target - day)
        reached = day >= Self.target
        fraction = min(1, Double(day) / Double(Self.target))
    }
}

public struct LiveStreak: Equatable, Sendable {
    public let days: Double
    public let countsToday: Bool
    public let freezes: Int?

    public init(_ states: [EngineState], inputDays: [String] = [], now: Double, tz: TimeZone = .current) {
        let combined = combinedStreak(states, inputDays: inputDays, now: now, tz: tz)
        days = combined.days
        countsToday = combined.studiedToday
        freezes = combined.freezes
    }

    public var pending: Bool { days > 0 && !countsToday }
}

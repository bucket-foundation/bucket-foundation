import Foundation

public struct DrillSelection: Sendable, Equatable {
    public static let slowLimit: TimeInterval = 15

    public private(set) var selected: String?
    public private(set) var firstPickAt: Date?
    public private(set) var checkedAt: Date?
    public private(set) var finished = false

    public init() {}

    public var checked: Bool { checkedAt != nil }
    public var canCheck: Bool { selected != nil && !checked }

    public var excluded: TimeInterval {
        guard let firstPickAt, let checkedAt else { return 0 }
        return max(0, checkedAt.timeIntervalSince(firstPickAt))
    }

    @discardableResult
    public mutating func pick(_ key: String, at now: Date) -> Bool {
        guard !checked else { return false }
        selected = key
        if firstPickAt == nil { firstPickAt = now }
        return true
    }

    @discardableResult
    public mutating func check(at now: Date) -> Bool {
        guard canCheck else { return false }
        checkedAt = now
        return true
    }

    @discardableResult
    public mutating func finish() -> Bool {
        guard checked, !finished else { return false }
        finished = true
        return true
    }

    public static func slow(started: Date, now: Date, excluded: TimeInterval = 0) -> Bool {
        now.timeIntervalSince(started) - excluded > slowLimit
    }

    public static func rating(right: Bool, helped: Bool, slow: Bool) -> Rating {
        right ? (helped || slow ? 2 : 3) : 1
    }
}

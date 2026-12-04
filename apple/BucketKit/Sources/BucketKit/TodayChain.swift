import Foundation

public enum TodayStepKind: Sendable, Equatable {
    case study, read, play, other
}

public struct TodayChain: Equatable, Sendable {
    public static let size = 3

    public let ids: [String]
    public let day: String
    public private(set) var step = 0
    public private(set) var paused = false
    public private(set) var awaiting = false

    public init?(_ ids: [String], day: String = "") {
        let picked = Array(ids.prefix(Self.size))
        guard !picked.isEmpty else { return nil }
        self.ids = picked
        self.day = day
    }

    public func stale(today: String) -> Bool { day != today }

    public mutating func began() {
        awaiting = !finished
        paused = false
    }

    public var current: String? { step < ids.count ? ids[step] : nil }
    public var finished: Bool { step >= ids.count }
    public var position: Int { min(step + 1, ids.count) }

    public mutating func returned(progressed: Bool) -> Bool {
        guard !finished, awaiting else { return false }
        awaiting = false
        guard progressed else {
            paused = true
            return false
        }
        step += 1
        paused = false
        return !finished
    }

    public mutating func resume() { paused = false }

    public static func pick(_ items: [(id: String, kind: TodayStepKind)]) -> [String] {
        var out: [String] = []
        for kind in [TodayStepKind.study, .read, .play] {
            if let hit = items.first(where: { $0.kind == kind && !out.contains($0.id) }) { out.append(hit.id) }
        }
        for item in items where out.count < size && !out.contains(item.id) { out.append(item.id) }
        return out
    }
}

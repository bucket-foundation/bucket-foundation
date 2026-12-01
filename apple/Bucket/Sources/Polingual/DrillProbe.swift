#if DEBUG
import BucketKit
import SwiftUI

@MainActor
@Observable
final class DrillProbe {
    static let shared = DrillProbe()
    static let script: [TimeInterval]? = {
        let args = ProcessInfo.processInfo.arguments
        guard let i = args.firstIndex(of: "-drillClock"), i + 1 < args.count else { return nil }
        return args[i + 1].split(separator: ",").compactMap { TimeInterval($0) }
    }()

    private(set) var events: [String] = []
    @ObservationIgnored private var step = 0

    func record(_ event: @autoclosure () -> String) {
        if Self.script != nil { events.append(event()) }
    }

    func time() -> Date {
        guard let script = Self.script, let last = script.last else { return Date() }
        defer { step += 1 }
        return Date(timeIntervalSinceReferenceDate: step < script.count ? script[step] : last)
    }
}

struct DrillProbeLine: View {
    var body: some View {
        if DrillProbe.script != nil {
            Text(DrillProbe.shared.events.joined(separator: "|"))
                .font(PL.text(4)).lineLimit(1).allowsHitTesting(false)
                .accessibilityIdentifier("drillProbe")
        }
    }
}
#endif

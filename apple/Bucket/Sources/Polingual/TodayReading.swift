import BucketKit
import SwiftUI

enum TodayReadLog {
    static let key = "today.reading.units"

    static func read(_ defaults: UserDefaults = .standard) -> Set<String> {
        Set(defaults.stringArray(forKey: key) ?? [])
    }

    static func mark(_ unit: String, _ defaults: UserDefaults = .standard) {
        defaults.set(Array((read(defaults).union([unit])).suffix(500)), forKey: key)
    }
}

struct TodayReading: View {
    @Environment(LangStore.self) private var langs
    @Environment(\.dismiss) private var dismiss
    let lang: String
    @State private var state: InputLoad<InputReading>?
    @State private var tries = 0

    var body: some View {
        Group {
            switch state {
            case .ready(let reading):
                InputReader(reading: reading)
                    .safeAreaInset(edge: .bottom) {
                        Button("I read it") {
                            TodayReadLog.mark(reading.unit)
                            finish()
                        }
                        .buttonStyle(D8Primary())
                        .padding(PL.Space.s4)
                        .accessibilityIdentifier("today.reading.done")
                    }
            case nil:
                List { InputLoading() }.paper()
            case .some(let other):
                List {
                    InputNotice(state: other) { tries += 1 }
                    if case .empty = other {
                        Button("Take it off today's list") { finish() }
                            .accessibilityIdentifier("today.reading.skip")
                    }
                }
                .paper()
            }
        }
        .navigationTitle(TodayActivity.reading(lang).title)
        .inlineTitle()
        .task(id: tries) {
            state = nil
            state = await load()
        }
    }

    func finish() {
        TodayPlanStore.shared.finish(TodayActivity.reading(lang).id)
        dismiss()
    }

    func load() async -> InputLoad<InputReading> {
        switch await InputConfig.repo.levels(lang) {
        case .ready(let list):
            let read = TodayReadLog.read()
            var fallback: InputReading?
            for level in list.levels {
                switch await inputReadings(langs, lang: lang, level: level, page: InputConfig.repo.sets(lang, level: level)) {
                case .ready(let readings):
                    if let fresh = readings.first(where: { !read.contains($0.unit) }) { return .ready(fresh) }
                    fallback = fallback ?? readings.first
                case .offline: return .offline
                case .badData: return .badData
                case .empty: continue
                }
            }
            return fallback.map(InputLoad.ready) ?? .empty
        case .empty: return .empty
        case .offline: return .offline
        case .badData: return .badData
        }
    }
}

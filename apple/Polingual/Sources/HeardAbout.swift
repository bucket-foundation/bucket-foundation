import BucketKit
import SwiftUI

enum AppFunnel {
    static let eventsURL = URL(string: "https://www.polingual.com/api/events")!
    static let visitorKey = "polingual.funnel.visitor"
    static let oncePrefix = "polingual.funnel.once."
    static let once: Set<String> = ["heard_about"]
    static let heard: [(key: String, label: LocalizedStringKey)] = [
        ("tiktok", "TikTok"), ("instagram", "Instagram"), ("youtube", "YouTube"), ("reddit", "Reddit"),
        ("app_store", "App Store search"), ("friend", "A friend or family"), ("school", "A teacher"), ("other", "Somewhere else"),
    ]

    static func body(_ name: String, detail: String?, defaults d: UserDefaults, makeId: () -> String = { UUID().uuidString.lowercased() }) -> Data? {
        if once.contains(name) {
            if d.string(forKey: oncePrefix + name) != nil { return nil }
            d.set("1", forKey: oncePrefix + name)
        }
        let visitor = d.string(forKey: visitorKey) ?? {
            let v = makeId()
            d.set(v, forKey: visitorKey)
            return v
        }()
        var event: [String: String] = ["name": name, "path": "/ios"]
        if let detail { event["detail"] = detail }
        return try? JSONSerialization.data(withJSONObject: ["visitor": visitor, "events": [event]])
    }

    static func send(_ name: String, detail: String? = nil, defaults d: UserDefaults = .standard) {
        guard let data = body(name, detail: detail, defaults: d) else { return }
        var req = URLRequest(url: eventsURL)
        req.httpMethod = "POST"
        req.setValue("application/json", forHTTPHeaderField: "content-type")
        req.setValue("ios", forHTTPHeaderField: "x-polingual-client")
        req.httpBody = data
        Task.detached { _ = try? await URLSession.shared.data(for: req) }
    }
}

struct HeardAboutPage: View {
    let answer: (String) -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text("How did you hear about Polingual?")
                .font(PL.title.font(scale: 0.94))
                .foregroundStyle(PL.ink)
                .accessibilityAddTraits(.isHeader)
                .minimumScaleFactor(0.6)
                .fixedSize(horizontal: false, vertical: true)
            ScrollView {
                FlowLayout(spacing: 8) {
                    ForEach(AppFunnel.heard, id: \.key) { h in
                        Button(h.label) { answer(h.key) }
                            .buttonStyle(.pl(.secondary, size: .sm, full: false))
                            .accessibilityIdentifier("heard-\(h.key)")
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
    }
}

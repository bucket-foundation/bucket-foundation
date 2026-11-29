import CryptoKit
import Foundation
import Testing
@testable import BucketKit

private let inputSets = ProcessInfo.processInfo.environment["POLINGUAL_INPUT_SETS"]

@Test(.enabled(if: inputSets != nil)) func everyLanguageInBothInputSetsLoadsThroughTheRepo() async throws {
    let root = URL(fileURLWithPath: try #require(inputSets))
    var out: [String: Any] = [:]
    for set in ["clean", "rollback"] {
        let source = root.appendingPathComponent(set)
        let cache = FileManager.default.temporaryDirectory.appendingPathComponent("sets-\(UUID().uuidString)")
        defer { try? FileManager.default.removeItem(at: cache) }
        let raw = try Data(contentsOf: source.appendingPathComponent("manifest.json"))
        let repo = InputRepo(dir: cache, base: "https://x.test/input") { url in try? Data(contentsOf: source.appendingPathComponent(url.lastPathComponent)) }
        var counts: [String: [Int]] = [:]
        for (lang, value) in try #require(InputManifest.langs(raw)) {
            let entry = try #require(value as? [String: Any])
            let b = try #require(await repo.bundle(lang))
            #expect(b.lang == lang)
            #expect(b.items.count == entry["items"] as? Int)
            #expect(b.units.count == entry["units"] as? Int)
            counts[lang] = [b.items.count, b.units.count]
        }
        out[set] = ["manifestSha256": SHA256.hash(data: raw).map { String(format: "%02x", $0) }.joined(), "counts": counts]
    }
    let dir = root.appendingPathComponent("parsers")
    try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
    try JSONSerialization.data(withJSONObject: out).write(to: dir.appendingPathComponent("swift.json"))
}

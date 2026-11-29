import CryptoKit
import Foundation
import Testing
@testable import BucketKit

private func named(_ prefix: String, _ d: Data) -> String {
    prefix + "." + SHA256.hash(data: d).map { String(format: "%02x", $0) }.joined().prefix(12) + ".json"
}

private func base(_ lang: String, extra: String = "") -> Data {
    Data(#"{"format":"polingual-input","lang":"\#(lang)","items":[{"id":"t:1","tokens":[{"surface":"Hola","lemma":"hola"}],"text":"Hola","translation":"Hello"}],"units":[{"id":"p","kind":"passage","itemIds":["t:1"]},{"id":"e","kind":"episode","itemIds":["t:1"]}]\#(extra)}"#.utf8)
}

private func temp() -> URL { FileManager.default.temporaryDirectory.appendingPathComponent("explore-\(UUID().uuidString)") }

private func repo(_ dir: URL, _ files: [String: InputFetch], bands: String? = "https://b.test") -> InputRepo {
    InputRepo(load: { files[$0.lastPathComponent] ?? .failed }, dir: dir, base: "https://x.test", bandBase: bands)
}

private func label<T>(_ l: InputLoad<T>) -> String {
    switch l {
    case .ready: "ready"
    case .empty: "empty"
    case .offline: "offline"
    case .badData: "badData"
    }
}

@Test func exploreListsLevelsAndOnlySentenceSets() async throws {
    let dir = temp()
    defer { try? FileManager.default.removeItem(at: dir) }
    let b = base("es")
    let band = Data(#"{"format":"polingual-input-band","lang":"es","band":500,"items":[{"id":"t:2","text":"El gato","tok":[[0,2,"el"],[3,4]]}],"units":[{"id":"g","kind":"sentence_set","itemIds":["t:2"]}]}"#.utf8)
    let f = named("es", b), bf = named("es.b500.p0", band)
    let m = Data(#"{"langs":{"es":{"file":"\#(f)","graded":{"files":{"500":[{"file":"\#(bf)"}]}}}}}"#.utf8)
    let r = repo(dir, ["manifest.json": .data(m), f: .data(b), bf: .data(band)])
    guard case .ready(let levels) = await r.levels("es") else { Issue.record("no levels"); return }
    #expect(levels == [.starter, .band(500)])
    guard case .ready(let starter) = await r.sets("es", level: .starter) else { Issue.record("no starter"); return }
    #expect(starter.units.map(\.id) == ["p"])
    guard case .ready(let graded) = await r.sets("es", level: .band(500)) else { Issue.record("no band"); return }
    #expect(graded.units.map(\.id) == ["g"])
    #expect(label(await r.levels("fr")) == "empty")
    #expect(label(await r.sets("es", level: .band(8000))) == "empty")
    let offline = repo(dir, ["manifest.json": .offline])
    #expect(label(await offline.sets("es", level: .starter)) == "ready")
}

@Test func exploreTellsOfflineFromBadFiles() async throws {
    let b = base("es")
    let f = named("es", b)
    let m = Data(#"{"langs":{"es":{"file":"\#(f)"}}}"#.utf8)
    let cases: [([String: InputFetch], String)] = [
        (["manifest.json": .offline], "offline"), ([:], "badData"), (["manifest.json": .data(Data("x".utf8))], "badData"),
        (["manifest.json": .data(m), f: .offline], "offline"), (["manifest.json": .data(m)], "badData"),
        (["manifest.json": .data(m), f: .data(b + Data(" ".utf8))], "badData"), (["manifest.json": .data(m), f: .data(b)], "ready"),
    ]
    for (files, want) in cases {
        let dir = temp()
        defer { try? FileManager.default.removeItem(at: dir) }
        #expect(label(await repo(dir, files).sets("es", level: .starter)) == want)
    }
}

@Test func blockedVideosAreRejectedFromTheNetworkAndTheCache() async throws {
    for id in InputManifest.blockedVideos {
        let dir = temp()
        defer { try? FileManager.default.removeItem(at: dir) }
        let b = base("es", extra: #","note":"\#(id)""#)
        let f = named("es", b)
        let m = Data(#"{"langs":{"es":{"file":"\#(f)"}}}"#.utf8)
        let online = repo(dir, ["manifest.json": .data(m), f: .data(b)])
        #expect(label(await online.sets("es", level: .starter)) == "badData")
        #expect(await online.bundle("es") == nil)
        try b.write(to: dir.appendingPathComponent(f))
        let offline = repo(dir, ["manifest.json": .offline, f: .offline])
        #expect(await offline.bundle("es") == nil)
        #expect(!FileManager.default.fileExists(atPath: dir.appendingPathComponent(f).path))
        try b.write(to: dir.appendingPathComponent(f))
        #expect(label(await offline.sets("es", level: .starter)) == "offline")
    }
}

@Test func chineseUsesItsManifestTag() async throws {
    let dir = temp()
    defer { try? FileManager.default.removeItem(at: dir) }
    let b = base("zh-Hans")
    let f = named("zh-Hans", b)
    let m = Data(#"{"langs":{"zh-Hans":{"file":"\#(f)"}}}"#.utf8)
    #expect(label(await repo(dir, ["manifest.json": .data(m), f: .data(b)]).sets("zh", level: .starter)) == "ready")
}

@Test func onlyHumanMeaningsShow() {
    func item(_ source: String?, _ text: String? = "Hello") -> InputItem { InputItem(id: "t", tokens: [], text: "Hola", translation: text, translationSource: source) }
    #expect(InputStage.humanMeaning(item(nil)) == "Hello")
    #expect(InputStage.humanMeaning(item("human")) == "Hello")
    for bad in [item("machine"), item("unknown"), item(nil, nil), item(nil, "")] { #expect(InputStage.humanMeaning(bad) == nil) }
}

@Test func fallbackKeepsItsRawCoverageApartAndOffTheUpload() throws {
    let lemmas = (0..<40).map { "w\($0)" }
    let learner = InputLearner(p: { $0 == "w0" ? 1 : 0 }, due: [], rank: { _ in nil }, recent: [:], lastVideo: nil)
    let plan = InputSelector.plan("u", lemmas: lemmas, targets: [], media: false, video: nil, learner: learner)
    let pick = try #require(InputSelector.select([plan], learner: learner, lemmasOf: { _ in lemmas }))
    #expect(pick.fallback && pick.plan.coverage == 1 && pick.plan.rawCoverage == 1.0 / 40)
    let item = InputItem(id: "i", tokens: [InputToken(surface: "a", lemma: "a")])
    let choice = StageChoice(unit: InputUnitRef(id: "u", kind: "sentence_set", itemIds: ["i"], targetLemmas: []), items: [item], plan: pick.plan, fallback: true)
    let row = try #require(InputStage.exposureRows(choice, viewing: InputStage.addSeen(Viewing(), visible: ["i"], ms: 60_000), completed: true).first)
    #expect(row.coveragePred == 1 && row.rawCoverage == 0.025)
    let log = InputStage.logRow(row, lang: "es", meta: LogRow.Meta(id: "r", at: 1_800_000_000_000, device: "d-0000000000000000", tz: "UTC", systemId: "s"))
    let saved = try #require(ReviewLog.encode(log))
    #expect((saved["raw_coverage"] as? Double) == 0.025)
    let sent = try #require(ReviewLog.batch([log], gate: .open)?.first?["props"] as? [String: Any])
    #expect(sent["raw_coverage"] == nil && (sent["coverage_pred"] as? Double) == 1)
    let rows = ProgressMetric.rows([log])
    #expect(ProgressMetric.inputSeconds(rows, lang: "es") == 0)
    #expect(ProgressMetric.countsAsInput(rows[0], lang: "es"))
}

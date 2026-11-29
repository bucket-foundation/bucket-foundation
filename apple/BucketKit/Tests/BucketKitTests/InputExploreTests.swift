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

private final class Requests: @unchecked Sendable {
    private let lock = NSLock()
    private var list: [String] = []
    var names: [String] { lock.withLock { list } }
    func add(_ name: String) { lock.withLock { list.append(name) } }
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
    #expect(levels.levels == [.starter, .band(500)])
    guard case .ready(let starter) = (await r.sets("es", level: .starter)).sets else { Issue.record("no starter"); return }
    #expect(starter.units.map(\.id) == ["p"])
    guard case .ready(let graded) = (await r.sets("es", level: .band(500))).sets else { Issue.record("no band"); return }
    #expect(graded.units.map(\.id) == ["g"])
    #expect(label(await r.levels("fr")) == "empty")
    #expect(label((await r.sets("es", level: .band(8000))).sets) == "empty")
    let offline = repo(dir, ["manifest.json": .offline])
    #expect(label((await offline.sets("es", level: .starter)).sets) == "ready")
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
        #expect(label((await repo(dir, files).sets("es", level: .starter)).sets) == want)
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
        #expect(label((await online.sets("es", level: .starter)).sets) == "badData")
        #expect(await online.bundle("es") == nil)
        try b.write(to: dir.appendingPathComponent(f))
        let offline = repo(dir, ["manifest.json": .offline, f: .offline])
        #expect(await offline.bundle("es") == nil)
        #expect(!FileManager.default.fileExists(atPath: dir.appendingPathComponent(f).path))
        try b.write(to: dir.appendingPathComponent(f))
        #expect(label((await offline.sets("es", level: .starter)).sets) == "offline")
    }
}

@Test func chineseUsesItsManifestTag() async throws {
    let dir = temp()
    defer { try? FileManager.default.removeItem(at: dir) }
    let b = base("zh-Hans")
    let f = named("zh-Hans", b)
    let m = Data(#"{"langs":{"zh-Hans":{"file":"\#(f)"}}}"#.utf8)
    #expect(label((await repo(dir, ["manifest.json": .data(m), f: .data(b)]).sets("zh", level: .starter)).sets) == "ready")
}

@Test func unlabeledMeaningsHaveUnknownOriginEvenFromTatoeba() {
    func item(_ source: String?, _ text: String? = "Hello") -> InputItem {
        InputItem(id: "tatoeba:es:1", tokens: [], text: "Hola", translation: text, translationSource: source, source: InputSource(name: "tatoeba"), license: "CC-BY 2.0 FR")
    }
    for unlabeled in [nil, "", "unknown"] as [String?] {
        #expect(InputStage.meaning(item(unlabeled)) == InputMeaning(text: "Hello", origin: .unknown))
    }
    #expect(InputStage.meaning(item("human")) == InputMeaning(text: "Hello", origin: .human))
    for bad in [item("machine"), item("tatoeba"), item(nil, nil), item(nil, ""), item(nil, "  ")] { #expect(InputStage.meaning(bad) == nil) }
}

@Test func betaCoverageAndMissingBandsComeFromTheManifest() async throws {
    let dir = temp()
    defer { try? FileManager.default.removeItem(at: dir) }
    func bands(_ lang: String, _ ranks: [Int]) -> String {
        ranks.map { #""\#($0)":[{"file":"\#(lang).b\#($0).p0.0123456789ab.json"}]"# }.joined(separator: ",")
    }
    func manifest(sa: String) -> Data {
        Data(#"""
        {"langs":{
        "sa":{"file":"sa.aa47c54ac63a.json","status":"\#(sa)","coverage":{"tokenShare":0.3399},"betaReasons":["no frequency rank table, so no graded bands"]},
        "ta":{"file":"ta.aa47c54ac63a.json","status":"beta","coverage":{"tokenShare":0.4816},"graded":{"bands":{},"files":{}}},
        "la":{"file":"la.aa47c54ac63a.json","status":"beta","graded":{"files":{\#(bands("la", [500, 1000, 2000, 8000]))}}},
        "fr":{"file":"fr.8eef16590328.json","status":"stable","coverage":{"tokenShare":0.9999},"graded":{"files":{\#(bands("fr", InputStage.bandRanks))}}},
        "zh-Hans":{"file":"zh-Hans.aa47c54ac63a.json","status":"beta"},
        "nl":{"file":"nl.aa47c54ac63a.json"},
        "it":{"file":"it.aa47c54ac63a.json","status":"new"}}}
        """#.utf8)
    }
    let codes = ["sa", "ta", "la", "fr", "zh", "de", "nl", "it"]
    guard case .ready(let found) = await repo(dir, ["manifest.json": .data(manifest(sa: "beta"))]).catalog(codes) else { Issue.record("no catalog"); return }
    #expect(Set(found.filter { $0.value.beta }.keys) == ["sa", "ta", "la", "zh", "nl", "it"])
    #expect(found["de"] == nil)
    #expect(found["sa"]?.percent == 33)
    #expect(found["fr"]?.percent == 99)
    #expect(found["la"]?.percent == nil)
    #expect(found["sa"]?.bands == [] && found["ta"]?.bands == [])
    #expect(found["la"]?.bands == [500, 1000, 2000, 8000])
    #expect(found["fr"]?.bands == InputStage.bandRanks)
    let changed = repo(temp(), ["manifest.json": .data(manifest(sa: "stable"))])
    guard case .ready(let list) = await changed.levels("sa") else { Issue.record("no levels"); return }
    #expect(!list.info.beta && list.levels == [.starter])
    guard case .ready(let latin) = await changed.levels("la") else { Issue.record("no levels"); return }
    #expect(latin.levels == [.starter, .band(500), .band(1000), .band(2000), .band(8000)])
    #expect(label(await repo(temp(), ["manifest.json": .offline]).catalog(codes)) == "offline")
}

@Test func everyBandPartLoadsAloneAndFailsAlone() async throws {
    func band(_ n: Int) -> Data {
        Data(#"{"format":"polingual-input-band","lang":"es","band":2000,"items":[{"id":"t:\#(n)","text":"El gato","tok":[[0,2],[3,4]]}],"units":[{"id":"g\#(n)","kind":"sentence_set","itemIds":["t:\#(n)"]}]}"#.utf8)
    }
    let parts = (0..<3).map(band)
    let names = parts.enumerated().map { named("es.b2000.p\($0.offset)", $0.element) }
    let list = names.map { #"{"file":"\#($0)"}"# }.joined(separator: ",")
    let b = base("es")
    let m = Data(#"{"langs":{"es":{"file":"\#(named("es", b))","status":"beta","graded":{"files":{"2000":[\#(list)]}}}}}"#.utf8)
    let dir = temp()
    defer { try? FileManager.default.removeItem(at: dir) }
    let seen = Requests()
    let first = InputRepo(load: { url in
        let name = url.lastPathComponent
        seen.add(name)
        if name == "manifest.json" { return .data(m) }
        return names.firstIndex(of: name).map { $0 == 1 ? .failed : .data(parts[$0]) } ?? .failed
    }, dir: dir, base: "https://x.test", bandBase: "https://b.test")
    for (part, want) in [(0, "ready"), (1, "badData"), (2, "ready")] {
        let page = await first.sets("es", level: .band(2000), part: part)
        #expect(page.part == part && page.parts == 3 && page.info?.beta == true)
        #expect(label(page.sets) == want)
        if case .ready(let got) = page.sets { #expect(got.units.map(\.id) == ["g\(part)"]) }
        #expect(seen.names.filter { $0 != "manifest.json" } == Array(names.prefix(part + 1)))
    }
    #expect((await first.sets("es", level: .band(2000), part: 9)).part == 2)
    let offline = repo(dir, ["manifest.json": .offline, names[1]: .offline])
    #expect(label((await offline.sets("es", level: .band(2000), part: 2)).sets) == "ready")
    let missing = await offline.sets("es", level: .band(2000), part: 1)
    #expect(label(missing.sets) == "offline" && missing.parts == 3)
    let retry = repo(dir, ["manifest.json": .data(m), names[1]: .data(parts[1])])
    #expect(label((await retry.sets("es", level: .band(2000), part: 1)).sets) == "ready")
}

@Test func partButtonsWorkAtEachEndInTheMiddleAndAfterAFailure() {
    func page(_ part: Int, _ sets: InputLoad<InputBundle> = .empty) -> InputPage { InputPage(part: part, parts: 3, sets: sets) }
    var pager = InputPager()
    #expect(!pager.canNext && !pager.canPrevious)
    pager.finish(page(0))
    #expect(pager.canNext && !pager.canPrevious)
    pager.previous()
    #expect(pager.part == 0 && pager.request == 0)

    pager.next()
    #expect(pager.part == 1 && pager.request == 1 && !pager.canNext && !pager.canPrevious)
    pager.next()
    #expect(pager.part == 1 && pager.request == 1)
    pager.finish(page(1))
    #expect(pager.canNext && pager.canPrevious)

    pager.next()
    pager.finish(page(2))
    #expect(pager.part == 2 && !pager.canNext && pager.canPrevious)
    pager.next()
    #expect(pager.part == 2 && pager.request == 2)

    for failure in [InputLoad<InputBundle>.badData, .offline] {
        pager = InputPager()
        pager.finish(page(0))
        pager.next()
        pager.finish(page(1, failure))
        #expect(pager.part == 1 && pager.canNext && pager.canPrevious)
        var back = pager
        back.previous()
        #expect(back.part == 0)
        var again = pager
        again.retry()
        #expect(again.part == 1 && again.request == pager.request + 1)
        pager.next()
        pager.finish(page(2))
        #expect(pager.part == 2)
    }
    pager.previous()
    pager.finish(InputPage(sets: .badData))
    #expect(pager.part == 1 && pager.parts == 3 && pager.canNext && pager.canPrevious)
}

@Test func creditsComeOnlyFromEachItemAndUnit() throws {
    let data = Data(#"""
    {"format":"polingual-input","lang":"es","attribution":["Lemmas from X, CC BY-SA 3.0"],"items":[
    {"id":"tatoeba:es:5","text":"Hola","tokens":[{"surface":"Hola","lemma":"hola"}],"license":"CC-BY 2.0 FR","source":{"name":"tatoeba","url":"https://tatoeba.org/en/sentences/show/5","authors":{"es":"ana"},"sentenceIds":{"es":"5","en":"9"}}},
    {"id":"tatoeba:es:6","text":"Hola","tokens":[{"surface":"Hola","lemma":"hola"}]},
    {"id":"other:es:7","text":"Hola","tokens":[{"surface":"Hola","lemma":"hola"}],"license":"CC0","source":{"name":"other","url":"http://plain.test/7"}}],
    "units":[{"id":"u","kind":"sentence_set","itemIds":["tatoeba:es:5","tatoeba:es:6","other:es:7"],"credits":[{"author":"bo","lang":"en","sentenceId":"9","url":"https://tatoeba.org/en/sentences/show/9"}]}]}
    """#.utf8)
    let bundle = InputStage.sentenceSets(try #require(InputStage.parseBundle(data)))
    let unit = try #require(bundle.units.first)
    let got = bundle.items.map { InputStage.credit($0, in: unit) }
    #expect(bundle.attribution == ["Lemmas from X, CC BY-SA 3.0"])
    #expect(got[0].source == "tatoeba" && got[0].license == "CC-BY 2.0 FR" && got[0].licenseURL != nil)
    #expect(got[0].url?.absoluteString == "https://tatoeba.org/en/sentences/show/5")
    #expect(got[0].sentences.map(\.author) == ["bo", "ana"])
    #expect(got[0].sentences.map(\.url?.absoluteString) == ["https://tatoeba.org/en/sentences/show/9", nil])
    #expect(got[1] == InputCredit(source: nil, license: nil, licenseURL: nil, url: nil, sentences: []))
    #expect(got[2] == InputCredit(source: "other", license: "CC0", licenseURL: nil, url: nil, sentences: []))
}

@Test func bandItemsKeepTheirCreditFields() throws {
    let item = try #require(InputStage.expandBandItem(["id": "a", "text": "El", "tok": [[0, 2]], "license": "CC0", "source": ["name": "other"]]))
    #expect(item.license == "CC0" && item.source?.name == "other")
}

@Test func exploreEntryFollowsTheStageFlag() {
    for off in [nil, "0", "off", "", "demo"] as [String?] { #expect(!InputMode.offered(off, debug: false)) }
    #expect(InputMode.offered("1", debug: false) && InputMode.offered("on", debug: false))
    #expect(!InputMode.offered("0", debug: true) && !InputMode.offered(nil, debug: true))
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

private var cleanInput: URL {
    var root = URL(fileURLWithPath: #filePath)
    for _ in 0..<5 { root.deleteLastPathComponent() }
    return root.appending(path: "polingual/public/input")
}

private func checkCredits(_ data: Data, _ name: String) throws -> (sentences: Int, english: Int, bandNote: Bool) {
    let raw = try #require(JSONSerialization.jsonObject(with: data) as? [String: Any])
    let bundle = try #require(InputStage.parseBundle(data))
    #expect(bundle.attribution == raw["attribution"] as? [String])
    #expect(InputStage.sentenceSets(bundle).attribution == bundle.attribution)
    let items = bundle.byId
    var bad: [String] = []
    var sentences = 0
    var english = 0
    for unit in bundle.units {
        var lineOnly = unit
        lineOnly.credits = []
        for item in unit.itemIds.compactMap({ items[$0] }) {
            let credit = InputStage.credit(item, in: unit)
            if credit != InputStage.credit(item, in: lineOnly) || credit.sentences.isEmpty { bad.append(item.id) }
            for s in credit.sentences {
                let listed = unit.credits.first { $0.lang == s.lang && $0.sentenceId == s.sentenceId }
                if s.url == nil || s.url != listed?.url || s.author != listed?.author { bad.append("\(item.id) \(s.lang)") }
                sentences += 1
                if s.lang == "en" { english += 1 }
            }
        }
    }
    #expect(bad.isEmpty, "\(name): \(bad.prefix(3))")
    let bandNote = bundle.attribution.contains { $0.contains("wordfreq") && $0.contains("CC-BY-SA") }
    return (sentences, english, bandNote)
}

private func cleanNames() throws -> [String] {
    let manifest = try Data(contentsOf: cleanInput.appending(path: "manifest.json"))
    return try #require(InputManifest.langs(manifest)).keys.sorted().compactMap { InputManifest.file(manifest, lang: $0) }
}

private let cleanFilesExist = ((try? cleanNames()) ?? []).count == 29 && ((try? cleanNames()) ?? []).allSatisfy {
    FileManager.default.fileExists(atPath: cleanInput.appending(path: $0).path)
}

@Test func realUnitsFromEveryCleanBundleLinkEachSentence() throws {
    let url = URL(fileURLWithPath: #filePath).deletingLastPathComponent().appending(path: "Fixtures/input-clean-units.json")
    let all = try #require(JSONSerialization.jsonObject(with: Data(contentsOf: url)) as? [[String: Any]])
    #expect(try all.compactMap { $0["file"] as? String } == cleanNames())
    var english = 0
    var bandNotes = 0
    for entry in all {
        let name = try #require(entry["file"] as? String)
        let got = try checkCredits(JSONSerialization.data(withJSONObject: try #require(entry["bundle"])), name)
        #expect(got.sentences > 0)
        english += got.english
        if got.bandNote { bandNotes += 1 }
    }
    #expect(english > 28)
    #expect(bandNotes == 27)
}

@Test(.enabled(if: cleanFilesExist, "the full clean bundles are not in git"))
func fullCleanBundlesLinkEverySentence() throws {
    var english = 0
    var sentences = 0
    var bandNotes = 0
    for name in try cleanNames() {
        let data = try Data(contentsOf: cleanInput.appending(path: name))
        #expect(InputManifest.digestOk(name, data))
        let got = try checkCredits(data, name)
        sentences += got.sentences
        english += got.english
        if got.bandNote { bandNotes += 1 }
    }
    #expect(sentences == 40_130 && english == 20_748)
    #expect(bandNotes == 27)
}

@Test func creditLineNeverGuesses() {
    func read(_ line: String?) -> [String?] {
        let got = InputStage.lineCredit(line, id: "5")
        return [got.author, got.url?.absoluteString]
    }
    #expect(read("Tatoeba sentences #5 by ana (https://x.test/5), CC") == ["ana", "https://x.test/5"])
    #expect(read("Tatoeba sentences #5 by unknown (https://x.test/5), CC") == [nil, "https://x.test/5"])
    for bad in [nil, "", "#55 by ana (https://x.test/55), CC", "#5 by ana, CC", "#5 by ana, #6 by bo (https://x.test/6), CC", "#5 by ana (http://x.test/5), CC",
                "#5 by ana (https://x.test/5), #5 by bo (https://x.test/6), CC"] as [String?] {
        #expect(read(bad) == [nil, nil])
    }
}

@Test func bandFilesKeepEveryAttributionLine() {
    let base = InputBundle(lang: "es", items: [], units: [], attribution: ["Lemmas from X"])
    let band = Data(#"{"format":"polingual-input-band","lang":"es","attribution":["Lemmas from X","Frequency bands from wordfreq, CC-BY-SA 4.0."],"items":[],"units":[]}"#.utf8)
    #expect(InputStage.mergeBands(base, bands: [band]).attribution == ["Lemmas from X", "Frequency bands from wordfreq, CC-BY-SA 4.0."])
}

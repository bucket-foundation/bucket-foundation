import CryptoKit
import Foundation

public typealias LemmaResolver = (_ lang: String, _ lemma: String) -> String?

extension InputStage {
    public static let lessonKinds: Set<String> = []

    static func lessonUnits(_ b: InputBundle, kinds: Set<String>) -> InputBundle {
        var out = b
        out.units = b.units.filter { kinds.contains($0.kind) }
        return out
    }

    static func lemmaKey(_ s: String) -> String {
        s.precomposedStringWithCanonicalMapping.lowercased().trimmingCharacters(in: .whitespacesAndNewlines)
    }

    public static func lemmaCardMap(_ corpus: LangCorpus, lang: String) -> [String: String] {
        var out: [String: String] = [:]
        let words = corpus.items.filter { $0.kind == .word && $0.forms[lang] != nil }
            .sorted { $0.tier != $1.tier ? $0.tier < $1.tier : $0.id < $1.id }
        for w in words {
            let k = lemmaKey(w.forms[lang]!)
            if !k.isEmpty && out[k] == nil { out[k] = cardId(lang, w.id) }
        }
        return out
    }

    public static func resolver(_ maps: [String: [String: String]]) -> LemmaResolver {
        { lang, lemma in maps[lang]?[lemmaKey(lemma)] }
    }

    public static func dueLemmas(_ b: InputBundle, state: EngineState, lang: String, resolve: LemmaResolver, now: Double) -> Set<String> {
        var out = Set<String>()
        for item in b.items {
            for t in item.tokens {
                guard let id = resolve(lang, t.lemma), let due = state.cards[id]?.due, due <= now else { continue }
                out.insert(t.lemma)
            }
        }
        return out
    }

    public static func learner(_ state: EngineState, lang: String, resolve: @escaping LemmaResolver, now: Double, tier: Int, due: Set<String>, recent: [String: Int] = [:], lastVideo: String? = nil, freq: @escaping (String) -> FreqPrior? = { _ in nil }) -> InputLearner {
        InputLearner(p: { lemma in
            let c = resolve(lang, lemma).flatMap { state.cards[$0] }
            return LearnerModel.known(LemmaEvidence(stability: c?.stability, lastReview: c?.lastReview, freq: freq(lemma)), now: now, tier: tier).p
        }, due: due, rank: { freq($0)?.rank }, recent: recent, lastVideo: lastVideo)
    }

    public static func knownWords(_ state: EngineState, lang: String, now: Double) -> Int {
        state.cards.filter { id, c in id.hasPrefix("\(lang):") && LearnerModel.known(LemmaEvidence(stability: c.stability, lastReview: c.lastReview), now: now, tier: 0).p >= LearnerModel.knownR }.count
    }

    public static func freqIndex(_ entries: [(String, Double, Bool)]) -> (String) -> FreqPrior? {
        var m: [String: FreqPrior] = [:]
        for (word, rank, derived) in entries {
            let k = lemmaKey(word)
            guard !k.isEmpty, rank.isFinite, rank >= 1 else { continue }
            if let prev = m[k], prev.rank <= rank { continue }
            m[k] = FreqPrior(rank: rank, derived: derived)
        }
        return { m[lemmaKey($0)] }
    }

    public static func eligibleUnitSeconds(_ b: InputBundle, learner l: InputLearner) -> [Double] {
        let map = b.byId
        return b.units.compactMap { u in
            let p = InputSelector.plan(u.id, lemmas: b.lemmas(u), targets: u.targetLemmas, media: u.kind == "episode", video: u.itemIds.first.flatMap { map[$0]?.media?.videoId }, learner: l)
            return p.eligible ? Double(p.tokens) * 1.5 : nil
        }
    }

    public static func logRow(_ e: ExposureInput, lang: String, meta: LogRow.Meta) -> LogRow {
        .exposure(.init(meta: meta, lang: lang, item: e.item, unit: e.unit, lemmasSeen: e.lemmasSeen, taps: e.taps, seconds: e.seconds, coveragePred: e.coveragePred, completed: e.completed, revealed: e.revealed, playback: e.playback, rawCoverage: e.rawCoverage))
    }
}

public enum InputMode: Equatable, Sendable {
    case off, on, demo

    public static func of(_ flag: String?, debug: Bool) -> InputMode {
        switch flag {
        case "demo": debug ? .demo : .off
        case "1", "on": .on
        case "0", "off": .off
        default: debug ? .on : .off
        }
    }

    public static func offered(_ flag: String?, debug: Bool) -> Bool { flag != nil && of(flag, debug: debug) != .off }
}

public final class InputPlanState {
    public let lang: String
    public let mix: SessionMix.InputMix
    let bundle: InputBundle
    let resolve: LemmaResolver
    let tier: Int
    let systemId: String
    let started: Double
    let allowFallback: Bool
    let device: String
    let clock: () -> Double
    let ids: () -> String
    let tz: String
    private var done = Set<Int>()
    private var shown: [String: Int] = [:]
    private var units = 0
    private var seconds = 0.0
    private var ended = false
    private var current: (Int, StageChoice)?

    let freq: (String) -> FreqPrior?
    public let arm: String?
    public let enrolment: InputExperiment.Enrolment?

    init(lang: String, bundle: InputBundle, resolve: @escaping LemmaResolver, mix: SessionMix.InputMix, tier: Int, systemId: String, started: Double, allowFallback: Bool, device: String, clock: @escaping () -> Double, ids: @escaping () -> String, tz: String, freq: @escaping (String) -> FreqPrior? = { _ in nil }, arm: String? = nil, enrolment: InputExperiment.Enrolment? = nil) {
        self.freq = freq
        self.arm = arm
        self.enrolment = enrolment
        self.lang = lang; self.bundle = bundle; self.resolve = resolve; self.mix = mix; self.tier = tier; self.systemId = systemId
        self.started = started; self.allowFallback = allowFallback; self.device = device; self.clock = clock; self.ids = ids; self.tz = tz
    }

    public static func plan(mode: InputMode, lang: String, bundle all: InputBundle, resolve: @escaping LemmaResolver, state: EngineState, cards: Int, tier: Int, systemId: String, device: String, now: Double,
                            clock: @escaping () -> Double = { Date().timeIntervalSince1970 * 1000 }, ids: @escaping () -> String = { UUID().uuidString.lowercased() }, tz: String = TimeZone.current.identifier,
                            freq: @escaping (String) -> FreqPrior? = { _ in nil },
                            consent: InputExperiment.Consent? = nil, enrolment: InputExperiment.Enrolment? = nil, key: String? = nil,
                            lessonKinds: Set<String> = InputStage.lessonKinds) -> InputPlanState? {
        if mode == .off { return nil }
        let bundle = mode == .demo ? all : InputStage.lessonUnits(all, kinds: lessonKinds)
        let l = InputStage.learner(state, lang: lang, resolve: resolve, now: now, tier: tier, due: InputStage.dueLemmas(bundle, state: state, lang: lang, resolve: resolve, now: now), freq: freq)
        let fallback = mode == .demo
        var eligible = InputStage.eligibleUnitSeconds(bundle, learner: l)
        if eligible.isEmpty && fallback, let c = InputStage.choose(bundle, learner: l, allowFallback: true) { eligible = [Double(c.plan.tokens) * 1.5] }
        let planned = InputExperiment.mix(consent: consent ?? InputExperiment.Consent(flag: false, uploadOpen: false, disclosed: false, optedOut: false), enrolment: enrolment, key: key, tier: tier, cards: cards, eligibleUnitSeconds: eligible, now: now)
        let mix = planned.mix
        if mix.units == 0 { return nil }
        return InputPlanState(lang: lang, bundle: bundle, resolve: resolve, mix: mix, tier: tier, systemId: systemId, started: now, allowFallback: fallback, device: device, clock: clock, ids: ids, tz: tz, freq: freq, arm: planned.arm, enrolment: planned.enrolment)
    }

    public func itemId(_ lemma: String) -> String? {
        resolve(lang, lemma).flatMap { $0.split(separator: ":", maxSplits: 1).last.map(String.init) }
    }

    public func due(answered: Int) -> StageChoice? {
        guard let c = current, c.0 == answered, mix.positions.contains(answered), !done.contains(answered) else { return nil }
        return c.1
    }

    public func prepare(answered i: Int, state: EngineState) {
        guard mix.positions.contains(i), !done.contains(i), current?.0 != i else { return }
        let now = clock()
        let l = InputStage.learner(state, lang: lang, resolve: resolve, now: now, tier: tier, due: InputStage.dueLemmas(bundle, state: state, lang: lang, resolve: resolve, now: now), recent: shown, freq: freq)
        if let c = InputStage.choose(bundle, learner: l, allowFallback: allowFallback) { current = (i, c) } else { done.insert(i) }
    }

    public func finish(_ rows: [ExposureInput], seconds secs: Double) -> [LogRow] {
        guard let c = current else { return [] }
        done.insert(c.0)
        current = nil
        let now = clock()
        let out = rows.map { InputStage.logRow($0, lang: lang, meta: LogRow.Meta(id: ids(), at: now, device: device, tz: tz, systemId: systemId)) }
        if !rows.isEmpty {
            shown[c.1.unit.id, default: 0] += 1
            units += 1
            seconds += secs
        }
        return out
    }

    public func end(answered: Int) -> LogRow? {
        if ended { return nil }
        ended = true
        let now = clock()
        let total = (now - started) / 1000
        let real = total > 0 ? (min(1, seconds / total) * 1e4).rounded() / 1e4 : 0
        return .session(.init(meta: LogRow.Meta(id: ids(), at: now, device: device, tz: tz, systemId: systemId), lang: lang, sessionId: ids(), started: started, ended: now, shareTarget: mix.target, shareReal: real, arm: arm, units: min(units, 1000), cards: min(answered, 1000)))
    }
}

public enum InputManifest {
    static let tag = "[a-z]{2,3}(?:-[A-Za-z]{2,8})?"
    static let file = "^\(tag)\\.[0-9a-f]{8,64}\\.json$"
    static let bandFile = "^\(tag)\\.b\\d{1,5}\\.p\\d{1,3}\\.[0-9a-f]{8,64}\\.json$"
    static let loopback = "^https?://(localhost|127(\\.\\d{1,3}){3}|\\[::1\\]|0\\.0\\.0\\.0)(:\\d+)?(/|$)"

    public static func bandFiles(_ data: Data, lang: String, bands: [Int]) -> [String] {
        guard let files = ((langs(data)?[lang] as? [String: Any])?["graded"] as? [String: Any])?["files"] as? [String: Any] else { return [] }
        return bands.flatMap { b in ((files[String(b)] as? [[String: Any]]) ?? []).compactMap { $0["file"] as? String }.filter { $0.range(of: bandFile, options: .regularExpression) != nil } }
    }

    public static func bandBase(_ config: String?, debug: Bool) -> String? {
        guard let b = config?.trimmingCharacters(in: .whitespaces), b.hasPrefix("https://") || (debug && b.range(of: loopback, options: [.regularExpression, .caseInsensitive]) != nil) else { return nil }
        return b.hasSuffix("/") ? String(b.dropLast()) : b
    }

    public static let blockedVideos = ["-TcPOLkccaI", "D1kHs14kcw4", "GVwdwoC5Lvk"]

    public static func allowed(_ data: Data) -> Bool { blockedVideos.allSatisfy { data.range(of: Data($0.utf8)) == nil } }

    public static func tag(_ lang: String) -> String { lang == "zh" ? "zh-Hans" : lang }

    public static func bands(_ data: Data, lang: String) -> [Int] {
        InputStage.bandRanks.filter { !bandFiles(data, lang: lang, bands: [$0]).isEmpty }
    }

    public static func info(_ data: Data, lang: String) -> InputInfo? {
        guard file(data, lang: lang) != nil, let o = langs(data)?[lang] as? [String: Any] else { return nil }
        let share = ((o["coverage"] as? [String: Any])?["tokenShare"] as? NSNumber)?.doubleValue
        return InputInfo(beta: o["status"] as? String != "stable", share: share.flatMap { (0...1).contains($0) ? $0 : nil }, bands: bands(data, lang: lang))
    }

    public static func isBand(_ data: Data, lang: String) -> Bool {
        guard let o = try? JSONSerialization.jsonObject(with: data) as? [String: Any] else { return false }
        return o["format"] as? String == "polingual-input-band" && o["lang"] as? String == lang && o["items"] is [Any] && o["units"] is [Any]
    }

    static func langs(_ data: Data) -> [String: Any]? {
        (try? JSONSerialization.jsonObject(with: data) as? [String: Any])?["langs"] as? [String: Any]
    }

    public static func files(_ data: Data) -> Set<String> {
        let ls = langs(data) ?? [:]
        let bundles = ls.values.compactMap { ($0 as? [String: Any])?["file"] as? String }.filter { $0.range(of: file, options: .regularExpression) != nil }
        if bundles.isEmpty { return [] }
        return Set(bundles + ls.keys.flatMap { bandFiles(data, lang: $0, bands: InputStage.bandRanks) })
    }

    public static func digestOk(_ name: String, _ data: Data) -> Bool {
        guard name.hasSuffix(".json"), let want = name.dropLast(5).split(separator: ".").last, want.count >= 8 else { return false }
        let hex = SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
        return hex.hasPrefix(want)
    }

    public static func file(_ data: Data, lang: String) -> String? {
        guard let f = (langs(data)?[lang] as? [String: Any])?["file"] as? String, f.range(of: file, options: .regularExpression) != nil else { return nil }
        return f
    }
}

public enum InputFetch: Sendable {
    case data(Data), offline, failed
}

public enum InputLevel: Hashable, Sendable {
    case starter
    case band(Int)
}

public struct InputInfo: Hashable, Sendable {
    public var beta: Bool
    public var share: Double?
    public var bands: [Int]

    public var percent: Int? { share.map { Int(($0 * 10_000).rounded(.down) / 100) } }
}

public struct InputLevelList: Hashable, Sendable {
    public var levels: [InputLevel]
    public var info: InputInfo
}

public struct InputPage: Sendable {
    public var part = 0
    public var parts = 0
    public var info: InputInfo?
    public var sets: InputLoad<InputBundle>
}

public struct InputPager: Equatable, Sendable {
    public private(set) var part = 0
    public private(set) var parts = 0
    public private(set) var loading = true
    public private(set) var request = 0

    public init() {}

    public var canNext: Bool { !loading && part + 1 < parts }
    public var canPrevious: Bool { !loading && part > 0 }

    public mutating func next() { if canNext { go(part + 1) } }

    public mutating func previous() { if canPrevious { go(part - 1) } }

    public mutating func retry() { if !loading { go(part) } }

    public mutating func begin() { loading = true }

    public mutating func finish(_ page: InputPage) {
        loading = false
        guard page.parts > 0 else { return }
        part = page.part
        parts = page.parts
    }

    mutating func go(_ index: Int) {
        part = index
        loading = true
        request += 1
    }
}

public enum InputLoad<Value: Sendable>: Sendable {
    case ready(Value), empty, offline, badData
}

public final class InputRepo: @unchecked Sendable {
    public static let maxManifestBytes = 512 * 1024
    public static let maxFileBytes = 8 * 1024 * 1024
    public static let maxCacheBytes = 64 * 1024 * 1024
    public static let requestTimeout: TimeInterval = 20
    public static let resourceTimeout: TimeInterval = 60

    let dir: URL
    let cacheCap: Int
    let base: String
    let bandBase: String?
    let debug: Bool
    let load: @Sendable (URL) async -> InputFetch

    public init(load: @escaping @Sendable (URL) async -> InputFetch, dir: URL, base: String, bandBase: String? = nil, debug: Bool = false, cacheCap: Int = InputRepo.maxCacheBytes) {
        self.dir = dir; self.base = base; self.bandBase = bandBase; self.debug = debug; self.cacheCap = cacheCap; self.load = load
    }

    public convenience init(dir: URL, base: String, bandBase: String? = nil, debug: Bool = false, cacheCap: Int = InputRepo.maxCacheBytes, fetch: @escaping @Sendable (URL) async -> Data?) {
        self.init(load: { url in await fetch(url).map(InputFetch.data) ?? .offline }, dir: dir, base: base, bandBase: bandBase, debug: debug, cacheCap: cacheCap)
    }

    static let session: URLSession = {
        let c = URLSessionConfiguration.default
        c.timeoutIntervalForRequest = requestTimeout
        c.timeoutIntervalForResource = resourceTimeout
        c.urlCache = nil
        return URLSession(configuration: c)
    }()

    public convenience init(dir: URL, base: String, bandBase: String?, debug: Bool) {
        self.init(load: { url in
            do {
                let (d, r) = try await InputRepo.session.data(from: url)
                return (r as? HTTPURLResponse)?.statusCode == 200 && d.count <= InputRepo.maxFileBytes ? .data(d) : .failed
            } catch { return .offline }
        }, dir: dir, base: base, bandBase: bandBase, debug: debug)
    }

    func get(_ url: URL, max: Int) async -> Data? {
        guard case .data(let d) = await load(url), d.count <= max, InputManifest.allowed(d) else { return nil }
        return d
    }

    func cached(_ name: String) -> Data? { try? Data(contentsOf: dir.appendingPathComponent(name)) }

    func verified(_ name: String) -> Data? {
        guard let d = cached(name) else { return nil }
        if d.count <= Self.maxFileBytes && InputManifest.digestOk(name, d) && InputManifest.allowed(d) { return d }
        try? FileManager.default.removeItem(at: dir.appendingPathComponent(name))
        return nil
    }

    func store(_ name: String, _ data: Data) {
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        try? data.write(to: dir.appendingPathComponent(name), options: .atomic)
        evict(keeping: name)
    }

    func evict(keeping keep: String) {
        let fm = FileManager.default
        guard let urls = try? fm.contentsOfDirectory(at: dir, includingPropertiesForKeys: [.fileSizeKey, .contentModificationDateKey]) else { return }
        var files = urls.compactMap { u -> (URL, Int, Date)? in
            guard let v = try? u.resourceValues(forKeys: [.fileSizeKey, .contentModificationDateKey]), let size = v.fileSize else { return nil }
            return (u, size, v.contentModificationDate ?? .distantPast)
        }
        var total = files.reduce(0) { $0 + $1.1 }
        files.sort { $0.2 < $1.2 }
        for (u, size, _) in files where total > cacheCap {
            let n = u.lastPathComponent
            if n == "manifest.json" || n == keep { continue }
            try? fm.removeItem(at: u)
            total -= size
        }
    }

    func prune(_ manifest: Data) {
        let keep = InputManifest.files(manifest)
        guard !keep.isEmpty, let names = try? FileManager.default.contentsOfDirectory(atPath: dir.path) else { return }
        for n in names where n != "manifest.json" && !keep.contains(n) { try? FileManager.default.removeItem(at: dir.appendingPathComponent(n)) }
    }

    func url(_ name: String) -> URL? { URL(string: "\(base.hasSuffix("/") ? String(base.dropLast()) : base)/\(name)") }

    func manifest() async -> InputLoad<Data> {
        var result: InputLoad<Data> = .badData
        if let u = url("manifest.json") {
            switch await load(u) {
            case .data(let d) where d.count <= Self.maxManifestBytes && !InputManifest.files(d).isEmpty && InputManifest.allowed(d):
                if d != cached("manifest.json") {
                    store("manifest.json", d)
                    prune(d)
                }
                return .ready(d)
            case .data, .failed: result = .badData
            case .offline: result = .offline
            }
        }
        if let d = cached("manifest.json"), !InputManifest.files(d).isEmpty { return .ready(d) }
        return result
    }

    func file(_ name: String, at url: URL?, valid: (Data) -> Bool) async -> InputLoad<Data> {
        if let d = verified(name), valid(d) { return .ready(d) }
        guard let url else { return .badData }
        switch await load(url) {
        case .data(let d) where d.count <= Self.maxFileBytes && InputManifest.digestOk(name, d) && InputManifest.allowed(d) && valid(d):
            store(name, d)
            return .ready(d)
        case .data, .failed: return .badData
        case .offline: return .offline
        }
    }

    public func catalog(_ codes: [String]) async -> InputLoad<[String: InputInfo]> {
        switch await manifest() {
        case .ready(let m):
            return .ready(Dictionary(uniqueKeysWithValues: Set(codes).compactMap { code in InputManifest.info(m, lang: InputManifest.tag(code)).map { (code, $0) } }))
        case .empty: return .empty
        case .offline: return .offline
        case .badData: return .badData
        }
    }

    public func levels(_ lang: String) async -> InputLoad<InputLevelList> {
        switch await manifest() {
        case .ready(let m):
            guard let info = InputManifest.info(m, lang: InputManifest.tag(lang)) else { return .empty }
            let bands = InputManifest.bandBase(bandBase, debug: debug) == nil ? [] : info.bands
            return .ready(InputLevelList(levels: [.starter] + bands.map(InputLevel.band), info: info))
        case .empty: return .empty
        case .offline: return .offline
        case .badData: return .badData
        }
    }

    public func sets(_ lang: String, level: InputLevel, part: Int = 0) async -> InputPage {
        let tag = InputManifest.tag(lang)
        let manifest: Data
        switch await self.manifest() {
        case .ready(let m): manifest = m
        case .empty: return InputPage(sets: .empty)
        case .offline: return InputPage(sets: .offline)
        case .badData: return InputPage(sets: .badData)
        }
        guard let info = InputManifest.info(manifest, lang: tag) else { return InputPage(sets: .empty) }
        let names: [String]
        let root: String?
        switch level {
        case .starter:
            names = InputManifest.file(manifest, lang: tag).map { [$0] } ?? []
            root = nil
        case .band(let rank):
            root = InputManifest.bandBase(bandBase, debug: debug)
            names = root == nil ? [] : InputManifest.bandFiles(manifest, lang: tag, bands: [rank])
        }
        guard !names.isEmpty else { return InputPage(info: info, sets: .empty) }
        let at = min(max(0, part), names.count - 1)
        let name = names[at]
        let got = await file(name, at: root.map { URL(string: "\($0)/\(name)") } ?? url(name)) {
            level == .starter ? InputStage.parseBundle($0) != nil : InputManifest.isBand($0, lang: tag)
        }
        return InputPage(part: at, parts: names.count, info: info, sets: Self.shown(got, level: level, tag: tag))
    }

    static func shown(_ got: InputLoad<Data>, level: InputLevel, tag: String) -> InputLoad<InputBundle> {
        switch got {
        case .ready(let d):
            let whole = level == .starter ? InputStage.parseBundle(d) : InputStage.mergeBands(InputBundle(lang: tag, items: [], units: []), bands: [d])
            guard let whole, whole.lang == tag else { return .badData }
            let sets = InputStage.sentenceSets(whole)
            return sets.units.isEmpty ? .empty : .ready(sets)
        case .empty: return .empty
        case .offline: return .offline
        case .badData: return .badData
        }
    }

    public func bundle(_ lang: String, bands: [Int] = []) async -> InputBundle? {
        guard let (manifest, b) = await base(lang) else { return nil }
        guard let root = InputManifest.bandBase(bandBase, debug: debug) else { return b }
        var parts: [Data?] = []
        for f in InputManifest.bandFiles(manifest, lang: lang, bands: bands) {
            if let d = verified(f) { parts.append(d); continue }
            guard let u = URL(string: "\(root)/\(f)"), let d = await get(u, max: Self.maxFileBytes), InputManifest.digestOk(f, d), InputManifest.isBand(d, lang: lang) else { parts.append(nil); continue }
            store(f, d)
            parts.append(d)
        }
        return InputStage.mergeBands(b, bands: parts)
    }

    func base(_ lang: String) async -> (Data, InputBundle)? {
        var fresh: Data?
        if let u = url("manifest.json"), let d = await get(u, max: Self.maxManifestBytes), !InputManifest.files(d).isEmpty { fresh = d }
        if let f = fresh, f != cached("manifest.json") {
            store("manifest.json", f)
            prune(f)
        }
        guard let manifest = fresh ?? cached("manifest.json"), let file = InputManifest.file(manifest, lang: lang) else { return nil }
        if let d = verified(file), let b = InputStage.parseBundle(d) { return (manifest, b) }
        guard let u = url(file), let d = await get(u, max: Self.maxFileBytes), InputManifest.digestOk(file, d), let b = InputStage.parseBundle(d) else { return nil }
        store(file, d)
        return (manifest, b)
    }
}

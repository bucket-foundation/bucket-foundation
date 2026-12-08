import Foundation
import Testing
@testable import BucketKit

final class HeldTransport: Transport, @unchecked Sendable {
    let inner: BucketAPI
    let pulls = LockedBox(false)
    let sends = LockedBox(false)
    let pulling = LockedBox(0)
    let sending = LockedBox<[String]>([])
    let sent = LockedBox<[(token: String, body: String)]>([])

    init(_ inner: BucketAPI) { self.inner = inner }

    func send(_ request: URLRequest) async throws -> (Data, HTTPURLResponse) {
        let post = request.httpMethod == "POST"
        let bearer = request.value(forHTTPHeaderField: "authorization") ?? ""
        guard request.url?.path.hasSuffix("api/academy/progress") == true else { return try await inner.transport.send(request) }
        if post {
            let body = String(decoding: request.httpBody ?? Data(), as: UTF8.self)
            sending.mutate { $0.append(body) }
            while sends.value { try? await Task.sleep(for: .milliseconds(5)) }
            sent.mutate { $0.append((bearer, body)) }
            return try await inner.transport.send(request)
        }
        let reply = try await inner.transport.send(request)
        if bearer != "Bearer b" {
            pulling.mutate { $0 += 1 }
            while pulls.value { try? await Task.sleep(for: .milliseconds(5)) }
        }
        return reply
    }
}

@MainActor
@Suite(.timeLimit(.minutes(1))) struct LangStoreLateMergeTests {
    static let system = LangStoreSyncTests.system
    static let branch = LangStoreSyncTests.branch
    static let hola = cardId("es", "hola")
    static let adios = cardId("es", "adios")

    func until(_ check: () -> Bool) async {
        for _ in 0..<1500 where !check() { try? await Task.sleep(for: .milliseconds(5)) }
        #expect(check())
    }

    func disk(_ items: [String] = ["adios"], owner: String? = "user-a") -> MemoryLangDisk {
        let d = MemoryLangDisk()
        d.write("systems.json", JSON.data(SystemsDoc(systems: [Self.system]).js))
        var s = EngineState()
        for item in items { s = gradeCard(s, "es", item, 3, now: 1_500, tz: "UTC") }
        d.write("branch-\(Self.branch).json", JSON.data(s.js))
        if let owner { d.write("owner.json", Data(owner.utf8)) }
        return d
    }

    func store(_ held: HeldTransport, _ disk: LangDisk, token: LockedBox<String?> = LockedBox("a"), clock: LockedBox<Double> = LockedBox(2_000)) -> LangStore {
        LangStore(api: BucketAPI(transport: held), disk: disk, cache: MemoryLangDisk(), seed: LangStoreLateMergeTests.seed, token: { token.value }, now: { clock.value })
    }

    nonisolated static let seed: @Sendable (String) -> Data? = { name in
        let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().appendingPathComponent("../../../Shared/Corpus").standardized
        return try? Data(contentsOf: root.appendingPathComponent(name))
    }

    @Test func aReplyForTheFirstAccountNeverReachesTheSecond() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        held.pulls.mutate { $0 = true }
        let token = LockedBox<String?>("a")
        let disk = disk()
        let s = store(held, disk, token: token)
        let loading = Task { await s.load() }
        await until { held.pulling.value > 0 }
        try? await Task.sleep(for: .milliseconds(3_400))
        server.branches.mutate { $0 = [:] }
        token.mutate { $0 = nil }
        token.mutate { $0 = "b" }
        let signIn = Task { await s.syncAfterSignIn(account: "user-b", keep: .account) }
        try? await Task.sleep(for: .milliseconds(200))
        held.pulls.mutate { $0 = false }
        await loading.value
        await signIn.value
        try? await Task.sleep(for: .milliseconds(1_500))
        await s.flush()
        #expect(s.systems.isEmpty)
        #expect(disk.read("owner.json") == Data("user-b".utf8))
        #expect(s.readLocalSystems().systems.isEmpty && s.readLocal(Self.branch) == nil)
        #expect(!held.sent.value.contains { $0.token == "Bearer b" && ($0.body.contains(Self.hola) || $0.body.contains(Self.adios) || $0.body.contains("Spanish")) })
        #expect(server.branches.value[Self.branch] == nil)
    }

    @Test func aResyncReplyForTheFirstAccountNeverReachesTheSecond() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        let token = LockedBox<String?>("a")
        let disk = disk()
        let s = store(held, disk, token: token)
        await s.load()
        held.sent.mutate { $0 = [] }
        held.pulls.mutate { $0 = true }
        let before = held.pulling.value
        let syncing = Task { await s.resync() }
        await until { held.pulling.value > before }
        server.branches.mutate { $0 = [:] }
        token.mutate { $0 = "b" }
        await s.syncAfterSignIn(account: "user-b", keep: .account)
        held.pulls.mutate { $0 = false }
        await syncing.value
        #expect(s.systems.isEmpty && s.readLocalSystems().systems.isEmpty && s.readLocal(Self.branch) == nil)
        #expect(!held.sent.value.contains { $0.token == "Bearer b" && $0.body.contains(Self.hola) })
    }

    @Test func anOpenProgressChoiceDropsTheOldReplyAndSendsNothing() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        let token = LockedBox<String?>("a")
        let disk = disk()
        let s = store(held, disk, token: token)
        await s.load()
        s.grade("s1", lang: "es", itemId: "gracias", rating: 3)
        let saved = s.readLocal(Self.branch)
        held.sent.mutate { $0 = [] }
        held.pulls.mutate { $0 = true }
        let before = held.pulling.value
        let syncing = Task { await s.resync() }
        await until { held.pulling.value > before }
        token.mutate { $0 = "b" }
        let choice = ProgressChoice()
        let run = choice.signedIn(s, account: "user-b")
        for _ in 0..<400 where choice.ask == nil { try? await Task.sleep(for: .milliseconds(5)) }
        #expect(choice.ask != nil)
        held.pulls.mutate { $0 = false }
        await syncing.value
        try? await Task.sleep(for: .milliseconds(1_500))
        await s.flush()
        await s.resync()
        #expect(held.sent.value.isEmpty)
        #expect(s.readLocal(Self.branch) == saved && s.hasUnsyncedWork)
        choice.choose(.both)
        await run.value
        #expect(s.status != .loading && s.status != .idle)
        #expect(EngineState(js: server.branches.value[Self.branch]).cards.has(cardId("es", "gracias")))
        #expect(!s.hasUnsyncedWork)
    }

    @Test func noProgressIsWrittenBeforeASlowPullAnswers() async {
        let server = LangStoreSyncTests().seeded()
        var remote = EngineState()
        for n in 0..<12 { remote = gradeCard(remote, "es", "w\(n)", 3, now: 1_800, tz: "UTC") }
        server.branches.mutate { $0[Self.branch] = remote.js }
        let held = HeldTransport(server.api)
        held.pulls.mutate { $0 = true }
        let disk = disk()
        let before = disk.read("branch-\(Self.branch).json")
        let s = store(held, disk)
        let loading = Task { await s.load() }
        await until { held.pulling.value > 0 }
        try? await Task.sleep(for: .milliseconds(3_400))
        #expect(s.status == .loading)
        s.grade("s1", lang: "es", itemId: "gracias", rating: 3)
        s.queue("s1", lang: "es", itemId: "uno")
        #expect(disk.read("branch-\(Self.branch).json") == before && !s.hasUnsyncedWork)
        held.pulls.mutate { $0 = false }
        await loading.value
        await until { s.state("s1").cards.has(cardId("es", "w0")) }
        let merged = s.state("s1")
        s.grade("s1", lang: "es", itemId: "gracias", rating: 3)
        await s.flush()
        let day = dayKey(2_000)
        let sent = EngineState(js: server.branches.value[Self.branch])
        #expect(merged.xp == remote.xp && sent.xp > remote.xp)
        #expect((sent.history[day]?.new ?? 0) == (remote.history[day]?.new ?? 0) + 1)
    }

    @Test func aSetEditDuringAResyncSendStaysPending() async throws {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        let clock = LockedBox<Double>(2_000)
        let disk = disk()
        let s = store(held, disk, clock: clock)
        await s.load()
        server.branches.mutate { $0[LangStore.systemsBranch] = nil }
        held.sends.mutate { $0 = true }
        held.sending.mutate { $0 = [] }
        let syncing = Task { await s.resync() }
        await until { !held.sending.value.isEmpty }
        held.pulls.mutate { $0 = true }
        clock.mutate { $0 = 3_000 }
        let edit = Task { await s.rename("s1", to: "Mine") }
        await until { s.readLocalSystems().systems.first?.name == "Mine" }
        held.sends.mutate { $0 = false }
        await syncing.value
        #expect(s.hasUnsyncedWork)
        held.pulls.mutate { $0 = false }
        await edit.value
        #expect(SystemsDoc(js: server.branches.value[LangStore.systemsBranch]).systems.first?.name == "Mine")
        #expect(s.system("s1")?.name == "Mine" && !s.hasUnsyncedWork)
    }

    @Test func aPushAndAResyncNeverSendTheSameBranchTogether() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        let s = store(held, disk())
        await s.load()
        s.grade("s1", lang: "es", itemId: "gracias", rating: 3)
        held.sends.mutate { $0 = true }
        held.sending.mutate { $0 = [] }
        let push = Task { await s.push("s1", Self.branch) }
        await until { held.sending.value.count == 1 }
        s.grade("s1", lang: "es", itemId: "uno", rating: 3)
        let syncing = Task { await s.resync() }
        try? await Task.sleep(for: .milliseconds(300))
        #expect(held.sending.value.count == 1)
        held.sends.mutate { $0 = false }
        await push.value
        await syncing.value
        await s.flush()
        let last = EngineState(js: server.branches.value[Self.branch])
        for item in ["hola", "adios", "gracias", "uno"] { #expect(last.cards.has(cardId("es", item))) }
        #expect(last == s.state("s1") && !s.hasUnsyncedWork)
    }

    @Test func aSlowPullOpensLocalProgressThenMergesTheServer() async {
        let server = LangStoreSyncTests().seeded()
        var remote = EngineState(js: server.branches.value[Self.branch])
        remote = gradeCard(remote, "es", "w0", 3, now: 1_800, tz: "UTC")
        server.branches.mutate { $0[Self.branch] = remote.js }
        let held = HeldTransport(server.api)
        held.pulls.mutate { $0 = true }
        let s = store(held, disk())
        s.pullWait = .milliseconds(300)
        await s.load()
        #expect(s.status == .ready && !s.pulled)
        #expect(s.state("s1").cards.has(Self.adios) && !s.state("s1").cards.has(cardId("es", "w0")))
        held.pulls.mutate { $0 = false }
        await until { s.state("s1").cards.has(cardId("es", "w0")) }
        await until { s.pulled }
        #expect(s.state("s1").cards.has(Self.adios))
    }

    @Test func aFirstLoadWithNoLocalProgressWaitsForThePull() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        held.pulls.mutate { $0 = true }
        let s = store(held, MemoryLangDisk())
        s.pullWait = .milliseconds(100)
        let loading = Task { await s.load() }
        await until { held.pulling.value > 0 }
        try? await Task.sleep(for: .milliseconds(400))
        #expect(s.status == .loading)
        held.pulls.mutate { $0 = false }
        await loading.value
        #expect(s.status == .ready && s.pulled && !s.systems.isEmpty)
    }

    @Test func aForcedReloadWaitsForItsPull() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        let s = store(held, disk())
        s.pullWait = .milliseconds(100)
        await s.load()
        held.pulls.mutate { $0 = true }
        let before = held.pulling.value
        let loading = Task { await s.load(force: true) }
        await until { held.pulling.value > before }
        try? await Task.sleep(for: .milliseconds(400))
        #expect(s.status == .loading)
        held.pulls.mutate { $0 = false }
        await loading.value
        #expect(s.status == .ready && s.pulled)
    }

    @Test func aNewerServerReviewWins() async {
        let server = LangStoreSyncTests().seeded()
        let newer = gradeCard(EngineState(), "es", "adios", 1, now: 1_900, tz: "UTC")
        server.branches.mutate { $0[Self.branch] = newer.js }
        let s = store(HeldTransport(server.api), disk())
        await s.load()
        #expect(s.state("s1").cards[Self.adios] == newer.cards[Self.adios])
        #expect(EngineState(js: server.branches.value[Self.branch]).cards[Self.adios] == newer.cards[Self.adios])
    }

    @Test(arguments: [true, false]) func aFailedPullOrNoSessionStillOpensForStudy(signedIn: Bool) async {
        let server = LangServer()
        server.online.mutate { $0 = false }
        let held = HeldTransport(server.api)
        let disk = disk(owner: signedIn ? "user-a" : nil)
        let s = store(held, disk, token: LockedBox(signedIn ? "a" : nil))
        await s.load()
        #expect(s.status == .ready && !s.pulled)
        s.grade("s1", lang: "es", itemId: "gracias", rating: 3)
        #expect(s.readLocal(Self.branch)?.cards.has(cardId("es", "gracias")) == true && s.hasUnsyncedWork)
    }
}

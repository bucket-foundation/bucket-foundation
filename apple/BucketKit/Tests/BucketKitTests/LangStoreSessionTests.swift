import Foundation
import Testing
@testable import BucketKit

@MainActor
@Suite(.timeLimit(.minutes(1))) struct LangStoreSessionTests {
    static let branch = LangStoreSyncTests.branch
    let kit = LangStoreLateMergeTests()

    func store(_ held: HeldTransport, _ disk: LangDisk, user: LockedBox<String?>, token: LockedBox<String?>) -> LangStore {
        LangStore(api: BucketAPI(transport: held), disk: disk, cache: MemoryLangDisk(), seed: LangStoreLateMergeTests.seed, user: { user.value }, token: { token.value }, now: { 2_000 })
    }

    @Test func aNewUserBeforeTheSignInHookGetsNothingOld() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        held.pulls.mutate { $0 = true }
        let user = LockedBox<String?>("user-a"), token = LockedBox<String?>("a")
        let disk = kit.disk()
        let before = disk.read("branch-\(Self.branch).json")
        let s = store(held, disk, user: user, token: token)
        let loading = Task { await s.load() }
        await kit.until { held.pulling.value > 0 }
        user.mutate { $0 = nil }
        token.mutate { $0 = nil }
        user.mutate { $0 = "user-b" }
        token.mutate { $0 = "b" }
        held.pulls.mutate { $0 = false }
        await loading.value
        await s.resync()
        await s.flush()
        #expect(held.sent.value.isEmpty && !s.pulled)
        #expect(disk.read("branch-\(Self.branch).json") == before)
        server.branches.mutate { $0 = [:] }
        await s.syncAfterSignIn(account: "user-b", keep: .account)
        #expect(s.systems.isEmpty && s.readLocalSystems().systems.isEmpty && held.sent.value.isEmpty)
    }

    @Test func aSwitchDuringASendStopsTheRestAndKeepsWorkPending() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        let user = LockedBox<String?>("user-a"), token = LockedBox<String?>("a")
        let s = store(held, kit.disk(), user: user, token: token)
        await s.load()
        s.grade("s1", lang: "es", itemId: "gracias", rating: 3)
        held.sent.mutate { $0 = [] }
        held.sending.mutate { $0 = [] }
        held.sends.mutate { $0 = true }
        let syncing = Task { await s.resync() }
        await kit.until { held.sending.value.count == 1 }
        user.mutate { $0 = "user-b" }
        token.mutate { $0 = "b" }
        held.sends.mutate { $0 = false }
        await syncing.value
        await s.flush()
        #expect(held.sent.value.allSatisfy { $0.token == "Bearer a" } && held.sent.value.count == 1)
        #expect(s.hasUnsyncedWork)
    }

    @Test func anOrdinaryTokenRefreshKeepsTheReply() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        held.pulls.mutate { $0 = true }
        let user = LockedBox<String?>("user-a"), token = LockedBox<String?>("a")
        let s = store(held, kit.disk(), user: user, token: token)
        let loading = Task { await s.load() }
        await kit.until { held.pulling.value > 0 }
        token.mutate { $0 = "a2" }
        held.pulls.mutate { $0 = false }
        await loading.value
        #expect(s.pulled && s.state("s1").cards.has(LangStoreLateMergeTests.hola) && s.state("s1").cards.has(LangStoreLateMergeTests.adios))
        #expect(held.sent.value.map(\.token) == ["Bearer a"])
        s.grade("s1", lang: "es", itemId: "gracias", rating: 3)
        await s.flush()
        #expect(held.sent.value.last?.token == "Bearer a2" && !s.hasUnsyncedWork)
    }

    @Test func anExpiredSessionDuringTheLoadStillOpensLocalProgress() async {
        let held = HeldTransport(LangStoreSyncTests().seeded().api)
        held.pulls.mutate { $0 = true }
        let user = LockedBox<String?>("user-a"), token = LockedBox<String?>("a")
        let s = store(held, kit.disk(), user: user, token: token)
        let loading = Task { await s.load() }
        await kit.until { held.pulling.value > 0 }
        user.mutate { $0 = nil }
        token.mutate { $0 = nil }
        held.pulls.mutate { $0 = false }
        await loading.value
        #expect(s.status == .ready && !s.pulled && held.sent.value.isEmpty)
        #expect(!s.state("s1").cards.has(LangStoreLateMergeTests.hola))
        s.grade("s1", lang: "es", itemId: "gracias", rating: 3)
        #expect(s.hasUnsyncedWork)
    }

    @Test(arguments: [ProgressKeep.both, .device, .account]) func everyChoiceMadeDuringALoadEndsReady(_ keep: ProgressKeep) async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        held.pulls.mutate { $0 = true }
        let user = LockedBox<String?>(nil), token = LockedBox<String?>("guest")
        let s = store(held, kit.disk(owner: nil), user: user, token: token)
        let loading = Task { await s.load() }
        await kit.until { held.pulling.value > 0 }
        user.mutate { $0 = "user-b" }
        token.mutate { $0 = "b" }
        let choice = ProgressChoice()
        let run = choice.signedIn(s, account: "user-b")
        await kit.until { choice.ask != nil }
        await s.load()
        #expect(held.sent.value.isEmpty && s.status == .idle)
        choice.choose(keep)
        await run.value
        held.pulls.mutate { $0 = false }
        await loading.value
        #expect(s.status == .ready && s.pulled && !s.hasUnsyncedWork)
        #expect(s.state("s1").cards.has(LangStoreLateMergeTests.hola) == (keep != .device))
        #expect(s.state("s1").cards.has(LangStoreLateMergeTests.adios) == (keep != .account))
    }

    @Test func signOutDropsTheReplyAndTheNextSignInLoads() async {
        let server = LangStoreSyncTests().seeded()
        let held = HeldTransport(server.api)
        held.pulls.mutate { $0 = true }
        let user = LockedBox<String?>("user-a"), token = LockedBox<String?>("a")
        let s = store(held, kit.disk(), user: user, token: token)
        let loading = Task { await s.load() }
        await kit.until { held.pulling.value > 0 }
        user.mutate { $0 = nil }
        token.mutate { $0 = nil }
        s.clearLocal()
        held.pulls.mutate { $0 = false }
        await loading.value
        #expect(s.systems.isEmpty && !s.hasLocalSystems && held.sent.value.isEmpty)
        user.mutate { $0 = "user-a" }
        token.mutate { $0 = "a" }
        await s.syncAfterSignIn(account: "user-a")
        #expect(s.status == .ready && s.pulled && s.state("s1").cards.has(LangStoreLateMergeTests.hola))
    }
}

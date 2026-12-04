import Foundation

public enum PolyboardStatus: String, Decodable, Sendable {
    case waiting, playing, done
}

public struct PolyboardSeat: Decodable, Sendable, Equatable, Identifiable {
    public let id: String
    public let name: String
    public let score: Int
    public let resigned: Bool
    public let tiles: Int
    public let used: [String]
}

public struct PolyboardPlayedWord: Decodable, Sendable, Equatable {
    public let word: String
    public let lang: String
    public let score: Int
    public let fresh: Bool
}

public struct PolyboardMoveLog: Decodable, Sendable, Equatable {
    public let by: String
    public let kind: String
    public let cells: [Int]
    public let words: [PolyboardPlayedWord]
    public let score: Int
    public let at: String
}

public struct PolyboardMatch: Decodable, Sendable, Equatable, Identifiable {
    public let id: String
    public let code: String
    public let langs: [String]
    public let size: Int
    public let seats: Int
    public let status: PolyboardStatus
    public let me: String
    public let turn: String?
    public let players: [PolyboardSeat]
    public let board: [Int: String]
    public let rack: [String]
    public let bagCount: Int
    public let moves: [PolyboardMoveLog]
    public let version: Int
    public let updatedAt: String

    enum Keys: String, CodingKey {
        case id, code, langs, size, seats, status, me, turn, players, board, rack, bagCount, moves, version, updatedAt
    }

    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: Keys.self)
        id = try c.decode(String.self, forKey: .id)
        code = try c.decode(String.self, forKey: .code)
        langs = try c.decode([String].self, forKey: .langs)
        size = try c.decode(Int.self, forKey: .size)
        seats = try c.decode(Int.self, forKey: .seats)
        status = try c.decode(PolyboardStatus.self, forKey: .status)
        me = try c.decode(String.self, forKey: .me)
        turn = try c.decodeIfPresent(String.self, forKey: .turn)
        players = try c.decode([PolyboardSeat].self, forKey: .players)
        let raw = try c.decode([String: String].self, forKey: .board)
        board = Dictionary(uniqueKeysWithValues: raw.compactMap { k, v in Int(k).map { ($0, v) } })
        rack = try c.decode([String].self, forKey: .rack)
        bagCount = try c.decode(Int.self, forKey: .bagCount)
        moves = try c.decode([PolyboardMoveLog].self, forKey: .moves)
        version = try c.decode(Int.self, forKey: .version)
        updatedAt = try c.decode(String.self, forKey: .updatedAt)
    }

    public var myTurn: Bool { status == .playing && turn == me }
    public var mine: PolyboardSeat? { players.first { $0.id == me } }
    public var usedLangs: Set<String> { Set(mine?.used ?? []) }
    public var turnName: String? { players.first { $0.id == turn }?.name }
    public var leader: PolyboardSeat? { players.filter { !$0.resigned }.max { $0.score < $1.score } }
}

public struct PolyboardClaim: Sendable, Equatable {
    public let word: String
    public let lang: String
}

public enum PolyboardRules {
    public static func matchId(_ userInfo: [AnyHashable: Any]) -> String? {
        userInfo["polyboard"] as? String
    }

    public static let maxSeats = 4
    public static let minLangs = 2
    public static let maxLangs = 4
    public static let serverLangs: Set<String> = ["ang", "cs", "de", "en", "es", "fi", "fr", "id", "it", "la", "nl", "pl", "pt", "sv", "tr", "vi"]

    public static func claims(_ move: BoardMove) -> [PolyboardClaim] {
        move.words.map { PolyboardClaim(word: $0.word, lang: $0.entry.lang) }
    }

    public static func matchLangs(_ targets: [String], items: [LangItem]) -> [String] {
        Array(Polyboard.boardLangs(targets.filter(serverLangs.contains), items: items).prefix(maxLangs))
    }
}

struct PolyboardReply: Decodable { let match: PolyboardMatch }
struct PolyboardListReply: Decodable { let matches: [PolyboardMatch] }
struct PolyboardPoll: Decodable {
    let changed: Bool
    let match: PolyboardMatch?
}

extension BucketAPI {
    public func polyboardMatches(token: String) async throws -> [PolyboardMatch] {
        let r: PolyboardListReply = try await groupCall("api/academy/polyboard/list", token: token)
        return r.matches
    }

    public func createPolyboard(token: String, langs: [String], seats: Int, displayName: String) async throws -> PolyboardMatch {
        let r: PolyboardReply = try await groupCall("api/academy/polyboard/create", token: token, body: [
            "langs": .list(langs), "seats": .number(seats), "displayName": .text(displayName),
        ])
        return r.match
    }

    public func joinPolyboard(token: String, code: String, displayName: String) async throws -> PolyboardMatch {
        let r: PolyboardReply = try await groupCall("api/academy/polyboard/join", token: token, body: ["code": .text(code), "displayName": .text(displayName)])
        return r.match
    }

    public func startPolyboard(token: String, matchId: String) async throws -> PolyboardMatch {
        let r: PolyboardReply = try await groupCall("api/academy/polyboard/start", token: token, body: ["matchId": .text(matchId)])
        return r.match
    }

    public func polyboardState(token: String, matchId: String, since: Int?) async throws -> PolyboardMatch? {
        var q = ["matchId": matchId]
        if let since { q["since"] = String(since) }
        let r: PolyboardPoll = try await groupCall("api/academy/polyboard/state", query: q, token: token)
        return r.changed ? r.match : nil
    }

    public func playPolyboard(token: String, matchId: String, placed: [Int: String], claims: [PolyboardClaim]) async throws -> PolyboardMatch {
        let tiles: [Field] = placed.keys.sorted().map { .object(["cell": .number($0), "letter": .text(placed[$0] ?? "")]) }
        let words: [Field] = claims.map { .object(["word": .text($0.word), "lang": .text($0.lang)]) }
        let r: PolyboardReply = try await groupCall("api/academy/polyboard/move", token: token, body: ["matchId": .text(matchId), "tiles": .items(tiles), "words": .items(words)])
        return r.match
    }

    public func passPolyboard(token: String, matchId: String) async throws -> PolyboardMatch {
        let r: PolyboardReply = try await groupCall("api/academy/polyboard/pass", token: token, body: ["matchId": .text(matchId)])
        return r.match
    }

    public func swapPolyboard(token: String, matchId: String, letters: [String]) async throws -> PolyboardMatch {
        let r: PolyboardReply = try await groupCall("api/academy/polyboard/swap", token: token, body: ["matchId": .text(matchId), "letters": .list(letters)])
        return r.match
    }

    public func resignPolyboard(token: String, matchId: String) async throws -> PolyboardMatch {
        let r: PolyboardReply = try await groupCall("api/academy/polyboard/resign", token: token, body: ["matchId": .text(matchId)])
        return r.match
    }
}

@MainActor
@Observable
public final class PolyboardFriends {
    public private(set) var matches: [PolyboardMatch] = []
    public private(set) var current: PolyboardMatch?
    public private(set) var busy = false
    public private(set) var error: BucketError?
    public private(set) var live: Bool?

    let api: BucketAPI
    let token: @MainActor () async -> String?

    public init(api: BucketAPI, token: @escaping @MainActor () async -> String?) {
        self.api = api
        self.token = token
    }

    public var yourTurnCount: Int { matches.filter(\.myTurn).count }

    public func refresh() async {
        let ok = await run { t in
            self.matches = try await self.api.polyboardMatches(token: t)
        }
        if ok { live = true } else if error == .groupNotFound { live = false }
    }

    public func open(_ match: PolyboardMatch) {
        current = match
        error = nil
    }

    public func open(id: String) async {
        await run { t in
            if let m = try await self.api.polyboardState(token: t, matchId: id, since: nil) { self.adopt(m) }
        }
    }

    public func close() {
        current = nil
    }

    @discardableResult
    public func create(langs: [String], seats: Int, displayName: String) async -> Bool {
        await run { t in self.adopt(try await self.api.createPolyboard(token: t, langs: langs, seats: seats, displayName: displayName)) }
    }

    @discardableResult
    public func join(code: String, displayName: String) async -> Bool {
        await run { t in self.adopt(try await self.api.joinPolyboard(token: t, code: code, displayName: displayName)) }
    }

    public func start() async {
        guard let id = current?.id else { return }
        await run { t in self.adopt(try await self.api.startPolyboard(token: t, matchId: id)) }
    }

    @discardableResult
    public func play(_ placed: [Int: String], move: BoardMove) async -> Bool {
        guard let id = current?.id else { return false }
        return await run { t in self.adopt(try await self.api.playPolyboard(token: t, matchId: id, placed: placed, claims: PolyboardRules.claims(move))) }
    }

    public func pass() async {
        guard let id = current?.id else { return }
        await run { t in self.adopt(try await self.api.passPolyboard(token: t, matchId: id)) }
    }

    public func swap(_ letters: [String]) async {
        guard let id = current?.id else { return }
        await run { t in self.adopt(try await self.api.swapPolyboard(token: t, matchId: id, letters: letters)) }
    }

    public func resign() async {
        guard let id = current?.id else { return }
        await run { t in self.adopt(try await self.api.resignPolyboard(token: t, matchId: id)) }
    }

    public func poll() async {
        guard let m = current, let t = await token() else { return }
        guard let fresh = try? await api.polyboardState(token: t, matchId: m.id, since: m.version), current?.id == fresh.id else { return }
        adopt(fresh)
    }

    func adopt(_ m: PolyboardMatch) {
        current = m
        if let i = matches.firstIndex(where: { $0.id == m.id }) { matches[i] = m } else { matches.insert(m, at: 0) }
    }

    @discardableResult
    func run(_ work: @MainActor @escaping (String) async throws -> Void) async -> Bool {
        guard !busy else { return false }
        busy = true
        defer { busy = false }
        guard let t = await token() else {
            error = .revoked
            return false
        }
        do {
            try await work(t)
            error = nil
            return true
        } catch let e as BucketError {
            error = e
            if case .server(409, "stale_match") = e { await poll() }
            return false
        } catch {
            self.error = .decoding
            return false
        }
    }
}

extension LobbyStore {
    public func polyboardFriends() -> PolyboardFriends {
        PolyboardFriends(api: api, token: { [weak self] in await self?.anyToken() })
    }
}

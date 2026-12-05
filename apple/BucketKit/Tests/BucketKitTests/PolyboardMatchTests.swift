import Foundation
import Testing
@testable import BucketKit

struct PolyboardMatchTests {
    static func view(turn: String? = "a", status: String = "playing", version: Int = 2) -> [String: Any] {
        [
            "id": "m1", "code": "ABC234", "langs": ["en", "es"], "size": 11, "seats": 2, "status": status, "me": "a", "turn": turn ?? NSNull(),
            "players": [
                ["id": "a", "name": "Ana", "score": 8, "resigned": false, "tiles": 7, "used": ["en"]],
                ["id": "b", "name": "Bo", "score": 0, "resigned": false, "tiles": 7, "used": []],
            ],
            "board": ["59": "c", "60": "a", "61": "t"], "rack": ["e", "s"], "bagCount": 70,
            "moves": [["by": "a", "kind": "play", "cells": [59, 60, 61], "words": [["word": "cat", "lang": "en", "score": 8, "fresh": true]], "score": 8, "at": "2026-12-04T10:00:00.000Z"]],
            "version": version, "updatedAt": "2026-12-04T10:00:00.000Z",
        ]
    }

    @Test func decodesTheServerView() throws {
        let m = try JSONDecoder().decode(PolyboardMatch.self, from: json(Self.view()))
        #expect(m.board == [59: "c", 60: "a", 61: "t"])
        #expect(m.myTurn)
        #expect(m.usedLangs == ["en"])
        #expect(m.leader?.id == "a")
        #expect(m.turnName == "Ana")
    }

    @Test func firstMoveOnAnElevenBoardMustCoverTheCenter() {
        let dict = ["cat": [BoardEntry(lang: "en", form: "cat", meaning: "cat")], "se": [BoardEntry(lang: "es", form: "se", meaning: "itself")]]
        #expect(Polyboard.center(size: 11) == 60)
        #expect(Polyboard.check([:], placed: [0: "c", 1: "a", 2: "t"], dictionary: dict, used: [], size: 11) == .bad(.center))
        guard case .ok(let move) = Polyboard.check([:], placed: [59: "c", 60: "a", 61: "t"], dictionary: dict, used: [], size: 11) else {
            Issue.record("rejected")
            return
        }
        #expect(move.score == 8)
        #expect(PolyboardRules.claims(move) == [PolyboardClaim(word: "cat", lang: "en")])
    }

    @Test func premiumsScaleWithTheBoard() {
        #expect(Polyboard.premium(120, size: 11) == .tripleWord)
        #expect(Polyboard.premium(12, size: 11) == .doubleWord)
        #expect(Polyboard.premium(5, size: 11) == .doubleLetter)
    }

    @Test @MainActor func playSendsTilesAndClaimsAndAdoptsTheReply() async throws {
        let sent = LockedBox<[String]>([])
        let api = BucketAPI(transport: StubTransport { r in
            let body = r.httpBody.flatMap { String(data: $0, encoding: .utf8) } ?? ""
            sent.mutate { $0.append("\(r.url!.path) \(body)") }
            switch r.url!.path {
            case "/api/academy/polyboard/list": return (200, json(["matches": [Self.view()]]))
            case "/api/academy/polyboard/move": return (200, json(["match": Self.view(turn: "b", version: 3)]))
            default: return (409, json(["error": "stale_match"]))
            }
        }, cacheDir: nil)
        let store = PolyboardFriends(api: api, token: { "t" })
        await store.refresh()
        #expect(store.yourTurnCount == 1)
        store.open(try #require(store.matches.first))
        let move = BoardMove(words: [BoardWord(word: "se", entry: BoardEntry(lang: "es", form: "se", meaning: "itself"), cells: [71, 72], score: 4, newLanguage: true)], score: 4, bingo: false)
        #expect(await store.play([72: "e"], move: move))
        #expect(store.current?.turn == "b")
        #expect(store.yourTurnCount == 0)
        let call = try #require(sent.value.last)
        #expect(call.contains("\"cell\":72"))
        #expect(call.contains("\"lang\":\"es\""))
        await store.pass()
        #expect(store.error == .server(409, "stale_match"))
    }

    @Test @MainActor func noTokenMeansRevoked() async {
        let store = PolyboardFriends(api: BucketAPI(transport: StubTransport { _ in (200, json([:])) }, cacheDir: nil), token: { nil })
        #expect(await store.create(langs: ["en", "es"], seats: 2, displayName: "Ana") == false)
        #expect(store.error == .revoked)
    }
}

struct PolyboardMatchLinkTests {
    @Test func pushPayloadNamesTheMatch() {
        #expect(PolyboardRules.matchId(["polyboard": "m1", "aps": [:]]) == "m1")
        #expect(PolyboardRules.matchId(["group": "g"]) == nil)
    }

    @Test func matchDictionariesKeepWordsUpToTheBoardSize() {
        #expect(Polyboard.fold("ordinateur") == nil)
        #expect(Polyboard.fold("ordinateur", longest: 11) == "ordinateur")
        #expect(Polyboard.fold("Café", longest: 11) == "cafe")
    }

    @Test func matchLanguagesStayInsideTheServerLists() {
        #expect(PolyboardRules.serverLangs.contains("es"))
        #expect(!PolyboardRules.serverLangs.contains("ja"))
    }
}

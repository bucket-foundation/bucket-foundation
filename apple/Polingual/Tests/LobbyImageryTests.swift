import Foundation
import BucketKit
import Testing
@testable import Polingual

struct LobbyImageryTests {
    @Test func newRightMarkReadsAsSuccess() {
        #expect(LobbyFeel.newMark([0: false], [0: false, 1: true]) == true)
    }

    @Test func newWrongMarkReadsAsError() {
        #expect(LobbyFeel.newMark([:], [2: false]) == false)
    }

    @Test func unchangedMarksStayQuiet() {
        #expect(LobbyFeel.newMark([0: true], [0: true]) == nil)
        #expect(LobbyFeel.newMark([0: true], [:]) == nil)
    }

    @Test func mixedChoiceSplitsLanguageFromWord() throws {
        let json = Data(#"{"round":0,"mode":"mixed","gloss":"window","choices":["sv:väska","de:Fenster"]}"#.utf8)
        let p = try JSONDecoder().decode(LobbyPrompt.self, from: json)
        let label = p.label("de:Fenster")
        #expect(label.word == "Fenster")
        #expect(label.lang == "de")
    }

    @Test func onlyPlayingPhasesSitOnTheLattice() {
        #expect(LobbyFeel.onLattice(.round(index: 0, remaining: 4), race: false))
        #expect(LobbyFeel.onLattice(.countdown(2), race: false))
        #expect(!LobbyFeel.onLattice(.waiting, race: false))
        #expect(!LobbyFeel.onLattice(.finished, race: false))
        #expect(!LobbyFeel.onLattice(.round(index: 0, remaining: 4), race: true))
        #expect(LobbyFeel.onLattice(.countdown(2), race: true))
    }

    @Test func latticeTextAvoidsLowContrastTokens() throws {
        let url = LocalizationTests.appleRoot.appendingPathComponent("Bucket/Sources/Polingual/Lobbies.swift")
        let text = try String(contentsOf: url, encoding: .utf8)
        #expect(!text.contains("p.answer { Text(a).font(PL.wordFont(24)).foregroundStyle(PL.malachite)"))
        #expect(!text.contains("remaining < 3 ? PL.vermilion"))
        #expect(!text.contains("pl.answered ? PL.malachite"))
    }

    @Test func lobbyStickersStayInTheDesignRange() {
        #expect((3...7).contains(Stickers.lobby.count))
        #expect(Stickers.lobby.allSatisfy { abs($0.angle) <= 14 })
    }

    @Test func playerCardSelectionUsesTheAccent() throws {
        let url = LocalizationTests.appleRoot.appendingPathComponent("Bucket/Sources/Polingual/FamilyRoom.swift")
        let text = try String(contentsOf: url, encoding: .utf8)
        #expect(text.contains("on ? .accent : .ghost"))
        #expect(!text.contains("on ? .success : .ghost"))
    }
}

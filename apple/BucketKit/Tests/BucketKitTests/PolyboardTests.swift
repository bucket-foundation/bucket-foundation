import Foundation
import Testing
@testable import BucketKit

struct PolyboardTests {
    static let dict: [String: [BoardEntry]] = [
        "gato": [BoardEntry(lang: "es", form: "gato", meaning: "cat")],
        "chat": [BoardEntry(lang: "fr", form: "chat", meaning: "cat")],
        "sol": [BoardEntry(lang: "es", form: "sol", meaning: "sun")],
        "so": [BoardEntry(lang: "es", form: "so", meaning: "whoa")],
        "go": [BoardEntry(lang: "de", form: "go", meaning: "go")],
        "on": [BoardEntry(lang: "fr", form: "on", meaning: "one")],
        "noche": [BoardEntry(lang: "es", form: "noche", meaning: "night")],
        "nuit": [BoardEntry(lang: "fr", form: "nuit", meaning: "night")],
    ]

    static func board(_ word: String, row: Int = 3, col: Int = 1) -> [Int: String] {
        Dictionary(uniqueKeysWithValues: word.enumerated().map { (Polyboard.cell(row, col + $0.offset), String($0.element)) })
    }

    @Test func premiumsAreSymmetric() {
        let n = Polyboard.size * Polyboard.size
        for c in 0..<n { #expect(Polyboard.premium(c) == Polyboard.premium(n - 1 - c)) }
        #expect(Polyboard.premium(0) == .tripleWord)
        #expect(Polyboard.premium(Polyboard.cell(1, 1)) == .doubleWord)
        #expect(Polyboard.premium(Polyboard.cell(3, 3)) == .none)
    }

    @Test func foldKeepsLatinWordsOfPlayableLength() {
        #expect(Polyboard.fold("Noche") == "noche")
        #expect(Polyboard.fold("café") == "cafe")
        #expect(Polyboard.fold("a") == nil)
        #expect(Polyboard.fold("ночь") == nil)
        #expect(Polyboard.fold("Straße") == nil)
        #expect(Polyboard.fold("verylongword") == nil)
    }

    @Test func playDownThroughABoardLetterScoresTheWord() {
        let b = Self.board("noche")
        let placed = [Polyboard.cell(2, 2): "s", Polyboard.cell(4, 2): "l"]
        guard case .ok(let move) = Polyboard.check(b, placed: placed, dictionary: Self.dict, used: ["es"]) else { Issue.record("rejected"); return }
        #expect(move.words.map(\.word) == ["sol"])
        #expect(move.words[0].entry.lang == "es")
        #expect(!move.words[0].newLanguage)
        #expect(move.score == 1 * 3 + 1 + 1 * 3)
    }

    @Test func aNewLanguageDoublesTheWord() {
        let b = Self.board("noche")
        let placed = [Polyboard.cell(2, 1): "g", Polyboard.cell(4, 1): "x"]
        #expect(Polyboard.check(b, placed: placed, dictionary: Self.dict, used: []) == .bad(.unknown))
        let go = [Polyboard.cell(2, 2): "g"]
        guard case .ok(let move) = Polyboard.check(Self.board("noche"), placed: go, dictionary: Self.dict, used: ["es"]) else { Issue.record("rejected go"); return }
        #expect(move.words.map(\.word) == ["go"])
        #expect(move.words[0].newLanguage)
        #expect(move.score == (2 * 3 + 1) * 2)
    }

    @Test func rejectsBrokenPlacements() {
        let b = Self.board("noche")
        #expect(Polyboard.check(b, placed: [:], dictionary: Self.dict, used: []) == .bad(.empty))
        #expect(Polyboard.check(b, placed: [Polyboard.cell(3, 1): "x"], dictionary: Self.dict, used: []) == .bad(.taken))
        #expect(Polyboard.check(b, placed: [Polyboard.cell(2, 1): "g", Polyboard.cell(4, 2): "o"], dictionary: Self.dict, used: []) == .bad(.line))
        #expect(Polyboard.check(b, placed: [Polyboard.cell(0, 0): "s", Polyboard.cell(0, 1): "o"], dictionary: Self.dict, used: []) == .bad(.alone))
        #expect(Polyboard.check(b, placed: [Polyboard.cell(1, 4): "s", Polyboard.cell(4, 4): "l"], dictionary: Self.dict, used: []) == .bad(.gap))
    }

    @Test func crossWordsMustBeWordsToo() {
        let b = Self.board("noche")
        let ok = [Polyboard.cell(2, 0): "s", Polyboard.cell(2, 1): "o"]
        guard case .ok(let move) = Polyboard.check(b, placed: ok, dictionary: Self.dict, used: []) else { Issue.record("rejected so"); return }
        #expect(move.words.map(\.word) == ["so", "on"])
        let bad = [Polyboard.cell(2, 2): "s", Polyboard.cell(2, 3): "o"]
        #expect(Polyboard.check(b, placed: bad, dictionary: Self.dict, used: []) == .bad(.unknown))
    }

    @Test func sevenTilesEarnTheBingoBonus() {
        let dict: [String: [BoardEntry]] = [
            "abierto": [BoardEntry(lang: "es", form: "abierto", meaning: "open")],
            "la": [BoardEntry(lang: "es", form: "la", meaning: "the")],
        ]
        let b = [Polyboard.cell(2, 0): "l"]
        let placed = Self.board("abierto", row: 3, col: 0)
        guard case .ok(let move) = Polyboard.check(b, placed: placed, dictionary: dict, used: ["es"]) else { Issue.record("rejected bingo"); return }
        #expect(move.bingo)
        #expect(move.words.map(\.word) == ["abierto", "la"])
        #expect(move.words[0].score == 2 + 3 + 1 + 1 + 1 + 1 + 2)
        #expect(move.words[1].score == 1 + 2)
        #expect(move.score == 11 + 3 + Polyboard.bingoBonus)
        let short = [Polyboard.cell(3, 0): "a"]
        guard case .ok(let one) = Polyboard.check([Polyboard.cell(3, 1): "l"], placed: short, dictionary: ["al": dict["la"]!], used: ["es"]) else { Issue.record("rejected al"); return }
        #expect(!one.bingo)
        #expect(one.score == 2 + 1)
    }

    @Test func wordPremiumsCountOnlyForNewTiles() {
        let dict: [String: [BoardEntry]] = ["so": [BoardEntry(lang: "es", form: "so", meaning: "whoa")]]
        guard case .ok(let onCorner) = Polyboard.check([Polyboard.cell(0, 1): "o"], placed: [Polyboard.cell(0, 0): "s"], dictionary: dict, used: ["es"]) else { Issue.record("rejected corner tile"); return }
        #expect(onCorner.score == (1 + 1) * 3)
        guard case .ok(let besideCorner) = Polyboard.check([Polyboard.cell(0, 0): "s"], placed: [Polyboard.cell(0, 1): "o"], dictionary: dict, used: ["es"]) else { Issue.record("rejected beside corner"); return }
        #expect(besideCorner.score == 1 + 1)
    }

    @Test func aNewLanguageDoublesOnlyItsFirstWordInAMove() {
        var dict = Self.dict
        dict["on"] = [BoardEntry(lang: "es", form: "on", meaning: "on")]
        let placed = [Polyboard.cell(2, 0): "s", Polyboard.cell(2, 1): "o"]
        guard case .ok(let move) = Polyboard.check(Self.board("noche"), placed: placed, dictionary: dict, used: []) else { Issue.record("rejected so"); return }
        #expect(move.words.map(\.word) == ["so", "on"])
        #expect(move.words.map(\.newLanguage) == [true, false])
        #expect(move.score == (1 + 1) * 2 + (1 + 1))
    }

    @Test func aSingleTileBelowALetterPlaysDown() {
        let placed = [Polyboard.cell(4, 2): "n"]
        guard case .ok(let move) = Polyboard.check(Self.board("noche"), placed: placed, dictionary: Self.dict, used: ["fr"]) else { Issue.record("rejected on"); return }
        #expect(move.words.map(\.word) == ["on"])
        #expect(move.words[0].cells == [Polyboard.cell(3, 2), Polyboard.cell(4, 2)])
        #expect(move.score == 1 + 1 * 3)
        #expect(Polyboard.draw(Array(repeating: "a", count: Polyboard.rack), bag: ["b"]).bag == ["b"])
    }

    @Test func drawFillsTheRackFromTheBag() {
        let d = Polyboard.draw(["a"], bag: ["b", "c", "d", "e", "f", "g", "h", "i"])
        #expect(d.rack == ["a", "b", "c", "d", "e", "f", "g"])
        #expect(d.bag == ["h", "i"])
        #expect(Polyboard.draw([], bag: ["z"]).rack == ["z"])
    }

    @Test func dailyBoardFromTheCorpusIsSeededAndPlayable() throws {
        let items = PlayFixtures.corpus.items
        let a = try #require(Polyboard.day(items, targets: ["es", "fr", "de"], date: "2026-12-02"))
        let b = try #require(Polyboard.day(items, targets: ["es", "fr", "de"], date: "2026-12-02"))
        #expect(a == b)
        #expect(a.langs == ["es", "fr", "de"])
        #expect(a.start.word.count == 5)
        #expect(a.dictionary[a.start.word] != nil)
        #expect(a.bag.count >= Polyboard.rack * 3)
        #expect(a.dictionary.count > 500)
        #expect(Polyboard.startBoard(a).count == 5)
        let other = try #require(Polyboard.day(items, targets: ["es", "fr", "de"], date: "2026-12-03"))
        #expect(other.start != a.start || other.bag != a.bag)
    }

    @Test func lexiconsWidenTheDictionaryWithInflectedForms() throws {
        let shelf = LexiconShelf(capacity: 4, load: LexiconShelf.directory(PlayFixtures.repo.appending(path: "apple/Shared/Corpus/lexicon")))
        let items = PlayFixtures.corpus.items
        let plain = try #require(Polyboard.day(items, targets: ["es", "fr", "de"], date: "2026-12-02"))
        let wide = try #require(Polyboard.day(items, targets: ["es", "fr", "de"], date: "2026-12-02", lexicons: { shelf.lexicon($0) }))
        #expect(wide.start == plain.start)
        #expect(wide.bag == plain.bag)
        #expect(wide.dictionary.count > plain.dictionary.count * 10)
        for (k, v) in plain.dictionary { #expect(wide.dictionary[k]?.first == v.first) }
        #expect(wide.dictionary["casa"]?.contains { $0.lang == "es" } == true)
        #expect(wide.dictionary.keys.allSatisfy { Polyboard.fold($0) == $0 })
        #expect(wide.dictionary.values.allSatisfy { $0.allSatisfy { !$0.meaning.isEmpty } })
    }

    @Test func extendUsesTheLemmaMeaningForInflectedForms() {
        let lex = Lexicon(lang: "es", tsv: "hablar\tto speak\nhablo\t>hablar\nxx\t>nada\n")
        let out = Polyboard.extend([:], lexicons: [lex])
        #expect(out["hablar"]?.first?.meaning == "to speak")
        #expect(out["hablo"]?.first?.meaning == "to speak (hablar)")
        #expect(out["xx"] == nil)
    }

    @Test func nonLatinLearnersFallBackToLatinLanguages() {
        let items = PlayFixtures.corpus.items
        #expect(Polyboard.boardLangs(["ja", "ru"], items: items) == Polyboard.fallbackLangs)
        #expect(Polyboard.boardLangs(["ja", "es"], items: items) == ["es"])
    }
}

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

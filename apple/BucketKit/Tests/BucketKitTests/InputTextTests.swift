import Foundation
import Testing
@testable import BucketKit

private func tokens(_ words: [String]) -> [InputToken] { words.map { InputToken(surface: $0, lemma: $0.lowercased()) } }

private func original(_ lines: [[InputPiece]]) -> String {
    lines.map { $0.map(\.text).joined() }.joined(separator: "\n")
}

private func tappable(_ lines: [[InputPiece]]) -> [String] { lines.flatMap { $0 }.compactMap { $0.word?.surface } }

@Suite struct InputTextTests {
    static let whole: [(String, [String])] = [
        ("Ich weiß, dass du zu Hause bist. Bei dir ist das Licht an.", ["Ich", "weiß", "dass", "du", "zu", "Hause", "bist", "Bei", "dir", "ist", "das", "Licht", "an"]),
        ("¿Qué has hecho (hoy)?", ["Qué", "has", "hecho", "hoy"]),
        ("the cat, the dog and the cat!", ["the", "cat", "the", "dog", "and", "the", "cat"]),
        ("I don't know.", ["I", "do", "n't", "know"]),
        ("مرحبا، كيف حالك؟", ["مرحبا", "كيف", "حالك"]),
        ("שלום, מה שלומך?", ["שלום", "מה", "שלומך"]),
        ("私は「猫」が好きです。", ["私", "は", "猫", "が", "好き", "です"]),
        ("我爱你，你爱我。", ["我", "爱", "你", "你", "爱", "我"]),
        ("The 13th church is 5m high.", ["The", "th", "church", "is", "m", "high"]),
        ("높이가 3천 미터다.", ["높이", "가", "천", "미터다"]),
        ("One line.\nTwo  spaces.", ["One", "line", "Two", "spaces"]),
    ]

    @Test(arguments: whole)
    func theOriginalTextAndEveryWordStay(_ text: String, _ words: [String]) {
        let lines = InputStage.pieces(text, tokens(words))
        #expect(original(lines) == text)
        #expect(tappable(lines) == words)
    }

    @Test func punctuationStaysWithItsWord() {
        let german = InputStage.pieces("Ich weiß, „gut“.", tokens(["Ich", "weiß", "gut"]))[0]
        #expect(german.map(\.text) == ["Ich ", "weiß, ", "„gut“."])
        let guillemets = InputStage.pieces("Das ist »gut«, ja.", tokens(["Das", "ist", "gut", "ja"]))[0]
        #expect(guillemets.map(\.text) == ["Das ", "ist ", "»gut«, ", "ja."])
        let chinese = InputStage.pieces("他说“你好”。", tokens(["他", "说", "你好"]))[0]
        #expect(chinese.map(\.text) == ["他", "说", "“你好”。"])
        let japanese = InputStage.pieces("「猫」が好き。", tokens(["猫", "が", "好き"]))[0]
        #expect(japanese.map(\.text) == ["「猫」", "が", "好き。"])
        #expect(japanese.allSatisfy { !$0.text.contains(" ") })
    }

    @Test func repeatedWordsKeepTheirOwnLemma() {
        let pair = [InputToken(surface: "weiß", lemma: "wissen"), InputToken(surface: "weiß", lemma: "weiß")]
        let words = InputStage.pieces("Er weiß: weiß ist hell.", pair)[0].compactMap(\.word)
        #expect(words == pair)
    }

    @Test func aMismatchedTokenNeverHidesTextOrTakesPartOfAWord() {
        let text = "I have a banana and an apple."
        let lines = InputStage.pieces(text, tokens(["I", "missing", "an", "apple"]))
        #expect(original(lines) == text)
        #expect(tappable(lines) == ["I", "an", "apple"])
        #expect(lines[0].contains { $0.text == "banana " && $0.word == nil })
    }

    @Test func anExtraEarlyTokenDoesNotSkipLaterWords() {
        let text = "Gato ve el perro."
        let lines = InputStage.pieces(text, tokens(["el", "Gato", "ve", "el", "perro"]))
        #expect(original(lines) == text)
        #expect(tappable(lines) == ["Gato", "ve", "el", "perro"])
    }

    @Test func aTokenInAnotherCaseStaysTappableAndShowsTheOriginal() {
        #expect(tappable(InputStage.pieces("El gato ve el perro.", tokens(["el", "gato", "ve", "el", "perro"]))) == ["El", "gato", "ve", "el", "perro"])
        #expect(tappable(InputStage.pieces("HOLA, Mundo", tokens(["hola", "mundo"]))) == ["HOLA", "Mundo"])
        #expect(tappable(InputStage.pieces("Don't go", tokens(["do", "n't", "go"]))) == ["Do", "n't", "go"])
        let exact = InputStage.pieces("Weiß ist weiß.", tokens(["weiß"]))[0]
        #expect(exact.compactMap(\.word).map(\.surface) == ["weiß"])
    }

    @Test(arguments: ["ᥖ", "ᦀ", "ᨠ", "ꩠ", "ꪀ", "ꧠ", "𑜀", "ក", "ກ", "က"]) func scriptsThatBreakByDictionaryNeedNoSpaces(_ letter: String) {
        #expect(InputStage.unspaced(Character(letter)))
    }

    @Test func unmatchedTextStillWraps() {
        #expect(InputStage.pieces("uno dos tres", tokens(["x"]))[0].map(\.text) == ["uno ", "dos ", "tres"])
        #expect(InputStage.pieces("我爱你。", [])[0].map(\.text) == ["我", "爱", "你。"])
        #expect(InputStage.pieces("我爱你", tokens(["你"]))[0].map(\.text) == ["我", "爱", "你"])
    }

    @Test func missingTextFallsBackToTheTokens() {
        #expect(tappable(InputStage.pieces("", tokens(["hola", "mundo"]))) == ["hola", "mundo"])
        #expect(InputStage.pieces("", []).isEmpty)
    }

    @Test func gapsKeepTheirWidthAndDirection() {
        #expect(InputStage.shown(", ", rtl: false) == ",\u{00A0}")
        #expect(InputStage.shown("، ", rtl: true) == "\u{200F}،\u{00A0}\u{200F}")
        #expect(InputStage.shown("", rtl: true) == "")
    }

    @Test func thePreCardHoldsOnlyWordsWithMeanings() {
        func plan(_ new: [String], _ glossed: [String]) -> InputPlan {
            InputPlan(unit: "u", tokens: 40, media: false, coverage: 0.96, newWords: new, glossed: glossed, eligible: true, score: 0)
        }
        let gloss = ["casa": "house", "blank": " "]
        #expect(InputStage.preCard(plan([], []), gloss: { gloss[$0] }).isEmpty)
        #expect(InputStage.preCard(plan(["blank"], ["none"]), gloss: { gloss[$0] }).isEmpty)
        let shown = InputStage.preCard(plan(["casa"], ["none"]), gloss: { gloss[$0] })
        #expect(shown.map(\.word) == ["casa"] && shown.map(\.meaning) == ["house"])
    }
}

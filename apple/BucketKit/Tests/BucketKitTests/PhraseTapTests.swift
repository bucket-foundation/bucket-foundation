import Foundation
import Testing
@testable import BucketKit

struct PhraseTapTests {
    static func links(_ text: AttributedString) -> [URL] { text.runs.compactMap { $0.link } }

    static func card(_ kind: ExerciseKind, _ prompt: String, _ promptLang: String, _ answer: String, _ answerLang: String, lang: String = "it", root: String = "en") -> Exercise {
        Exercise(kind: kind, itemId: "x", lang: lang, root: root, prompt: prompt, promptLang: promptLang, answer: answer, answerLang: answerLang)
    }

    static func choose() -> Exercise {
        var ex = card(.choose, "wait a moment", "en", "aspetta un momento", "it")
        ex.options = ["aspetta un momento", "espere un momento", "buona notte"]
        ex.optionLangs = ["aspetta un momento": "it", "espere un momento": "es", "buona notte": "it"]
        ex.optionMeanings = ["espere un momento": "wait a moment"]
        return ex
    }

    @Test(arguments: [("it", "un", "un momento, per favore"), ("fr", "s'il", "a & b = c + d? #1"), ("ar", "انتظرِ", "انتظرِ قليلا"), ("zh", "今天", "今天天气很好")])
    func linksRoundTrip(_ lang: String, _ word: String, _ phrase: String) throws {
        let plain = try #require(WordTaps.link(lang: lang, word: word))
        let full = try #require(WordTaps.link(lang: lang, word: word, phrase: phrase))
        for url in [plain, full] {
            let p = try #require(WordTaps.parse(url))
            #expect(p.lang == lang && p.word == word)
        }
        #expect(WordTaps.phrase(in: plain) == nil)
        #expect(WordTaps.phrase(in: full) == phrase)
    }

    @Test func existingLinkFormsParseAsBefore() throws {
        let saved = try #require(URL(string: "bucket-speak://fr?w=eau"))
        #expect(WordTaps.parse(saved)?.word == "eau")
        #expect(WordTaps.parse(saved)?.lang == "fr")
        #expect(WordTaps.phrase(in: saved) == nil)
        #expect(WordTaps.link(lang: "fr", word: "eau") == saved)
        #expect(WordTaps.tileLink("eau", lang: "fr") == saved)
        #expect(WordTaps.tileLink("une eau", lang: "fr") == nil)
        #expect(Self.links(WordTaps.attributed("eau", lang: "fr")) == [saved])
        for bad in ["https://fr?w=eau", "bucket-speak://fr", "bucket-speak://fr?w=", "bucket-speak://fr?p=une%20eau"] {
            let url = try #require(URL(string: bad))
            #expect(WordTaps.parse(url) == nil)
            #expect(WordTaps.phrase(in: url) == nil)
        }
    }

    @Test func theSameWordInTwoPhrasesKeepsEachPhrase() throws {
        for phrase in ["un momento", "un amico"] {
            let url = try #require(Self.links(WordTaps.attributed(phrase, lang: "it", phrase: phrase)).first)
            #expect(WordTaps.parse(url)?.word == "un")
            #expect(WordTaps.phrase(in: url) == phrase)
        }
    }

    @Test func onlyMultiWordTargetTextCarriesAPhrase() {
        #expect(WordTaps.phrase("un momento", lang: "it", root: "en") == "un momento")
        #expect(WordTaps.phrase("انتظرِ قليلا", lang: "ar", root: "en") == "انتظرِ قليلا")
        #expect(WordTaps.phrase("今天天气很好", lang: "zh", root: "en") == "今天天气很好")
        #expect(WordTaps.phrase("momento", lang: "it", root: "en") == nil)
        #expect(WordTaps.phrase("un momento", lang: "it", root: nil) == nil)
        #expect(WordTaps.phrase("wait a moment", lang: "en", root: "en") == nil)
        #expect(WordTaps.phrase("un momento", lang: "es", root: "es") == nil)
    }

    @Test func aGapStaysHiddenUntilTheAnswer() {
        let gap = { (revealed: Bool, root: String?) in WordTaps.gapPhrase(before: "Bevo ", answer: "acqua", after: ".", revealed: revealed, lang: "it", root: root) }
        #expect(gap(false, "en") == "Bevo ______.")
        #expect(gap(true, "en") == "Bevo acqua.")
        #expect(gap(true, nil) == nil)
    }

    @Test func noMeaningBeforeTheAnswer() {
        #expect(PhraseMeaning.text("aspetta un momento", lang: "it", in: Self.choose(), revealed: false) == nil)
    }

    @Test func thePromptAndAnswerExplainEachOther() {
        #expect(PhraseMeaning.text("aspetta un momento", lang: "it", in: Self.choose(), revealed: true) == "wait a moment")
        let reverse = Self.card(.reverse, "aspetta un momento", "it", "wait a moment", "en")
        #expect(PhraseMeaning.text("aspetta un momento", lang: "it", in: reverse, revealed: true) == "wait a moment")
        let spanish = Self.card(.choose, "espere un momento", "es", "attends un instant", "fr", lang: "fr", root: "es")
        #expect(PhraseMeaning.text("attends un instant", lang: "fr", in: spanish, revealed: true) == "espere un momento")
        #expect(PhraseMeaning.text("espere un momento", lang: "es", in: spanish, revealed: true) == nil)
    }

    @Test func aHeardPhraseUsesItsOwnMeaning() {
        var ex = Self.card(.typeHeard, "انتظرِ قليلا", "ar", "انتظرِ قليلا", "ar", lang: "ar")
        #expect(PhraseMeaning.text(ex.prompt, lang: "ar", in: ex, revealed: true) == nil)
        ex.meaning = "wait a moment"
        #expect(PhraseMeaning.text(ex.prompt, lang: "ar", in: ex, revealed: true) == "wait a moment")
    }

    @Test func anotherLanguageOptionUsesOnlyItsOwnMeaning() {
        var ex = Self.choose()
        #expect(PhraseMeaning.text("espere un momento", lang: "es", in: ex, revealed: true) == "wait a moment")
        #expect(PhraseMeaning.text("espere un momento", lang: "it", in: ex, revealed: true) == nil)
        ex.optionMeanings = nil
        #expect(PhraseMeaning.text("espere un momento", lang: "es", in: ex, revealed: true) == nil)
    }

    @Test func generatedOptionsTakeMeaningsFromTheirOwnItem() throws {
        let corpus = try PhraseBankTests.corpus()
        var foreign = 0
        var fillers = 0
        for (root, targets) in [("en", ["es", "fr"]), ("es", ["it", "fr"])] {
            let system = try createSystem(root, targets, [], now: 0)
            for item in corpus.items.filter({ i in ([root] + targets).allSatisfy { i.form($0) != nil } }).prefix(40) {
                let answer = try #require(item.form(targets[0]))
                let meaning = try #require(item.form(root))
                var ex = Self.card(.choose, meaning, root, answer, targets[0], lang: targets[0], root: root)
                ex.options = [answer, "zz uno", "zz due", "zz tre"]
                var rng = Rng(seed: 7)
                let out = crossLanguageOptions(ex, item, system, &rng)
                guard let langs = out.optionLangs else { continue }
                for option in out.options ?? [] where option != answer {
                    let lang = try #require(langs[option])
                    let shown = PhraseMeaning.text(option, lang: lang, in: out, revealed: true)
                    if lang == targets[0] {
                        fillers += 1
                        #expect(out.optionMeanings?[option] == nil)
                        #expect(shown == nil)
                    } else {
                        foreign += 1
                        #expect(option == item.form(lang))
                        #expect(shown == meaning)
                    }
                }
            }
        }
        #expect(foreign > 0 && fillers > 0)
    }

    @Test func aWrongOptionNeverBorrowsAMeaning() {
        var ex = Self.choose()
        #expect(PhraseMeaning.text("buona notte", lang: "it", in: ex, revealed: true) == nil)
        ex.optionMeanings = ["buona notte": "good night"]
        #expect(PhraseMeaning.text("buona notte", lang: "it", in: ex, revealed: true) == "good night")
        #expect(PhraseMeaning.text("un altro giorno", lang: "it", in: ex, revealed: true) == nil)
    }

    @Test func aClozeSentenceShowsNoWordMeaning() {
        var ex = Self.card(.cloze, "water", "en", "acqua", "it")
        ex.cloze = ("Bevo ", ".")
        #expect(PhraseMeaning.text("Bevo acqua.", lang: "it", in: ex, revealed: true) == nil)
    }

    @Test func longPromptsStepDownAndStayReadable() {
        #expect(D8Fit.promptFont("water", full: 46) == 46)
        #expect(D8Fit.promptFont("one moment, please", full: 46) < 46)
        #expect(D8Fit.promptFont("Geschwindigkeitsbegrenzung", full: 46) < D8Fit.promptFont("one moment, please", full: 46))
        #expect(D8Fit.promptFont(String(repeating: "a", count: 200), full: 46) >= 18)
    }
}

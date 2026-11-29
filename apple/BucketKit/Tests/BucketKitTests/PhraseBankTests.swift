import Foundation
import Testing
@testable import BucketKit

struct PhraseBankTests {
    static func corpus() throws -> LangCorpus {
        buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"))
    }

    static func typeIt(_ answer: String, lang: String = "fr") -> Exercise {
        Exercise(kind: .translate, itemId: "x", lang: lang, root: "en", prompt: "one moment, please", promptLang: "en", answer: answer, answerLang: lang)
    }

    @Test func longPhraseBecomesAWordBank() throws {
        let corpus = try Self.corpus()
        let item = try #require(corpus.items.first { $0.form("fr") != nil })
        var rng = Rng(seed: 3)
        let ex = phraseBank(corpus, item, Self.typeIt("un instant, s'il vous plaît"), "en", &rng)
        #expect(ex.kind == .wordbank)
        #expect(ex.accept == ["un instant, s'il vous plaît"])
        let tokens = try #require(ex.tokens)
        for t in ["un", "instant,", "s'il", "vous", "plaît"] { #expect(tokens.contains(t)) }
        #expect(tokens.count <= 7)
        #expect(ex.prompt == "one moment, please")
    }

    @Test func aWordBankKeepsEveryAcceptedAnswer() throws {
        let corpus = try Self.corpus()
        let item = try #require(corpus.items.first { $0.form("fr") != nil })
        var rng = Rng(seed: 3)
        var ex = Self.typeIt("un instant, s'il vous plaît")
        ex.accept = ["un instant, s'il vous plaît", "un moment, s'il vous plaît"]
        let bank = phraseBank(corpus, item, ex, "en", &rng)
        #expect(bank.accept == ["un instant, s'il vous plaît", "un moment, s'il vous plaît"])
    }

    @Test func shortAnswersAndOtherKindsStayAsTheyAre() throws {
        let corpus = try Self.corpus()
        let item = try #require(corpus.items.first { $0.form("fr") != nil })
        var rng = Rng(seed: 3)
        #expect(phraseBank(corpus, item, Self.typeIt("merci beaucoup"), "en", &rng).kind == .translate)
        var choose = Self.typeIt("un instant, s'il vous plaît")
        choose.kind = .choose
        #expect(phraseBank(corpus, item, choose, "en", &rng).kind == .choose)
    }

    @Test func sentenceChoicesCarryTheMeaningOfEveryOtherOption() throws {
        let corpus = try Self.corpus()
        let sys = try createSystem("en", ["es", "fr"], [], now: 1)
        var seen = 0
        for item in corpus.items.prefix(200) {
            for lang in sys.targets where item.form(lang) != nil {
                var card = Card()
                card.reps = 6
                for seed in 0..<8 {
                    var rng = Rng(seed: UInt32(seed))
                    let ex = exerciseFor(corpus, sys, item, lang, card, &rng, speech: true, afterIntro: true)
                    guard ex.kind == .sentence, let options = ex.options else { continue }
                    seen += 1
                    for o in options where o != ex.answer {
                        let meaning = try #require(ex.optionMeanings?[o], "\(item.id) \(o)")
                        #expect(!meaning.isEmpty)
                    }
                    #expect(ex.optionMeanings?[ex.answer] == nil)
                }
            }
        }
        #expect(seen > 0)
    }
}

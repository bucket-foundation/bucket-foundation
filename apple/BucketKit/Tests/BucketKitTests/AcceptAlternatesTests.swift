import Foundation
import Testing
@testable import BucketKit

struct AcceptAlternatesTests {
    static let accept = PlayFixtures.corpusJSON("lang-accept.json")
    static let corpus = buildLangCorpus(core: PlayFixtures.corpusJSON("lang-core.json"), cognates: PlayFixtures.corpusJSON("lang-cognates.json"),
                                        phrases: PlayFixtures.corpusJSON("lang-phrases.json"), layers: PlayFixtures.corpusJSON("lang-layers.json"), accept: accept)

    static func typeIts(_ itemId: String, _ lang: String, corpus: LangCorpus) throws -> [Exercise] {
        let item = try #require(corpus.items.first { $0.id == itemId })
        let sys = try createSystem("en", [lang], [], now: 1)
        var card = Card()
        card.reps = 6
        return (0..<60).compactMap { seed in
            var rng = Rng(seed: UInt32(seed))
            let ex = exerciseFor(corpus, sys, item, lang, card, &rng, speech: false, afterIntro: true)
            return ex.kind == .translate ? ex : nil
        }
    }

    @Test func everyAcceptEntryNamesAShippedItemAndLanguage() throws {
        let entries = try #require(Self.accept["items"]?.object?.entries)
        #expect(!entries.isEmpty)
        for (id, langs) in entries {
            let item = try #require(Self.corpus.items.first { $0.id == id }, "\(id)")
            for (lang, forms) in langs.object?.entries ?? [] {
                #expect(item.form(lang) != nil, "\(id) \(lang)")
                #expect(!(forms.stringArray ?? []).isEmpty, "\(id) \(lang)")
            }
        }
    }

    @Test func spanishGoodbyeAcceptsAdios() throws {
        let exs = try Self.typeIts("ph-goodbye", "es", corpus: Self.corpus)
        let ex = try #require(exs.first)
        let accepted = try #require(ex.accept)
        #expect(accepted.first == ex.answer)
        #expect(accepted.contains("adiós"))
        #expect(judgeTyped("adiós", accepted, "es") == .exact)
        #expect(judgeTyped("adios", accepted, "es") != .wrong)
        #expect(judgeTyped("hasta luego", accepted, "es") == .exact)
        #expect(judgeTyped("gracias", accepted, "es") == .wrong)
    }

    @Test func frenchNameQuestionAcceptsTheEverydayForm() throws {
        let ex = try #require(try Self.typeIts("ph-what-is-your-name", "fr", corpus: Self.corpus).first)
        let accepted = try #require(ex.accept)
        #expect(judgeTyped("tu t'appelles comment ?", accepted, "fr") == .exact)
        #expect(judgeTyped("Comment tu t'appelles", accepted, "fr") == .exact)
    }

    @Test func withoutAnAcceptFileTypeItKeepsTheSingleAnswer() throws {
        let plain = buildLangCorpus(core: PlayFixtures.corpusJSON("lang-core.json"), cognates: PlayFixtures.corpusJSON("lang-cognates.json"),
                                    phrases: PlayFixtures.corpusJSON("lang-phrases.json"), layers: PlayFixtures.corpusJSON("lang-layers.json"))
        let ex = try #require(try Self.typeIts("ph-goodbye", "es", corpus: plain).first)
        #expect(ex.accept == nil)
        #expect(judgeTyped("adiós", ex.accept ?? [ex.answer], "es") == .wrong)
    }
}

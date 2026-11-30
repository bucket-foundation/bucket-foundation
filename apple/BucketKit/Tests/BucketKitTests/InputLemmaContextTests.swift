import Foundation
import Testing
@testable import BucketKit

private func lemmas(_ words: String, lang: String = "de") -> [String] {
    let toks = words.split(separator: " ").map { w -> InputToken in
        let s = String(w)
        return InputToken(surface: s, lemma: s.lowercased())
    }
    return InputLemmaContext.fix(toks, lang: lang).map(\.lemma)
}

@Test func weissAfterSubjectIsWissen() {
    #expect(lemmas("Ich weiß nicht") == ["ich", "wissen", "nicht"])
    #expect(lemmas("Tom weiß alles") == ["tom", "wissen", "alles"])
    #expect(lemmas("Das weiß ich") == ["das", "wissen", "ich"])
    #expect(lemmas("Weiß er das") == ["wissen", "er", "das"])
    #expect(lemmas("Dann weiss man es") == ["dann", "wissen", "man", "es"])
    #expect(lemmas("Und ich weiß es") == ["und", "ich", "wissen", "es"])
    #expect(lemmas("Wie weiß er das") == ["wie", "wissen", "er", "das"])
    #expect(lemmas("Mein Vater weiß es") == ["mein", "vater", "wissen", "es"])
    #expect(lemmas("Der Lehrer weiß alles") == ["der", "lehrer", "wissen", "alles"])
    #expect(lemmas("Meine Mutter weiß das") == ["meine", "mutter", "wissen", "das"])
    #expect(lemmas("Weiß Tom das") == ["wissen", "tom", "das"])
    #expect(lemmas("Ist es wahr dass Tom es weiß").last == "wissen")
    #expect(lemmas("Wir weiß nichts davon").dropFirst().first == "wissen")
}

@Test func weissAsColorKeepsItsLemma() {
    #expect(lemmas("Die Katze ist weiß") == ["die", "katze", "ist", "weiß"])
    #expect(lemmas("Die Katze ist weiß sie schläft") == ["die", "katze", "ist", "weiß", "sie", "schläft"])
    #expect(lemmas("Schwarz und weiß") == ["schwarz", "und", "weiß"])
    #expect(lemmas("Das Hemd ist nicht weiß") == ["das", "hemd", "ist", "nicht", "weiß"])
    #expect(lemmas("Ist es weiß") == ["ist", "es", "weiß"])
    #expect(lemmas("Das Weiß des Schnees") == ["das", "weiß", "des", "schnees"])
    #expect(lemmas("Weiß ist schön") == ["weiß", "ist", "schön"])
    #expect(lemmas("Sie malte die Wand weiß").last == "weiß")
    #expect(lemmas("Ich mache es weiß").last == "weiß")
    #expect(lemmas("Ich habe das Haus weiß gestrichen")[4] == "weiß")
    #expect(lemmas("Wir haben die Wände weiß gestrichen")[4] == "weiß")
    #expect(lemmas("Sie malte die Wand weiß an")[4] == "weiß")
    #expect(lemmas("ihre Haare weiß").last == "weiß")
    #expect(lemmas("Die Wand weiß und blau").dropFirst(2).first == "weiß")
    #expect(lemmas("Ich weiß dass die Wand weiß ist") == ["ich", "wissen", "dass", "die", "wand", "weiß", "ist"])
}

@Test func otherLanguagesAreUntouched() {
    #expect(lemmas("Ich weiß nicht", lang: "nl") == ["ich", "weiß", "nicht"])
}

@Test func parsedBundleTagsWeissAsWissenAndMovesTheTarget() throws {
    let data = Data(#"{"format":"polingual-input","lang":"de","items":[{"id":"t:1","text":"Ich weiß nicht","tokens":[{"surface":"Ich","lemma":"ich"},{"surface":"weiß","lemma":"weiß"},{"surface":"nicht","lemma":"nicht"}]}],"units":[{"id":"set:de:weiß","kind":"sentence_set","itemIds":["t:1"],"targetLemmas":["weiß","nicht"]}]}"#.utf8)
    let b = try #require(InputStage.parseBundle(data))
    #expect(b.items[0].tokens.map(\.lemma) == ["ich", "wissen", "nicht"])
    #expect(b.units[0].targetLemmas == ["wissen", "nicht"])
}

@Test func mergedBandTagsWeissAsWissen() {
    let band = Data(#"{"format":"polingual-input-band","lang":"de","band":500,"items":[{"id":"t:2","text":"Er weiß es","tok":[[0,2,"er"],[3,4,"weiß"],[8,2,"es"]]},{"id":"t:3","text":"Es ist weiß","tok":[[0,2,"es"],[3,3,"sein"],[7,4,"weiß"]]}],"units":[{"id":"g:weiß","kind":"sentence_set","itemIds":["t:2","t:3"],"targetLemmas":["weiß"]}]}"#.utf8)
    let b = InputStage.mergeBands(InputBundle(lang: "de", items: [], units: []), bands: [band])
    #expect(b.items.map { $0.tokens.map(\.lemma) } == [["er", "wissen", "es"], ["es", "sein", "weiß"]])
    #expect(b.units[0].targetLemmas == ["weiß"])
}

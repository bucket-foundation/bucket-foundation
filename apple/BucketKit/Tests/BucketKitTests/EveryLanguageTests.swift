import Foundation
import Testing
@testable import BucketKit

@Suite struct EveryLanguageTests {
    @Test func forwardEntriesAnswerAnEnglishWordTheCuratedIndexLacks() {
        let ru = Lexicon(lang: "ru", tsv: "зимний\twinter|wintry\t\tzímnij\nзима\twinter\t\tzimá\nснег\tsnow\n=snow\tснег\n")
        #expect(ru.words(forEnglish: "winter") == ["зима", "зимний"])
        #expect(ru.words(forEnglish: "snow") == ["снег"])
        #expect(ru.words(forEnglish: "wintry") == ["зимний"])
    }

    @Test func curatedIndexWinsOverForwardSenses() {
        let de = Lexicon(lang: "de", tsv: "Haus\thouse\nHeim\thouse|home\n=house\tHaus|Gebäude\n")
        #expect(de.words(forEnglish: "house") == ["Haus", "Gebäude"])
    }

    @Test func longSensesStayOutOfTheIndex() {
        let es = Lexicon(lang: "es", tsv: "invierno\twinter|first-person singular present indicative of invernar\n")
        #expect(es.words(forEnglish: "first-person singular present indicative of invernar").isEmpty)
        #expect(es.words(forEnglish: "winter") == ["invierno"])
    }

    @Test func webShowsOneFormPerLanguage() {
        let detail = WordDetail(word: "invierno", lang: "es", gloss: nil, reading: nil)
        let web = LangReference.web(detail, corpus: nil, mine: ["de"], found: ["en": "winter; first-person singular present indicative of invernar", "zh": "冬, 冬天"])
        #expect(web.forms.first { $0.lang == "en" }?.word == "winter")
        #expect(web.forms.first { $0.lang == "zh" }?.word == "冬")
    }

    @Test(.enabled(if: FileManager.default.fileExists(atPath: TranslateEval.apple.appending(path: "Shared/Corpus/lexicon/es.tsv.z").path)))
    func inviernoReachesEveryBundledLexicon() {
        let shelf = LexiconShelf(capacity: LexiconShelf.ceiling, load: LexiconShelf.directory(TranslateEval.apple.appending(path: "Shared/Corpus/lexicon")))
        var rows: [String: String] = [:]
        for batch in LangReference.lookupBatches(lang: "es", mine: [], all: true, size: LexiconShelf.ceiling - 1) {
            rows.merge(TranslateEngine.answer("invierno", from: ["es"], to: batch, corpus: nil, shelf: shelf)?.rows ?? [:]) { a, _ in a }
        }
        #expect(rows["de"] == "Winter")
        #expect(rows["fr"] == "hiver")
        #expect(rows["ru"]?.hasPrefix("зима") == true)
        #expect(rows["ko"]?.hasPrefix("겨울") == true)
        #expect(rows["ar"] == "شتاء")
        #expect(rows.count >= 20)
    }
}

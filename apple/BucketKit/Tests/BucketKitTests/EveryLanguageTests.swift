import Foundation
import Testing
@testable import BucketKit

@Suite struct EveryLanguageTests {
    @Test func forwardEntriesAnswerAnEnglishWordTheCuratedIndexLacks() {
        let ru = Lexicon(lang: "ru", tsv: "зимний\twinter|wintry\t\tzímnij\nзима\twinter\t\tzimá\nснег\tsnow\n=snow\tснег\n")
        #expect(ru.words(forEnglish: "winter").isEmpty)
        #expect(ru.words(forEnglish: "winter", fromSenses: true) == ["зима", "зимний"])
        #expect(ru.words(forEnglish: "snow") == ["снег"])
        #expect(ru.words(forEnglish: "wintry", fromSenses: true) == ["зимний"])
    }

    @Test func sensesDropParentheticalsAndSplitOnCommas() {
        let tr = Lexicon(lang: "tr", tsv: "kış\twinter (fourth season, marked by short days…\nkışlık\tsuitable for winter\n")
        #expect(tr.words(forEnglish: "winter", fromSenses: true) == ["kış"])
        let el = Lexicon(lang: "el", tsv: "χειμώνας\twinter, wintertime\t\tcheimónas\n")
        #expect(el.words(forEnglish: "winter", fromSenses: true) == ["χειμώνας"])
        #expect(el.words(forEnglish: "wintertime", fromSenses: true) == ["χειμώνας"])
    }

    @Test func curatedIndexOnALaterPivotWinsOverASenseOnTheFirst() {
        let tsv = [
            "es": "hogar\thome|hearth\n",
            "de": "Heim\thome\nHerd\thearth|stove\n=hearth\tFeuerstelle\n",
        ]
        let shelf = LexiconShelf(capacity: 4) { lang in tsv[lang].flatMap { try? (Data($0.utf8) as NSData).compressed(using: .zlib) as Data } }
        let rows = TranslateEngine.answer("hogar", from: ["es"], to: ["de"], corpus: nil, shelf: shelf)?.rows
        #expect(rows?["de"] == "Feuerstelle")
        let senseOnly = LexiconShelf(capacity: 4) { lang in
            (lang == "de" ? "Heim\thome\n" : tsv[lang]).flatMap { try? (Data($0.utf8) as NSData).compressed(using: .zlib) as Data }
        }
        #expect(TranslateEngine.answer("hogar", from: ["es"], to: ["de"], corpus: nil, shelf: senseOnly)?.rows["de"] == "Heim")
    }

    @Test func longSensesStayOutOfTheIndex() {
        let es = Lexicon(lang: "es", tsv: "invierno\twinter|first-person singular present indicative of invernar\n")
        #expect(es.words(forEnglish: "first-person singular present indicative of invernar", fromSenses: true).isEmpty)
        #expect(es.words(forEnglish: "winter", fromSenses: true) == ["invierno"])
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
        #expect(rows["tr"] == "kış")
        #expect(rows["pt"]?.hasPrefix("inverno") == true)
        #expect(rows["ja"]?.hasPrefix("冬") == true)
        #expect(rows.count >= 24)
    }
}

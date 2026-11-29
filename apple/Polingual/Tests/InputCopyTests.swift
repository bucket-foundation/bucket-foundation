@testable import BucketKit
import Foundation
import Testing
@testable import Polingual

struct InputCopyTests {
    static let table = "Polingual/Resources/%@.lproj/Localizable.strings"

    static let explanations = [
        "Our word list covers %lld%% of the words in the Starter sets. Other levels were not measured here.",
        "Word list coverage is unknown.",
        "This language has no word levels yet. Only Starter sets are available.",
        "Some word levels are not available yet.",
        "Each part downloads when you open it.",
        "Each set holds separate sentences.",
        "Sentences by language and level. Tap a word to see the sentence meaning.",
        "Tap a word to see the sentence meaning.",
        "Levels use the most common words. They are not CEFR levels.",
        "Choose a level",
        "No audio",
        "You may know about %lld%% of the words",
    ]

    static func source(_ name: String) throws -> String {
        try String(contentsOf: LocalizationTests.appleRoot.appendingPathComponent("Bucket/Sources/Polingual/\(name).swift"), encoding: .utf8)
    }

    static func args(_ copy: InputCopy) -> [CVarArg] {
        switch copy {
        case .coverage: [33]
        case .part: [1, 3]
        case .source, .license: ["x"]
        default: []
        }
    }

    static func literals(_ source: String) -> [String] {
        let call = /(?:\b(?:Text|Button|Link|Label|ProgressView|Section|section|LocalizedStringKey)\(|\.(?:navigationTitle|accessibilityLabel)\(|localized: )"((?:\\.|[^"\\])*)"/
        return source.matches(of: call).map { String($0.output.1) }
    }

    static func pattern(_ literal: String) -> String {
        guard let cut = literal.range(of: "\\(") else { return literal }
        return String(literal[..<cut.lowerBound])
    }

    static func unmarked(_ source: String, _ table: [String: String]) -> [String] {
        literals(source).filter { literal in
            let start = pattern(literal)
            if start == literal { return table[literal] == nil }
            return !table.keys.contains { $0.hasPrefix(start + "%") }
        }
    }

    @Test(arguments: LocalizationTests.languages)
    func everyUntranslatedStringIsMarkedAndReadAsEnglish(_ lang: String) throws {
        let table = try #require(LocalizationTests.table(Self.table, lang))
        for copy in InputCopy.allCases {
            let text = copy.text(Self.args(copy), in: lang) { table[$0] }
            let shown = String(text.characters)
            let translated = table[copy.rawValue] != nil
            #expect(shown.hasSuffix(InputCopy.mark) == !translated, "\(lang): \(shown)")
            #expect(text.runs.allSatisfy { ($0.languageIdentifier == "en") == !translated }, "\(lang): \(shown)")
        }
    }

    @Test(arguments: LocalizationTests.languages)
    func noUntranslatedStringSkipsTheMark(_ lang: String) throws {
        let table = try #require(LocalizationTests.table(Self.table, lang))
        let source = try Self.source("InputLibraryView")
        #expect(Self.literals(source).count > 5)
        #expect(Self.unmarked(source, table) == [])
    }

    @Test func theScanCatchesAnUnmarkedString() {
        let table = ["Close": "x", "Top %lld words": "x"]
        let source = #"Text("Close") Text("Top \(rank) words") Text("New words") Button("Go on") { } Text("Part \(n) of \(m)")"#
        #expect(Self.unmarked(source, table) == ["New words", "Go on", #"Part \(n) of \(m)"#])
    }

    @Test func englishNeedsNoMark() {
        for lang in ["en", "en-GB"] {
            let text = InputCopy.beta.text(in: lang) { _ in nil }
            #expect(String(text.characters) == "Beta")
        }
        #expect(String(InputCopy.coverage.text([33], in: "en") { _ in nil }.characters) == "Starter coverage 33%")
    }

    @Test func englishCreditTextFromTheDataIsMarked() {
        let text = InputCopy.english("Lemmas from X", in: "es")
        #expect(String(text.characters) == "Lemmas from X (English)")
        #expect(text.languageIdentifier == "en")
    }

    @Test func oldTranslationsOfChangedEnglishAreGone() throws {
        let changed = [
            "Sentences by language and level. Tap a word for help.",
            "Each set holds separate sentences. They do not tell a story.",
            "Tap a word for help.",
            "Sentences and translations: Tatoeba contributors, CC BY 2.0 FR. Word forms: Wiktionary through Kaikki, CC BY-SA.",
            "Licence",
        ] + Self.explanations
        for lang in LocalizationTests.languages {
            let table = try #require(LocalizationTests.table(Self.table, lang))
            for key in changed { #expect(table[key] == nil, "\(lang): \(key)") }
        }
    }

    @Test func exploreShowsNoExplanations() throws {
        let files = try ["InputLibraryView", "InputCopy"].map(Self.source).joined()
        for text in Self.explanations {
            #expect(!InputCopy.allCases.map(\.rawValue).contains(text))
            #expect(!files.contains(String(text.split(separator: "%")[0])), "\(text)")
        }
        #expect(!files.contains("accessibilityHint"))
    }

    @Test @MainActor func theMeaningHeadingIsSpokenAndNotShown() throws {
        let view = try Self.source("InputLibraryView")
        #expect(view.components(separatedBy: "Sentence meaning in English").count == 2)
        #expect(view.contains(".accessibilityLabel(Text(\"Sentence meaning in English\"))"))
        #expect(view.contains(".accessibilityValue(Text(spoken))"))
        #expect(InputMeaningText(meaning: InputMeaning(text: "Hello", origin: .unknown)).spoken.languageIdentifier == "en")
    }

    @Test func theSourceRowNamesEachSourceLicenceAndUnknown() throws {
        let unit = InputUnitRef(id: "u", kind: "sentence_set", itemIds: ["a", "b"], targetLemmas: [])
        func item(_ source: String?, _ license: String?, _ origin: String?) -> InputReadingItem {
            InputReadingItem(InputItem(id: "a", tokens: [], text: "Hola", translation: "Hello", translationSource: origin, source: source.map { InputSource(name: $0) }, license: license), in: unit)
        }
        func row(_ items: [InputReadingItem], _ lang: String = "en", _ table: [String: String] = [:]) -> String {
            String(InputCopy.joined(InputCopy.sourceParts(items), in: lang) { table[$0] }.characters)
        }
        let known = item("tatoeba", "CC-BY 2.0 FR", "human")
        #expect(row([known, known]) == "Source: Tatoeba · Licence: CC-BY 2.0 FR")
        #expect(row([item("tatoeba", "CC-BY 2.0 FR", nil)]) == "Source: Tatoeba · Licence: CC-BY 2.0 FR · Translation origin unknown")
        #expect(row([known, item(nil, nil, "human")]) == "Source: Tatoeba · Source unknown · Licence: CC-BY 2.0 FR · Licence unknown")
        #expect(row([known], "es") == "Source: Tatoeba · Licence: CC-BY 2.0 FR (English)")
        #expect(row([known], "es", ["Source: %@": "S %@"]).hasSuffix("(English)"))
        #expect(row([known], "es", ["Source: %@": "S %@", "Licence: %@": "L %@"]) == "S Tatoeba · L CC-BY 2.0 FR")
    }

    @Test func detailsShowEveryAttributionLineAndTheTileHasNoEmptyText() throws {
        let view = try Self.source("InputLibraryView")
        #expect(view.contains("attribution: bundle.attribution,"))
        #expect(view.contains("ForEach(attribution, id: \\.self) { InputLabel(InputCopy.english($0))"))
        #expect(!view.contains("bundle.attribution.filter"))
        #expect(!view.contains("LearnTile"))
        #expect(InputCopy.sourceName("tatoeba") == "Tatoeba" && InputCopy.sourceName("other") == "other")
    }

    @Test func theSessionShowsCreditsBeforeTheMeaning() throws {
        let view = try Self.source("InputStageView")
        let row = try #require(view.range(of: "            InputSourceRow(items: [item], attribution: attribution)\n        }\n        .sheet(item: $meaning)"))
        #expect(view.components(separatedBy: "InputSourceRow(").count == 2)
        #expect(view[..<row.lowerBound].hasSuffix("                }\n            }\n"))
    }
}

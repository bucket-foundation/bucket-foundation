import Foundation
import Testing
@testable import Polingual

struct InputCopyTests {
    static let table = "Polingual/Resources/%@.lproj/Localizable.strings"

    static func source(_ name: String) throws -> String {
        try String(contentsOf: LocalizationTests.appleRoot.appendingPathComponent("Bucket/Sources/Polingual/\(name).swift"), encoding: .utf8)
    }

    static func args(_ copy: InputCopy) -> [CVarArg] {
        switch copy {
        case .measured: [33]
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
        #expect(Self.literals(source).count > 10)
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
        #expect(String(InputCopy.measured.text([33], in: "en") { _ in nil }.characters).contains("33%"))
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
        ]
        for lang in LocalizationTests.languages {
            let table = try #require(LocalizationTests.table(Self.table, lang))
            for key in changed { #expect(table[key] == nil, "\(lang): \(key)") }
        }
    }
}

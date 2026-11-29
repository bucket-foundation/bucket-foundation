import Foundation
import Testing

struct InputReleaseConfigTests {
    static var project: String {
        get throws {
            try String(contentsOf: URL(fileURLWithPath: #filePath).deletingLastPathComponent().appendingPathComponent("../../project.yml").standardized, encoding: .utf8)
        }
    }

    static func values(_ key: String, _ text: String) -> [String] {
        text.split(separator: "\n").compactMap { line in
            let t = line.trimmingCharacters(in: .whitespaces)
            return t.hasPrefix(key + ":") ? t.dropFirst(key.count + 1).trimmingCharacters(in: CharacterSet(charactersIn: " \"")) : nil
        }
    }

    static func problems(_ text: String) -> [String] {
        var out: [String] = []
        if values("POLINGUAL_INPUT_STAGE", text) != ["1"] { out.append("stage") }
        if values("POLINGUAL_INPUT_EXPERIMENT", text) != [""] { out.append("experiment") }
        for key in ["POLINGUAL_INPUT_BASE", "POLINGUAL_INPUT_BAND_BASE"] {
            let found = values(key, text)
            if found.count != 1 || !found[0].hasPrefix("https:/$()/") || found[0].count < 20 { out.append(key) }
        }
        return out
    }

    @Test func inputIsOnWithBothBasesAndNoExperiment() throws {
        #expect(Self.problems(try Self.project) == [])
    }

    static func builtProblems(_ info: [String: Any]) -> [String] {
        var out: [String] = []
        if info["PolingualInputStage"] as? String != "1" { out.append("stage") }
        if info["PolingualInputExperiment"] as? String != "" { out.append("experiment") }
        for key in ["PolingualInputBase", "PolingualInputBandBase"] {
            let url = (info[key] as? String).flatMap(URL.init(string:))
            if url?.scheme != "https" || url?.host?.isEmpty != false { out.append(key) }
        }
        return out
    }

    @Test func theBuiltAppCarriesTheInputSettings() {
        #expect(Self.builtProblems(Bundle.main.infoDictionary ?? [:]) == [])
    }

    @Test func blankBuiltValuesFail() {
        #expect(Self.builtProblems(["PolingualInputStage": "0", "PolingualInputExperiment": "", "PolingualInputBase": "https:", "PolingualInputBandBase": ""]) == ["stage", "PolingualInputBase", "PolingualInputBandBase"])
    }

    @Test func exploreCopyNeverMentionsAStory() throws {
        let view = try String(contentsOf: URL(fileURLWithPath: #filePath).deletingLastPathComponent().appendingPathComponent("../../Bucket/Sources/Polingual/InputLibraryView.swift").standardized, encoding: .utf8)
        #expect(!view.lowercased().contains("story"))
        #expect(view.contains("Text(\"Sentence set\")"))
        for lang in LocalizationTests.languages {
            let table = try #require(LocalizationTests.table("Polingual/Resources/%@.lproj/Localizable.strings", lang))
            #expect(!table.keys.contains { $0.contains("They do not tell a story") })
        }
    }

    @Test func emptyValuesFail() {
        let bad = "POLINGUAL_INPUT_STAGE: \"\"\nPOLINGUAL_INPUT_EXPERIMENT: \"1\"\nPOLINGUAL_INPUT_BASE: \"\"\nPOLINGUAL_INPUT_BAND_BASE: http://x.test/aaaaaaaaaaaaaaaaaaaa"
        #expect(Self.problems(bad) == ["stage", "experiment", "POLINGUAL_INPUT_BASE", "POLINGUAL_INPUT_BAND_BASE"])
    }
}

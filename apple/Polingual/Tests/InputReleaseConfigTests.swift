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

    @Test func emptyValuesFail() {
        let bad = "POLINGUAL_INPUT_STAGE: \"\"\nPOLINGUAL_INPUT_EXPERIMENT: \"1\"\nPOLINGUAL_INPUT_BASE: \"\"\nPOLINGUAL_INPUT_BAND_BASE: http://x.test/aaaaaaaaaaaaaaaaaaaa"
        #expect(Self.problems(bad) == ["stage", "experiment", "POLINGUAL_INPUT_BASE", "POLINGUAL_INPUT_BAND_BASE"])
    }
}

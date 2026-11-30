import BucketKit
import SwiftUI
import XCTest
@testable import Polingual

@MainActor
final class RenderedWordTests: XCTestCase {
    private final class Lines: @unchecked Sendable {
        var layouts: [[(start: Int, width: CGFloat, height: CGFloat)]] = []
    }

    private struct Recorder: TextRenderer {
        let lines: Lines

        func draw(layout: Text.Layout, in context: inout GraphicsContext) {
            let first = layout.flatMap { $0.flatMap(\.characterIndices) }.min()
            lines.layouts.append(layout.map { line in
                let start = line.flatMap(\.characterIndices).min()
                let offset = first.flatMap { f in start.map { f.distance(to: $0) } } ?? -1
                return (offset, line.typographicBounds.width, line.typographicBounds.ascent + line.typographicBounds.descent)
            })
            for line in layout { context.draw(line) }
        }
    }

    private static let narrow: CGFloat = 295
    private static let compound = "Geschwindigkeitsbegrenzung"
    private static let wide = "WWWMMMWWWMMM"
    private static let samples: [(text: String, lang: String)] = [
        (compound, "de"), (wide, "de"), ("Eine \(compound) bitte", "de"), ("un momento, por favor", "es"), ("электрификация", "ru"), ("подожди секунду", "ru"), ("انتظرِ قليلا", "ar"),
    ]
    private static let sizes: [DynamicTypeSize] = [.large, .accessibility5]

    private func draw(_ view: some View, _ type: DynamicTypeSize) -> [[(start: Int, width: CGFloat, height: CGFloat)]] {
        let lines = Lines()
        let content = view.textRenderer(Recorder(lines: lines)).frame(width: Self.narrow).dynamicTypeSize(type)
        XCTAssertNotNil(ImageRenderer(content: content).cgImage)
        return lines.layouts
    }

    private func starts(_ text: String) -> Set<Int> {
        var out: Set<Int> = [0]
        for (i, c) in text.enumerated() where c == " " { out.insert(text.prefix(i + 1).utf16.count) }
        return out
    }

    private func assertWhole(_ text: String, _ layouts: [[(start: Int, width: CGFloat, height: CGFloat)]], _ type: DynamicTypeSize) {
        XCTAssertFalse(layouts.isEmpty, "\(text) was not drawn at \(type)")
        let words = text.split(separator: " ").count
        for layout in layouts {
            XCTAssertLessThanOrEqual(layout.count, words, "\(text) split at \(type): \(layout)")
            for line in layout {
                XCTAssertTrue(starts(text).contains(line.start), "\(text) split at offset \(line.start), \(type): \(layout)")
                XCTAssertLessThanOrEqual(line.width, Self.narrow + 1, "\(text) is too wide at \(type)")
            }
        }
    }

    func testTheRecorderSeesASplitWord() {
        let layouts = draw(Text(Self.compound).font(PL.script(46, .bold)).fixedSize(horizontal: false, vertical: true), .accessibility5)
        XCTAssertGreaterThan(layouts.first?.count ?? 0, 1)
        XCTAssertFalse(layouts.first?.allSatisfy { starts(Self.compound).contains($0.start) } ?? true)
    }

    func testLargestTypeScalesTheRenderedText() throws {
        let word = AskWord(word: "so", lang: "es", sub: nil)
        let small = try XCTUnwrap(draw(word, .large).first?.first?.height)
        let large = try XCTUnwrap(draw(word, .accessibility5).first?.first?.height)
        XCTAssertGreaterThan(large, small * 1.5)
    }

    func testPromptKeepsEveryWordWhole() {
        for type in Self.sizes {
            for s in Self.samples {
                assertWhole(s.text, draw(AskWord(word: s.text, lang: s.lang, sub: nil), type), type)
            }
        }
    }

    func testAnswerRowKeepsEveryWordWhole() {
        for type in Self.sizes {
            for s in Self.samples {
                for state in [RowState.right, .wrong, .other] {
                    let layouts = draw(AnswerRow(word: s.text, lang: s.lang, state: state), type)
                    XCTAssertEqual(layouts.count, 2, "\(s.text) \(type)")
                    XCTAssertEqual(layouts.first?.count, 1, "The \(s.lang) name split at \(type)")
                    assertWhole(s.text, Array(layouts.dropFirst()), type)
                }
            }
        }
    }
}

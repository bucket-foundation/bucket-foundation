import BucketKit
import ImageIO
import SwiftUI
import UniformTypeIdentifiers
import XCTest
@testable import Polingual

@MainActor
final class PhraseTapHostTests: XCTestCase {
    private func image(_ word: String, meaning: String? = nil) throws -> CGImage {
        let row = AnswerRow(word: word, lang: "es", state: .right, meaning: meaning)
            .frame(width: 252)
            .dynamicTypeSize(.accessibility5)
            .background(PL.card)
        let image = try XCTUnwrap(ImageRenderer(content: row).cgImage)
        let data = NSMutableData()
        let out = try XCTUnwrap(CGImageDestinationCreateWithData(data, UTType.png.identifier as CFString, 1, nil))
        CGImageDestinationAddImage(out, image, nil)
        XCTAssertTrue(CGImageDestinationFinalize(out))
        let shot = XCTAttachment(data: data as Data, uniformTypeIdentifier: UTType.png.identifier)
        shot.lifetime = .keepAlways
        add(shot)
        return image
    }

    func testPhraseSheetsAreOffByDefault() {
        let values = EnvironmentValues()
        XCTAssertFalse(values.phraseSheets)
        XCTAssertNil(values.phraseRoot)
        for url in tapText("un momento", "it").runs.compactMap({ $0.link }) { XCTAssertNil(WordTaps.phrase(in: url)) }
    }

    func testRootTextCarriesNoPhraseInAnOptedInCard() {
        let text = "wait a moment"
        let linked = tapText(text, "en", phrase: WordTaps.phrase(text, lang: "en", root: "en")).runs.compactMap { $0.link }
        XCTAssertFalse(linked.isEmpty)
        for url in linked { XCTAssertNil(WordTaps.phrase(in: url)) }
    }

    func testAnswerRowGrowsWithItsWordAndMeaning() throws {
        let phrase = "un momento, por favor, espere aquí"
        let long = Array(repeating: phrase, count: 4).joined(separator: " ")
        XCTAssertGreaterThan(try image(long).height, try image(phrase).height)
        XCTAssertGreaterThan(try image("espere", meaning: long).height, try image("espere", meaning: phrase).height)
    }
}

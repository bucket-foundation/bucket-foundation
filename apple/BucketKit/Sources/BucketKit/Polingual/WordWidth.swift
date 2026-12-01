import CoreText
import Foundation

public enum WordWidth {
    public static func pieces(_ text: String) -> [String] {
        let starts = WordTaps.words(text).map(\.range.lowerBound)
        guard !starts.isEmpty else { return [] }
        let bounds = [text.startIndex] + starts.dropFirst() + [text.endIndex]
        return zip(bounds, bounds.dropFirst()).map { text[$0..<$1].trimmingCharacters(in: .whitespacesAndNewlines) }
    }

    public static func longest(_ text: String, font: String, size: CGFloat, tracking: CGFloat = 0) -> CGFloat {
        PLFonts.register()
        let face = CTFontCreateWithName(font as CFString, 100, nil)
        let key = NSAttributedString.Key(kCTFontAttributeName as String)
        let widths = pieces(text).map { piece in
            let line = CTLineCreateWithAttributedString(NSAttributedString(string: piece, attributes: [key: face]))
            return CGFloat(CTLineGetTypographicBounds(line, nil, nil, nil)) * size / 100 + tracking * CGFloat(piece.count)
        }
        return (widths.max() ?? 0) * 1.02
    }
}

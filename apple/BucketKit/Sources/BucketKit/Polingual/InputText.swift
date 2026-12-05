import Foundation

public struct InputPiece: Equatable, Hashable, Sendable {
    public var before = ""
    public var word: InputToken?
    public var after = ""

    public var text: String { before + (word?.surface ?? "") + after }
}

extension InputStage {
    static func unspaced(_ c: Character) -> Bool {
        c.unicodeScalars.contains { s in
            switch s.value {
            case 0x0E00...0x0EFF, 0x1000...0x109F, 0x1780...0x17FF, 0x1950...0x19DF, 0x1A20...0x1AAF, 0xA9E0...0xA9FF, 0xAA60...0xAADF, 0x11700...0x1174F, 0x3005...0x3007, 0x3040...0x30FF, 0x31F0...0x31FF, 0xFF66...0xFF9D, 0x3400...0x4DBF, 0x4E00...0x9FFF, 0xF900...0xFAFF, 0x20000...0x323AF: true
            default: false
            }
        }
    }

    static func wordLike(_ c: Character) -> Bool { c.isLetter || c.isNumber || unspaced(c) }

    static func joined(_ a: Character?, _ b: Character?) -> Bool {
        guard let a, let b else { return false }
        return a.isLetter && b.isLetter && !unspaced(a) && !unspaced(b)
    }

    static func opens(_ c: Character) -> Bool {
        if c == "¿" || c == "¡" || c == "„" || c == "‚" { return true }
        switch c.unicodeScalars.first?.properties.generalCategory {
        case .openPunctuation, .initialPunctuation: return true
        default: return false
        }
    }

    static func matches(_ text: String, _ tokens: [InputToken], at i: Int, from start: String.Index, first: Bool, options: String.CompareOptions = []) -> [Range<String.Index>] {
        let surface = tokens[i].surface
        var out: [Range<String.Index>] = []
        var from = start
        while !surface.isEmpty, from < text.endIndex, let r = text.range(of: surface, options: options, range: from..<text.endIndex) {
            let left = r.lowerBound > text.startIndex && joined(text[text.index(before: r.lowerBound)], text[r.lowerBound])
            let right = r.upperBound < text.endIndex && joined(text[text.index(before: r.upperBound)], text[r.upperBound])
            let leftOk = !left || i > 0 && text[..<r.lowerBound].range(of: tokens[i - 1].surface, options: options.union([.anchored, .backwards])) != nil
            let rightOk = !right || i + 1 < tokens.count && text[r.upperBound...].range(of: tokens[i + 1].surface, options: options.union(.anchored)) != nil
            if leftOk && rightOk {
                out.append(r)
                if first { break }
            }
            from = text.index(after: r.lowerBound)
        }
        return out
    }

    static func align(_ text: String, _ tokens: [InputToken]) -> [(token: InputToken, range: Range<String.Index>)] {
        var greedy: [(token: InputToken, range: Range<String.Index>)] = []
        var from = text.startIndex
        for i in tokens.indices {
            guard let r = matches(text, tokens, at: i, from: from, first: true).first else { break }
            greedy.append((tokens[i], r))
            from = r.upperBound
        }
        if greedy.count == tokens.count { return greedy }
        let all = tokens.indices.flatMap { i in matches(text, tokens, at: i, from: text.startIndex, first: false, options: .caseInsensitive).map { (token: i, range: $0) } }
        let weight = all.map { text[$0.range] == tokens[$0.token].surface ? tokens.count + 2 : tokens.count + 1 }
        var best = weight
        var next = Array<Int?>(repeating: nil, count: all.count)
        for a in all.indices.reversed() {
            for b in all.indices[(a + 1)...] where all[b].token > all[a].token && all[b].range.lowerBound >= all[a].range.upperBound && best[b] + weight[a] > best[a] {
                best[a] = best[b] + weight[a]
                next[a] = b
            }
        }
        var at = all.indices.max { best[$0] != best[$1] ? best[$0] < best[$1] : $0 > $1 }
        var out: [(token: InputToken, range: Range<String.Index>)] = []
        while let a = at {
            out.append((tokens[all[a].token], all[a].range))
            at = next[a]
        }
        return out
    }

    public static func pieces(_ text: String, _ tokens: [InputToken]) -> [[InputPiece]] {
        if text.isEmpty { return tokens.isEmpty ? [] : [tokens.map { InputPiece(word: $0, after: " ") }] }
        var lines: [[InputPiece]] = [[]]
        var pending = ""
        var spaced = true
        var closers: [Character] = []

        func add(_ piece: InputPiece) { lines[lines.count - 1].append(piece) }
        func flush() {
            if !pending.isEmpty { add(InputPiece(before: pending)) }
            pending = ""
        }
        func fill(_ gap: Substring) {
            for c in gap {
                let line = lines.count - 1
                let closes = closers.last == c
                if closes { closers.removeLast() }
                else if c == "„" { closers.append("“") }
                else if c == "‚" { closers.append("‘") }
                else if c == "»", spaced { closers.append("«") }
                let starts = !closes && opens(c)
                if c.isNewline {
                    flush()
                    lines.append([])
                    spaced = true
                } else if c.isWhitespace {
                    flush()
                    if lines[line].isEmpty { add(InputPiece()) }
                    lines[line][lines[line].count - 1].after.append(c)
                    spaced = true
                } else if pending.isEmpty, !spaced, !starts, !wordLike(c) {
                    lines[line][lines[line].count - 1].after.append(c)
                } else {
                    if pending.contains(where: unspaced), starts || wordLike(c) { flush() }
                    pending.append(c)
                    spaced = false
                }
            }
        }

        var from = text.startIndex
        for m in align(text, tokens) {
            fill(text[from..<m.range.lowerBound])
            if pending.contains(where: unspaced) { flush() }
            add(InputPiece(before: pending, word: InputToken(surface: String(text[m.range]), lemma: m.token.lemma)))
            pending = ""
            spaced = false
            from = m.range.upperBound
        }
        fill(text[from...])
        flush()
        return lines
    }

    public static func shown(_ gap: String, rtl: Bool) -> String {
        let fixed = String(gap.map { $0.isWhitespace ? "\u{00A0}" : $0 })
        return rtl && !fixed.isEmpty ? "\u{200F}\(fixed)\u{200F}" : fixed
    }

    public static func preCard(_ plan: InputPlan, gloss: (String) -> String?) -> [(word: String, meaning: String)] {
        (plan.newWords + plan.glossed).compactMap { word in InputSource.text(gloss(word)).map { (word, $0) } }
    }
}

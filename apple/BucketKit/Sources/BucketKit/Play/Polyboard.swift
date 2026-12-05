import Foundation

public enum Premium: Sendable, Equatable, Hashable {
    case none, doubleLetter, tripleLetter, doubleWord, tripleWord
}

public struct BoardEntry: Sendable, Equatable, Hashable {
    public let lang: String
    public let form: String
    public let meaning: String

    public init(lang: String, form: String, meaning: String) {
        self.lang = lang
        self.form = form
        self.meaning = meaning
    }
}

public struct BoardWord: Sendable, Equatable, Hashable {
    public let word: String
    public let entry: BoardEntry
    public let cells: [Int]
    public let score: Int
    public let newLanguage: Bool
}

public struct BoardMove: Sendable, Equatable {
    public let words: [BoardWord]
    public let score: Int
    public let bingo: Bool
}

public enum BoardCheck: Sendable, Equatable {
    case ok(BoardMove)
    case bad(BoardProblem)
}

public enum BoardProblem: String, Sendable, Equatable {
    case empty, taken, line, gap, alone, center, unknown
}

public struct PolyboardDay: Sendable, Equatable {
    public let date: String
    public let langs: [String]
    public let start: BoardWord
    public let bag: [String]
    public let dictionary: [String: [BoardEntry]]
}

public enum Polyboard {
    public static let size = 7
    public static let rack = 7
    public static let turns = 8
    public static let bingoBonus = 20
    public static let fallbackLangs = ["es", "fr", "it"]
    public static let wordLengths = 2...size

    static let values: [Character: Int] = {
        var v: [Character: Int] = [:]
        for c in "eaionrstlu" { v[c] = 1 }
        for c in "dgcmp" { v[c] = 2 }
        for c in "bfhv" { v[c] = 3 }
        for c in "ywk" { v[c] = 4 }
        for c in "jx" { v[c] = 8 }
        for c in "qz" { v[c] = 10 }
        return v
    }()

    public static func value(_ letter: String) -> Int { letter.first.flatMap { values[$0] } ?? 1 }

    public static func premium(_ cell: Int, size: Int = size) -> Premium {
        let r = cell / size, c = cell % size, m = size - 1
        if (r == 0 || r == m) && (c == 0 || c == m) { return .tripleWord }
        if (r == 1 || r == m - 1) && (c == 1 || c == m - 1) { return .doubleWord }
        if (r == 2 || r == m - 2) && (c == 2 || c == m - 2) { return .tripleLetter }
        if (r == 0 || r == m) && c == m / 2 || (c == 0 || c == m) && r == m / 2 { return .doubleLetter }
        return .none
    }

    public static func cell(_ row: Int, _ col: Int) -> Int { row * size + col }

    public static func fold(_ form: String, longest: Int = size) -> String? {
        let f = Polyword.fold(form)
        guard (2...longest).contains(f.count), Polyword.isAsciiLower(f) else { return nil }
        return f
    }

    public static func dictionary(_ items: [LangItem], langs: [String], root: String, longest: Int = size) -> [String: [BoardEntry]] {
        var out: [String: [BoardEntry]] = [:]
        for item in items where item.kind == .word {
            let meaning = item.form(root) ?? item.gloss
            for lang in langs {
                guard let form = item.form(lang), let key = fold(form, longest: longest) else { continue }
                if out[key]?.contains(where: { $0.lang == lang }) == true { continue }
                out[key, default: []].append(BoardEntry(lang: lang, form: form, meaning: meaning))
            }
        }
        return out
    }

    public static func extend(_ base: [String: [BoardEntry]], lexicons: [Lexicon], longest: Int = size) -> [String: [BoardEntry]] {
        var out = base
        for lex in lexicons {
            for entry in lex.entries {
                guard let key = fold(entry.word, longest: longest), out[key]?.contains(where: { $0.lang == lex.lang }) != true else { continue }
                guard let meaning = entry.meaning ?? entry.lemma.flatMap({ lemmaMeaning(lex, $0) }) else { continue }
                out[key, default: []].append(BoardEntry(lang: lex.lang, form: entry.word, meaning: meaning))
            }
        }
        return out
    }

    static func lemmaMeaning(_ lex: Lexicon, _ lemma: String) -> String? {
        guard let i = lex.exact[Lexicon.key(lemma)]?.first, let m = lex.entries[i].meaning else { return nil }
        return "\(m) (\(lemma))"
    }

    public static func boardLangs(_ targets: [String], items: [LangItem], min: Int = 150) -> [String] {
        func count(_ lang: String) -> Int {
            var n = 0
            for item in items where item.kind == .word {
                if let form = item.form(lang), fold(form) != nil { n += 1 }
            }
            return n
        }
        let usable = targets.filter { count($0) >= min }
        return usable.isEmpty ? fallbackLangs : Array(usable.prefix(4))
    }

    public static func day(_ items: [LangItem], targets: [String], date: String, root: String = PlayDecks.root, lexicons: (String) -> Lexicon? = { _ in nil }) -> PolyboardDay? {
        let langs = boardLangs(targets, items: items)
        let dict = dictionary(items, langs: langs, root: root)
        var rand = WebRandom(WebRandom.seedOf("polyboard:\(date)"))
        let keys = dict.keys.sorted()
        guard let startKey = rand.shuffled(keys.filter { $0.count == 5 }).first, let startEntry = dict[startKey]?.first else { return nil }
        let row = size / 2, first = (size - 5) / 2
        let start = BoardWord(word: startKey, entry: startEntry, cells: (0..<5).map { cell(row, first + $0) }, score: 0, newLanguage: false)
        var letters: [String] = []
        let feed = rand.shuffled(keys.filter { (3...6).contains($0.count) && $0 != startKey })
        for w in feed.prefix(14) { letters += w.map(String.init) }
        guard letters.count >= rack * 3 else { return nil }
        let full = extend(dict, lexicons: langs.compactMap(lexicons))
        return PolyboardDay(date: date, langs: langs, start: start, bag: rand.shuffled(letters), dictionary: full)
    }

    public static func startBoard(_ day: PolyboardDay) -> [Int: String] {
        Dictionary(uniqueKeysWithValues: zip(day.start.cells, day.start.word.map(String.init)))
    }

    public static func draw(_ rack: [String], bag: [String]) -> (rack: [String], bag: [String]) {
        let n = max(0, min(Polyboard.rack - rack.count, bag.count))
        return (rack + bag.prefix(n), Array(bag.dropFirst(n)))
    }

    public static func center(size: Int) -> Int { (size / 2) * size + size / 2 }

    static func run(_ board: [Int: String], through cell: Int, horizontal: Bool, size: Int = size) -> [Int] {
        let step = horizontal ? 1 : size
        let r = cell / size, c = cell % size
        func inLine(_ i: Int) -> Bool { i >= 0 && i < size * size && (horizontal ? i / size == r : i % size == c) }
        var lo = cell, hi = cell
        while inLine(lo - step), board[lo - step] != nil { lo -= step }
        while inLine(hi + step), board[hi + step] != nil { hi += step }
        return Array(stride(from: lo, through: hi, by: step))
    }

    static func neighbors(_ cell: Int, size: Int = size) -> [Int] {
        let r = cell / size, c = cell % size
        return [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)].filter { (0..<size).contains($0.0) && (0..<size).contains($0.1) }.map { $0.0 * size + $0.1 }
    }

    public static func check(_ board: [Int: String], placed: [Int: String], dictionary: [String: [BoardEntry]], used: Set<String>, size: Int = size) -> BoardCheck {
        guard !placed.isEmpty else { return .bad(.empty) }
        guard placed.keys.allSatisfy({ (0..<size * size).contains($0) && board[$0] == nil }) else { return .bad(.taken) }
        let cells = placed.keys.sorted()
        let rows = Set(cells.map { $0 / size }), cols = Set(cells.map { $0 % size })
        guard rows.count == 1 || cols.count == 1 else { return .bad(.line) }
        let merged = board.merging(placed) { a, _ in a }
        let horizontal: Bool
        if cells.count > 1 {
            horizontal = rows.count == 1
        } else {
            horizontal = run(merged, through: cells[0], horizontal: true, size: size).count > 1 || run(merged, through: cells[0], horizontal: false, size: size).count == 1
        }
        let main = run(merged, through: cells[0], horizontal: horizontal, size: size)
        guard cells.allSatisfy(main.contains) else { return .bad(.gap) }
        if board.isEmpty {
            guard cells.contains(center(size: size)) else { return .bad(.center) }
        } else {
            let touches = cells.contains { c in neighbors(c, size: size).contains { board[$0] != nil } }
            guard touches else { return .bad(.alone) }
        }
        var runs = [main]
        for c in cells {
            let cross = run(merged, through: c, horizontal: !horizontal, size: size)
            if cross.count > 1 { runs.append(cross) }
        }
        guard main.count > 1 else { return .bad(.unknown) }
        var words: [BoardWord] = []
        var langsSoFar = used
        for r in runs {
            let word = r.compactMap { merged[$0] }.joined()
            guard let entries = dictionary[word], !entries.isEmpty else { return .bad(.unknown) }
            let entry = entries.first { !langsSoFar.contains($0.lang) } ?? entries[0]
            let fresh = !langsSoFar.contains(entry.lang)
            langsSoFar.insert(entry.lang)
            words.append(BoardWord(word: word, entry: entry, cells: r, score: score(r, merged: merged, placed: placed, fresh: fresh, size: size), newLanguage: fresh))
        }
        let bingo = placed.count == rack
        return .ok(BoardMove(words: words, score: words.reduce(0) { $0 + $1.score } + (bingo ? bingoBonus : 0), bingo: bingo))
    }

    static func score(_ cells: [Int], merged: [Int: String], placed: [Int: String], fresh: Bool, size: Int = size) -> Int {
        var sum = 0, mult = 1
        for c in cells {
            let v = value(merged[c] ?? "")
            guard placed[c] != nil else { sum += v; continue }
            switch premium(c, size: size) {
            case .doubleLetter: sum += v * 2
            case .tripleLetter: sum += v * 3
            case .doubleWord: sum += v; mult *= 2
            case .tripleWord: sum += v; mult *= 3
            case .none: sum += v
            }
        }
        return sum * mult * (fresh ? 2 : 1)
    }
}

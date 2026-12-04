import BucketKit
import SwiftUI

struct PolyboardGame: View {
    @Environment(LangStore.self) private var langs
    @Environment(\.verticalSizeClass) private var vertical
    @Environment(\.playRoom) private var room
    @Environment(\.playSpan) private var span
    @State private var feel = GameFeel()
    @State private var day: PolyboardDay?
    @State private var board: [Int: String] = [:]
    @State private var placed: [Int: String] = [:]
    @State private var rack: [String] = []
    @State private var bag: [String] = []
    @State private var picked: Int?
    @State private var played: [BoardWord] = []
    @State private var turn = 0
    @State private var score = 0
    @State private var problem: BoardProblem?
    @State private var finished = false
    @State private var confirmFinish = false
    @State private var root = "en"
    @State private var entered = false
    @State private var round = PracticeRound()
    @State private var deck = PlayDecks.deckDay()
    @State private var loaded = false

    var done: Bool { finished || PlayLaunch.endGame || turn >= Polyboard.turns || (rack.isEmpty && bag.isEmpty && placed.isEmpty) }
    var wide: Bool { vertical == .compact }
    var usedLangs: Set<String> { Set(played.map(\.entry.lang)) }

    var body: some View {
        PlayScene(game: .polyboard, feel: feel, burst: false) {
            if let day {
                if !entered && !round.practicing {
                    VStack(spacing: PL.Space.s3) {
                        RecordedRound(kind: .polyboard, deck: deck, practice: round.score, root: root) { start(day) }
                        PolyboardFriendsButton()
                    }
                } else if done {
                    VStack(spacing: PL.Space.s3) {
                        results(day)
                        PolyboardFriendsButton()
                    }
                } else {
                    play(day)
                }
            } else if loaded {
                PlayNote(text: String(localized: "No board today for your languages. Add a language with the Latin alphabet in Learn."))
            } else {
                ProgressView().tint(PL.paper)
            }
        }
        .task {
            await langs.load()
            guard day == nil, let corpus = langs.corpus else { return }
            root = langs.deckRoot(corpus)
            entered = !DailyLedger.shared.hasPlayed(.polyboard, deck: deck)
            let items = corpus.items, targets = langs.playTargets, date = deck, base = root
            let fresh = await Task.detached(priority: .userInitiated) {
                Polyboard.day(items, targets: targets, date: date, root: base, lexicons: { TranslateCard.lexicons.lexicon($0) })
            }.value
            day = fresh
            loaded = true
            if let fresh { reset(fresh) }
        }
    }

    var gap: CGFloat { wide ? 0 : 4 }
    static let trayGap: CGFloat = 4
    static let least: CGFloat = 44
    static let portraitChrome: CGFloat = 236

    func cellSide(across: CGFloat, down: CGFloat) -> CGFloat {
        let n = CGFloat(Polyboard.size)
        return max(Self.least, min(56, (min(across, down) - gap * (n - 1)) / n))
    }

    func traySide(_ width: CGFloat) -> CGFloat {
        max(Self.least, min(52, (width - Self.trayGap * CGFloat(Polyboard.rack - 1)) / CGFloat(Polyboard.rack)))
    }

    @ViewBuilder
    func play(_ d: PolyboardDay) -> some View {
        let inner = span - PL.Space.s4 * 2
        if wide {
            let side = cellSide(across: inner * 0.55, down: room - PL.Space.s2 - 4)
            let boardWidth = side * CGFloat(Polyboard.size) + gap * CGFloat(Polyboard.size - 1)
            HStack(alignment: .top, spacing: PL.Space.s4) {
                grid(side)
                VStack(alignment: .leading, spacing: PL.Space.s3) {
                    header(d)
                    tray(traySide(inner - boardWidth - PL.Space.s4))
                    controls
                    status
                }
            }
        } else {
            VStack(alignment: .leading, spacing: PL.Space.s3) {
                header(d)
                grid(cellSide(across: inner, down: room - Self.portraitChrome)).frame(maxWidth: .infinity)
                tray(traySide(inner))
                controls
                status
            }
        }
    }

    func header(_ d: PolyboardDay) -> some View {
        HStack(spacing: PL.Space.s2) {
            ForEach(d.langs, id: \.self) { lang in
                PlayFlag(lang: lang, size: 22).opacity(usedLangs.contains(lang) ? 0.45 : 1)
            }
            Spacer(minLength: 0)
            Text("Turn \(min(turn + 1, Polyboard.turns)) of \(Polyboard.turns)").font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.85))
            Text("\(score)").font(PL.heading.font()).monospacedDigit().foregroundStyle(PL.paper).accessibilityIdentifier("boardScore")
        }
    }

    func grid(_ side: CGFloat) -> some View {
        VStack(spacing: gap) {
            ForEach(0..<Polyboard.size, id: \.self) { r in
                HStack(spacing: gap) {
                    ForEach(0..<Polyboard.size, id: \.self) { c in
                        square(Polyboard.cell(r, c), side: side)
                    }
                }
            }
        }
        .fixedSize()
    }

    func square(_ cell: Int, side: CGFloat) -> some View {
        let letter = board[cell] ?? placed[cell]
        let pending = placed[cell] != nil
        return Button { tap(cell) } label: {
            ZStack {
                RoundedRectangle(cornerRadius: PL.Radius.sm).fill(letter == nil ? premiumColor(cell) : pending ? PL.ochre : PL.card)
                if let letter {
                    tileFace(letter, side: side, ink: pending ? PL.paper : PL.ink)
                } else if let label = premiumLabel(cell) {
                    Text(label).font(.system(size: side * 0.26, weight: .bold)).foregroundStyle(PL.paper.opacity(0.9))
                }
            }
            .padding(wide ? 1.5 : 0)
            .frame(width: side, height: side)
            .contentShape(.rect)
        }
        .buttonStyle(.plain)
        .allowsHitTesting(board[cell] == nil)
        .accessibilityLabel(letter.map { $0.uppercased() } ?? premiumLabel(cell) ?? String(localized: "Empty"))
        .accessibilityIdentifier("board-\(cell)")
    }

    func tileFace(_ letter: String, side: CGFloat, ink: Color) -> some View {
        ZStack(alignment: .bottomTrailing) {
            Text(letter.uppercased()).font(.system(size: side * 0.5, weight: .bold, design: .rounded)).foregroundStyle(ink).frame(maxWidth: .infinity, maxHeight: .infinity)
            Text("\(Polyboard.value(letter))").font(.system(size: side * 0.22, weight: .semibold)).foregroundStyle(ink.opacity(0.75)).padding(3)
        }
    }

    func premiumColor(_ cell: Int) -> Color {
        switch Polyboard.premium(cell) {
        case .tripleWord: PL.vermilion
        case .doubleWord: PL.tyrian
        case .tripleLetter: PL.lapis
        case .doubleLetter: PL.maya
        case .none: PL.paper.opacity(0.14)
        }
    }

    func premiumLabel(_ cell: Int) -> String? {
        switch Polyboard.premium(cell) {
        case .tripleWord: "3W"
        case .doubleWord: "2W"
        case .tripleLetter: "3L"
        case .doubleLetter: "2L"
        case .none: nil
        }
    }

    func tray(_ side: CGFloat) -> some View {
        HStack(spacing: Self.trayGap) {
            ForEach(Array(rack.enumerated()), id: \.offset) { i, letter in
                Button { picked = picked == i ? nil : i } label: {
                    tileFace(letter, side: side, ink: PL.ink)
                        .frame(width: side, height: side)
                        .background(picked == i ? PL.ochre : PL.card, in: .rect(cornerRadius: PL.Radius.sm))
                        .overlay { if picked == i { RoundedRectangle(cornerRadius: PL.Radius.sm).stroke(PL.paper, lineWidth: 3) } }
                }
                .buttonStyle(.plain)
                .accessibilityLabel(letter.uppercased())
                .accessibilityAddTraits(picked == i ? .isSelected : [])
                .accessibilityIdentifier("rack-\(i)")
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    var controls: some View {
        HStack(spacing: PL.Space.s2) {
            Button("Play word") { submit() }
                .buttonStyle(.pl(.primary, size: .md))
                .disabled(placed.isEmpty)
                .accessibilityIdentifier("boardPlay")
            Button(placed.isEmpty ? "Swap" : "Clear") { placed.isEmpty ? swap() : clear() }
                .buttonStyle(.pl(.ghost, size: .md, full: false))
                .disabled(placed.isEmpty && bag.isEmpty)
            Button("Finish") { confirmFinish = true }
                .buttonStyle(.pl(.quiet, size: .md, full: false))
                .accessibilityIdentifier("boardFinish")
                .confirmationDialog("End today's board?", isPresented: $confirmFinish, titleVisibility: .visible) {
                    Button("End with \(score) points", role: .destructive) { clear(); finished = true }
                    Button("Keep playing", role: .cancel) {}
                } message: {
                    Text("Your score for today's board is final.")
                }
        }
    }

    @ViewBuilder
    var status: some View {
        if let problem {
            Text(LocalizedStringKey(message(problem))).font(PL.small.font()).foregroundStyle(PL.paper).accessibilityIdentifier("boardProblem")
        } else if let last = played.last {
            HStack(spacing: PL.Space.s2) {
                PlayFlag(lang: last.entry.lang, size: 20)
                Text("\(last.entry.form) · \(last.entry.meaning)").font(PL.body.font()).foregroundStyle(PL.paper).lineLimit(1).minimumScaleFactor(0.7)
                if last.newLanguage { PLBadge(String(localized: "New language ×2")) }
            }
        } else {
            Text("Spell a word in any of your languages. A word in a language you have not used yet scores double.")
                .font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.85)).fixedSize(horizontal: false, vertical: true)
        }
    }

    func message(_ p: BoardProblem) -> String {
        switch p {
        case .empty: String(localized: "Place a tile first.")
        case .taken: String(localized: "That square is taken.")
        case .line: String(localized: "Keep your tiles in one row or one column.")
        case .gap: String(localized: "Your tiles need to join into one word.")
        case .alone: String(localized: "Touch a word already on the board.")
        case .center: String(localized: "The first word must cover the star.")
        case .unknown: String(localized: "Not a word in your languages yet.")
        }
    }

    func tap(_ cell: Int) {
        problem = nil
        if let letter = placed.removeValue(forKey: cell) {
            rack.append(letter)
            return
        }
        guard board[cell] == nil, let i = picked, rack.indices.contains(i) else { return }
        placed[cell] = rack.remove(at: i)
        picked = rack.isEmpty ? nil : min(i, rack.count - 1)
    }

    func submit() {
        guard let d = day else { return }
        switch Polyboard.check(board, placed: placed, dictionary: d.dictionary, used: usedLangs) {
        case .bad(let p):
            problem = p
            feel.record(false)
        case .ok(let move):
            board.merge(placed) { a, _ in a }
            placed = [:]
            played += move.words
            score += move.score
            turn += 1
            refill()
            feel.record(true, points: move.score)
            if let main = move.words.first { LangVoice.shared.speak(main.entry.form, main.entry.lang) }
        }
    }

    func clear() {
        rack += placed.keys.sorted().compactMap { placed[$0] }
        placed = [:]
        problem = nil
    }

    func swap() {
        guard !bag.isEmpty else { return }
        bag += rack
        rack = []
        refill()
        turn += 1
        picked = nil
    }

    func refill() {
        let drawn = Polyboard.draw(rack, bag: bag)
        rack = drawn.rack
        bag = drawn.bag
        picked = rack.isEmpty ? nil : 0
    }

    func start(_ d: PolyboardDay) {
        round.begin()
        reset(d)
    }

    func reset(_ d: PolyboardDay) {
        feel.reset()
        board = Polyboard.startBoard(d)
        placed = [:]
        rack = []
        bag = d.bag
        played = []
        turn = 0
        score = 0
        problem = nil
        finished = false
        refill()
    }

    func results(_ d: PolyboardDay) -> some View {
        let title = String(localized: "\(score) points")
        let words = played.filter { $0.word.count > 1 }
        let shape = GameShare.Shape.points(score, marks: words.map(\.newLanguage))
        return PlayResults(
            title: title,
            line: String(localized: "\(words.count) words in \(Set(words.map(\.entry.lang)).count) languages. A new board arrives tomorrow."),
            reveals: playWords(([d.start] + words).map { PlayRevealItem(lang: $0.entry.lang, form: $0.entry.form, meaning: $0.entry.meaning) }),
            root: root,
            share: round.practicing ? nil : (.polyboard, shape),
            retry: round.practicing ? nil : (.polyboard, deck, { start(d) }),
            again: nil
        )
        .onAppear {
            let practicing = round.practicing
            let record = round.finish(score: title)
            if practicing { entered = false }
            guard record else { return }
            DailyLedger.shared.markPlayed(.polyboard, deck: deck, title: title, shape: shape)
            let corpus = langs.corpus
            let playedWords = words.map { w in
                PlayedWord(itemId: corpus?.items.first { $0.form(w.entry.lang) == w.entry.form }?.id ?? w.entry.meaning, lang: w.entry.lang, form: w.entry.form, gloss: w.entry.meaning, right: true)
            }
            langs.recordPlay(.polyboard, playedWords, points: score)
        }
    }
}

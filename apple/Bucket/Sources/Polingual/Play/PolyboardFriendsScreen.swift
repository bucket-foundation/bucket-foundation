import BucketKit
import SwiftUI

struct PolyboardFriendsButton: View {
    @Environment(LobbyStore.self) private var lobbies
    @State private var open = false
    @State private var live = false

    var body: some View {
        Group {
            if live {
                Button("Play with friends") { open = true }
                    .buttonStyle(.pl(.ghost, size: .md))
                    .accessibilityIdentifier("polyboardFriends")
            }
        }
        .sheet(isPresented: $open) {
            NavigationStack { PolyboardFriendsScreen() }
        }
        .task {
            guard !live else { return }
            let friends = lobbies.polyboardFriends()
            await friends.refresh()
            live = friends.live == true
        }
    }
}

extension Notification.Name {
    static let openPolyboard = Notification.Name("polingual.openPolyboard")
}

@MainActor
enum PolyboardPushInbox {
    static var pending: String?

    static func deliver(_ id: String) {
        pending = id
        NotificationCenter.default.post(name: .openPolyboard, object: id)
    }

    static func take() -> String? {
        defer { pending = nil }
        return pending
    }
}

struct PolyboardPushSheet: ViewModifier {
    @State private var matchId: String?

    func body(content: Content) -> some View {
        content
            .onReceive(NotificationCenter.default.publisher(for: .openPolyboard)) { _ in
                if let id = PolyboardPushInbox.take() { matchId = id }
            }
            .task { if let id = PolyboardPushInbox.take() { matchId = id } }
            .sheet(item: Binding(get: { matchId.map(PolyboardLink.init) }, set: { matchId = $0?.id })) { link in
                NavigationStack { PolyboardFriendsScreen(startMatch: link.id) }
            }
    }
}

struct PolyboardLink: Identifiable {
    let id: String
}

extension View {
    func polyboardPushSheet() -> some View { modifier(PolyboardPushSheet()) }
}

func polyboardProblem(_ e: BucketError) -> String {
    switch e {
    case .server(_, "unknown_word"): String(localized: "The server does not know that word in that language.")
    case .server(_, "not_your_turn"): String(localized: "Wait for your turn.")
    case .server(_, "stale_match"): String(localized: "The board changed. Try again.")
    case .server(_, "unsupported_lang"): String(localized: "Polyboard matches use languages with the Latin alphabet.")
    default: lobbyProblem(e)
    }
}

struct PolyboardFriendsScreen: View {
    var startMatch: String?
    @Environment(LobbyStore.self) private var lobbies
    @Environment(LangStore.self) private var langs
    @Environment(\.dismiss) private var dismiss
    @AppStorage("groups.displayName") private var displayName = ""
    @State private var friends: PolyboardFriends?
    @State private var code = ""
    @State private var seats = 2
    @State private var matchLangs: [String] = []
    @State private var inMatch = false

    var name: String { String(displayName.trimmingCharacters(in: .whitespacesAndNewlines).prefix(40)) }

    var body: some View {
        ScrollView {
            if let friends {
                list(friends)
            } else {
                ProgressView().tint(PL.paper).padding(PL.Space.s6)
            }
        }
        .scrollContentBackground(.hidden)
        .scrollDismissesKeyboard(.interactively)
        .plGround(.lattice, band: true)
        .lightStatusBar()
        .inlineTitle()
        .toolbar {
            ToolbarItem(placement: .principal) {
                Text("Polyboard with friends").font(PL.heading.font()).foregroundStyle(PL.paper).accessibilityAddTraits(.isHeader)
            }
            ToolbarItem(placement: .cancellationAction) {
                Button("Done") { dismiss() }.tint(PL.paper)
            }
        }
        .navigationTitle("Polyboard with friends")
        .navigationDestination(isPresented: $inMatch) {
            if let friends { PolyboardMatchScreen(friends: friends) }
        }
        .task {
            if friends == nil { friends = lobbies.polyboardFriends() }
            if let startMatch, friends?.current?.id != startMatch {
                await friends?.open(id: startMatch)
                if friends?.current?.id == startMatch { inMatch = true }
            }
            await langs.load()
            if let corpus = langs.corpus { matchLangs = PolyboardRules.matchLangs(langs.playTargets, items: corpus.items) }
            while !Task.isCancelled {
                if !inMatch { await friends?.refresh() }
                try? await Task.sleep(for: .seconds(20))
            }
        }
    }

    func list(_ f: PolyboardFriends) -> some View {
        VStack(alignment: .leading, spacing: PL.Space.s4) {
            PlayLabel(text: "You")
            PLCard {
                TextField("Name others see", text: $displayName).lobbyField().accessibilityIdentifier("polyboardName")
            }
            PlayLabel(text: "Join by code")
            PLCard {
                HStack(spacing: PL.Space.s3) {
                    TextField("6 letter code", text: $code)
                        #if os(iOS)
                        .textInputAutocapitalization(.characters)
                        #endif
                        .autocorrectionDisabled()
                        .lobbyField()
                        .accessibilityIdentifier("polyboardCode")
                    Button("Join") { Task { if await f.join(code: code, displayName: name) { code = ""; inMatch = true } } }
                        .buttonStyle(.pl(.primary, size: .md, full: false))
                        .disabled(name.isEmpty || code.count < 6 || f.busy)
                }
            }
            PlayLabel(text: "New match")
            PLCard {
                VStack(alignment: .leading, spacing: PL.Space.s3) {
                    HStack(spacing: -6) {
                        ForEach(matchLangs, id: \.self) { FlagTile(lang: $0, size: 30) }
                        Spacer(minLength: 0)
                    }
                    Picker("Players", selection: $seats) {
                        ForEach(2...PolyboardRules.maxSeats, id: \.self) { Text("\($0) players").tag($0) }
                    }
                    .pickerStyle(.segmented)
                    Button("Start a match") { Task { if await f.create(langs: matchLangs, seats: seats, displayName: name) { inMatch = true } } }
                        .buttonStyle(.pl(.primary, size: .md))
                        .disabled(name.isEmpty || matchLangs.count < PolyboardRules.minLangs || f.busy)
                        .accessibilityIdentifier("polyboardCreate")
                    if matchLangs.count < PolyboardRules.minLangs {
                        Text("Add a second language with the Latin alphabet in Learn to play.").font(PL.small.font()).foregroundStyle(PL.inkDim)
                    }
                }
            }
            PlayLabel(text: "Your matches")
            PLCard {
                VStack(alignment: .leading, spacing: PL.Space.s3) {
                    if f.matches.isEmpty { Text("No matches yet. Start one and share the code.").font(PL.body.font()).foregroundStyle(PL.inkDim) }
                    ForEach(f.matches) { m in
                        Button { f.open(m); inMatch = true } label: { row(m) }
                            .buttonStyle(GameAnswerStyle(state: .other))
                    }
                }
            }
            if let e = f.error { Text(polyboardProblem(e)).font(PL.body.font()).foregroundStyle(PL.ochre) }
        }
        .padding(PL.Space.s4)
    }

    func row(_ m: PolyboardMatch) -> some View {
        HStack {
            HStack(spacing: -6) { ForEach(m.langs, id: \.self) { FlagTile(lang: $0, size: 26) } }
            VStack(alignment: .leading) {
                Text(m.players.map(\.name).joined(separator: ", ")).font(PL.heading.font(scale: 0.75)).foregroundStyle(PL.ink).lineLimit(1)
                Text(status(m)).font(PL.small.font()).foregroundStyle(PL.inkDim)
            }
            .padding(.leading, PL.Space.s2)
            Spacer()
            if m.myTurn { Text("Your turn").font(PL.label.font()).foregroundStyle(PL.malachite) }
        }
        .padding(PL.Space.s3)
    }

    func status(_ m: PolyboardMatch) -> String {
        switch m.status {
        case .waiting: String(localized: "Waiting for players · code \(m.code)")
        case .playing: m.myTurn ? String(localized: "\(m.mine?.score ?? 0) points") : String(localized: "\(m.turnName ?? "") is playing")
        case .done: String(localized: "\(m.leader?.name ?? "") won with \(m.leader?.score ?? 0)")
        }
    }
}

struct PolyboardMatchScreen: View {
    let friends: PolyboardFriends
    @Environment(LangStore.self) private var langs
    @State private var dictionary: [String: [BoardEntry]] = [:]
    @State private var placed: [Int: String] = [:]
    @State private var rack: [String] = []
    @State private var picked: Int?
    @State private var problem: BoardProblem?
    @State private var confirmResign = false
    @State private var shownVersion = -1

    var body: some View {
        ScrollView {
            if let m = friends.current {
                content(m)
            }
        }
        .scrollContentBackground(.hidden)
        .plGround(.lattice, band: true)
        .lightStatusBar()
        .inlineTitle()
        .navigationTitle("Polyboard")
        .onChange(of: friends.current?.version, initial: true) { sync() }
        .task(id: friends.current?.langs) { await loadDictionary() }
        .task {
            while !Task.isCancelled {
                try? await Task.sleep(for: .seconds(6))
                if friends.current?.myTurn == false { await friends.poll() }
            }
        }
        .onDisappear { friends.close() }
    }

    func content(_ m: PolyboardMatch) -> some View {
        VStack(alignment: .leading, spacing: PL.Space.s3) {
            scores(m)
            GeometryReader { g in
                grid(m, side: max(24, (g.size.width - CGFloat(m.size - 1) * 2) / CGFloat(m.size)))
            }
            .aspectRatio(1, contentMode: .fit)
            if m.status == .waiting {
                waiting(m)
            } else if m.status == .playing {
                tray
                controls(m)
            }
            status(m)
        }
        .padding(PL.Space.s4)
    }

    func scores(_ m: PolyboardMatch) -> some View {
        VStack(alignment: .leading, spacing: PL.Space.s2) {
            HStack(spacing: PL.Space.s2) {
                ForEach(m.langs, id: \.self) { PlayFlag(lang: $0, size: 22).opacity(m.usedLangs.contains($0) ? 0.45 : 1) }
                Spacer(minLength: 0)
                Text("\(m.bagCount) in bag").font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.85))
            }
            HStack(spacing: PL.Space.s3) {
                ForEach(m.players) { p in
                    VStack(spacing: 0) {
                        Text(p.name).font(PL.small.font()).lineLimit(1)
                        Text("\(p.score)").font(PL.heading.font(scale: 0.8)).monospacedDigit()
                    }
                    .foregroundStyle(PL.paper.opacity(p.resigned ? 0.4 : 1))
                    .padding(.horizontal, PL.Space.s2)
                    .padding(.vertical, 4)
                    .background(p.id == m.turn ? PL.tyrian : .clear, in: .rect(cornerRadius: PL.Radius.sm))
                }
            }
        }
    }

    func grid(_ m: PolyboardMatch, side: CGFloat) -> some View {
        VStack(spacing: 2) {
            ForEach(0..<m.size, id: \.self) { r in
                HStack(spacing: 2) {
                    ForEach(0..<m.size, id: \.self) { c in square(m, r * m.size + c, side: side) }
                }
            }
        }
    }

    func square(_ m: PolyboardMatch, _ cell: Int, side: CGFloat) -> some View {
        let letter = m.board[cell] ?? placed[cell]
        let pending = placed[cell] != nil
        let fresh = m.moves.last?.cells.contains(cell) == true
        return Button { tap(m, cell) } label: {
            ZStack {
                RoundedRectangle(cornerRadius: 3).fill(letter == nil ? premiumColor(cell, m.size) : pending ? PL.ochre : fresh ? PL.maya : PL.card)
                if let letter {
                    Text(letter.uppercased()).font(.system(size: side * 0.55, weight: .bold, design: .rounded)).foregroundStyle(pending ? PL.paper : PL.ink)
                } else if cell == Polyboard.center(size: m.size) {
                    Image(systemName: "star.fill").font(.system(size: side * 0.4)).foregroundStyle(PL.paper.opacity(0.6))
                }
            }
            .frame(width: side, height: side)
            .contentShape(.rect)
        }
        .buttonStyle(.plain)
        .allowsHitTesting(m.board[cell] == nil && m.myTurn)
        .accessibilityLabel(letter.map { $0.uppercased() } ?? String(localized: "Empty"))
        .accessibilityIdentifier("match-\(cell)")
    }

    func premiumColor(_ cell: Int, _ size: Int) -> Color {
        switch Polyboard.premium(cell, size: size) {
        case .tripleWord: PL.vermilion
        case .doubleWord: PL.tyrian
        case .tripleLetter: PL.lapis
        case .doubleLetter: PL.maya
        case .none: PL.paper.opacity(0.14)
        }
    }

    var tray: some View {
        HStack(spacing: 4) {
            ForEach(Array(rack.enumerated()), id: \.offset) { i, letter in
                Button { picked = picked == i ? nil : i } label: {
                    ZStack(alignment: .bottomTrailing) {
                        Text(letter.uppercased()).font(.system(size: 24, weight: .bold, design: .rounded)).foregroundStyle(PL.ink).frame(maxWidth: .infinity, maxHeight: .infinity)
                        Text("\(Polyboard.value(letter))").font(.system(size: 10, weight: .semibold)).foregroundStyle(PL.ink.opacity(0.75)).padding(3)
                    }
                    .frame(width: 44, height: 44)
                    .background(picked == i ? PL.ochre : PL.card, in: .rect(cornerRadius: PL.Radius.sm))
                }
                .buttonStyle(.plain)
                .accessibilityLabel(letter.uppercased())
                .accessibilityAddTraits(picked == i ? .isSelected : [])
                .accessibilityIdentifier("matchRack-\(i)")
            }
        }
    }

    func controls(_ m: PolyboardMatch) -> some View {
        HStack(spacing: PL.Space.s2) {
            Button("Play word") { submit(m) }
                .buttonStyle(.pl(.primary, size: .md))
                .disabled(!m.myTurn || placed.isEmpty || friends.busy)
                .accessibilityIdentifier("matchPlay")
            if placed.isEmpty {
                Button("Swap") { Task { await friends.swap([]) } }
                    .buttonStyle(.pl(.ghost, size: .md, full: false))
                    .disabled(!m.myTurn || m.bagCount < rack.count || friends.busy)
                Button("Pass") { Task { await friends.pass() } }
                    .buttonStyle(.pl(.ghost, size: .md, full: false))
                    .disabled(!m.myTurn || friends.busy)
            } else {
                Button("Clear") { clear() }.buttonStyle(.pl(.ghost, size: .md, full: false))
            }
            Button("Resign") { confirmResign = true }
                .buttonStyle(.pl(.quiet, size: .md, full: false))
                .confirmationDialog("Resign this match?", isPresented: $confirmResign, titleVisibility: .visible) {
                    Button("Resign", role: .destructive) { Task { await friends.resign() } }
                    Button("Keep playing", role: .cancel) {}
                }
        }
    }

    func waiting(_ m: PolyboardMatch) -> some View {
        VStack(alignment: .leading, spacing: PL.Space.s2) {
            Text("Share code \(m.code) with friends. The match starts when \(m.seats) players join.").font(PL.body.font()).foregroundStyle(PL.paper)
            ShareLink(item: String(localized: "Play Polyboard with me in Polingual. Code \(m.code)")) { Text("Share code") }
                .buttonStyle(.pl(.primary, size: .md))
            if m.players.count >= 2 && m.players.first?.id == m.me {
                Button("Start with \(m.players.count) players") { Task { await friends.start() } }
                    .buttonStyle(.pl(.ghost, size: .md))
            }
        }
    }

    @ViewBuilder
    func status(_ m: PolyboardMatch) -> some View {
        if let problem {
            Text(LocalizedStringKey(message(problem))).font(PL.small.font()).foregroundStyle(PL.paper).accessibilityIdentifier("matchProblem")
        } else if let e = friends.error {
            Text(polyboardProblem(e)).font(PL.small.font()).foregroundStyle(PL.ochre)
        } else if m.status == .done {
            Text("\(m.leader?.name ?? "") won with \(m.leader?.score ?? 0) points.").font(PL.heading.font(scale: 0.8)).foregroundStyle(PL.paper)
        } else if let last = m.moves.last, let word = last.words.first {
            HStack(spacing: PL.Space.s2) {
                PlayFlag(lang: word.lang, size: 20)
                Text(entryLine(word)).font(PL.body.font()).foregroundStyle(PL.paper).lineLimit(1).minimumScaleFactor(0.7)
                if word.fresh { PLBadge(String(localized: "New language ×2")) }
            }
        } else if m.status == .playing && !m.myTurn {
            Text("\(m.turnName ?? "") is playing. You get a notification on your turn.").font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.85))
        } else {
            Text("Spell a word in any of the match languages. The first word must cover the star. A language you have not used yet scores double.")
                .font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.85)).fixedSize(horizontal: false, vertical: true)
        }
    }

    func entryLine(_ w: PolyboardPlayedWord) -> String {
        let entry = dictionary[w.word]?.first { $0.lang == w.lang }
        return entry.map { "\($0.form) · \($0.meaning)" } ?? w.word
    }

    func message(_ p: BoardProblem) -> String {
        switch p {
        case .empty: String(localized: "Place a tile first.")
        case .taken: String(localized: "That square is taken.")
        case .line: String(localized: "Keep your tiles in one row or one column.")
        case .gap: String(localized: "Your tiles need to join into one word.")
        case .alone: String(localized: "Touch a word already on the board.")
        case .center: String(localized: "The first word must cover the star.")
        case .unknown: String(localized: "Not a word in the match languages yet.")
        }
    }

    func tap(_ m: PolyboardMatch, _ cell: Int) {
        problem = nil
        if let letter = placed.removeValue(forKey: cell) {
            rack.append(letter)
            return
        }
        guard m.board[cell] == nil, let i = picked, rack.indices.contains(i) else { return }
        placed[cell] = rack.remove(at: i)
        picked = rack.isEmpty ? nil : min(i, rack.count - 1)
    }

    func clear() {
        rack += placed.keys.sorted().compactMap { placed[$0] }
        placed = [:]
        problem = nil
    }

    func submit(_ m: PolyboardMatch) {
        switch Polyboard.check(m.board, placed: placed, dictionary: dictionary, used: m.usedLangs, size: m.size) {
        case .bad(let p):
            problem = p
        case .ok(let move):
            let tiles = placed
            Task {
                if await friends.play(tiles, move: move), let main = move.words.first {
                    LangVoice.shared.speak(main.entry.form, main.entry.lang)
                }
            }
        }
    }

    func sync() {
        guard let m = friends.current, m.version != shownVersion else { return }
        shownVersion = m.version
        placed = [:]
        rack = m.rack
        picked = rack.isEmpty ? nil : 0
        problem = nil
    }

    func loadDictionary() async {
        await langs.load()
        guard let m = friends.current, let corpus = langs.corpus else { return }
        let items = corpus.items, matchLangs = m.langs, root = langs.deckRoot(corpus), size = m.size
        dictionary = await Task.detached(priority: .userInitiated) {
            let base = Polyboard.dictionary(items, langs: matchLangs, root: root, longest: size)
            return Polyboard.extend(base, lexicons: matchLangs.compactMap { TranslateCard.lexicons.lexicon($0) }, longest: size)
        }.value
    }
}

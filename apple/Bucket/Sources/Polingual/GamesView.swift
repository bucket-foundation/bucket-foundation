import BucketKit
import SwiftUI

enum GameKind: String, CaseIterable, Identifiable, Hashable {
    case daily, mini, wordGroups, same, match, voice, flags, letters
    case polyword, flagTiles, babel, shift, snake, atlas, forehead, ispy, duel, tiles, polyboard

    var id: String { rawValue }

    var title: String {
        switch self {
        case .daily: String(localized: "Daily Set")
        case .mini: String(localized: "Mini")
        case .wordGroups: String(localized: "Word Groups")
        case .same: String(localized: "Same Word")
        case .match: String(localized: "Speed Match")
        case .voice: String(localized: "Which Voice")
        case .flags: String(localized: "Flags")
        case .letters: String(localized: "Letter Sprint")
        case .polyword: String(localized: "Polyword")
        case .flagTiles: String(localized: "Flag Tiles")
        case .babel: String(localized: "Babel Match")
        case .shift: String(localized: "Shift")
        case .snake: String(localized: "Word Snake")
        case .atlas: String(localized: "Voice Atlas")
        case .forehead: String(localized: "Forehead")
        case .ispy: String(localized: "I Spy")
        case .duel: String(localized: "Flag Duel")
        case .tiles: String(localized: "Tiles")
        case .polyboard: String(localized: "Polyboard")
        }
    }

    static let featured: [GameKind] = [.daily, .polyboard, .polyword, .wordGroups, .match, .forehead]

    var featured: Bool { Self.featured.contains(self) }

    var oncePerDay: Bool {
        switch self {
        case .daily, .mini, .wordGroups, .polyword, .flagTiles, .shift, .atlas, .polyboard: true
        case .same, .match, .voice, .flags, .letters, .babel, .snake, .forehead, .ispy, .duel, .tiles: false
        }
    }

    var dailySeeded: Bool {
        switch self {
        case .daily, .mini, .wordGroups, .voice, .letters, .polyword, .flagTiles, .shift, .atlas, .polyboard: true
        case .same, .match, .flags, .babel, .snake, .forehead, .ispy, .duel, .tiles: false
        }
    }

    var detail: String {
        switch self {
        case .daily: String(localized: "Six words. The same six for everyone on your languages today.")
        case .mini: String(localized: "A small crossword in your language. New every day.")
        case .wordGroups: String(localized: "Sort sixteen of your words into four groups. New every day.")
        case .same: String(localized: "One meaning across your languages.")
        case .match: String(localized: "Pair words against a 60 second clock.")
        case .voice: String(localized: "Listen, then pick the flag.")
        case .flags: String(localized: "Read a word, then pick its flag.")
        case .letters: String(localized: "Hear a sound, then find its letter.")
        case .polyword: String(localized: "One word a day. Every miss shows its meaning in another language.")
        case .flagTiles: String(localized: "Solo daily run. A word falls; tap the flag of its language.")
        case .babel: String(localized: "Match-3 with words. Three that mean the same thing clear.")
        case .shift: String(localized: "Daily letter board. Slide columns to spell words in two languages.")
        case .snake: String(localized: "Arena with bot snakes. Eat words in your language, dodge the decoys.")
        case .atlas: String(localized: "Five words a day. Hear one, pin where its language is spoken.")
        case .forehead: String(localized: "Party mode on one phone. Friends give clues, you tilt to score.")
        case .ispy: String(localized: "Spot the thing, say it in the language of the round.")
        case .duel: String(localized: "Ten rounds. Name the language, then the meaning.")
        case .tiles: String(localized: "Words fall. Tap every one that means the word on top.")
        case .polyboard: String(localized: "Daily letter board. Build crossing words in all your languages. A new language scores double.")
        }
    }

    var symbol: String { art.map { "art:\($0.rawValue)" } ?? legacySymbol }

    var legacySymbol: String {
        switch self {
        case .daily: "calendar"
        case .mini: "square.grid.3x3.fill"
        case .wordGroups: "square.grid.4x3.fill"
        case .same: "square.stack.3d.up.fill"
        case .match: "bolt.fill"
        case .voice: "waveform"
        case .flags: "flag.fill"
        case .letters: "character"
        default: "gamecontroller.fill"
        }
    }

    var art: PLArt? {
        switch self {
        case .polyword: .streakFlame
        case .flagTiles: .kente
        case .babel: .blocks
        case .shift: .tornLabel
        case .snake: .brush
        case .atlas: .azulejo
        case .forehead: .ticket
        case .ispy: .star
        case .duel: .seal
        case .tiles: .azulejoGrid
        case .polyboard: .girih
        case .daily: .skSeal
        case .mini: .skAzulejo
        case .wordGroups: .skGirih
        case .same: .skKente
        case .match: .skPaisley
        case .voice: .objectBird
        case .flags: .bunting
        case .letters: .skMudcloth
        }
    }

    var color: Color {
        switch self {
        case .daily, .voice, .wordGroups, .tiles: PL.lapis
        case .same, .letters, .mini, .polyboard, .match: PL.vermilion
        case .flags, .polyword, .babel, .forehead: PL.malachite
        case .flagTiles, .snake, .duel: PL.vermilion
        case .shift, .atlas, .ispy: PL.lapis
        }
    }

    var lip: Color {
        switch self {
        case .daily, .voice, .wordGroups, .tiles: PL.lapisDeep
        case .same, .letters, .mini, .polyboard, .match: PL.vermilionDeep
        case .flags, .polyword, .babel, .forehead: PL.malachiteDeep
        case .flagTiles, .snake, .duel: PL.vermilionDeep
        case .shift, .atlas, .ispy: PL.lapisDeep
        }
    }

    @MainActor var screen: some View { DailyLimitGate(kind: self) { board } }

    @MainActor @ViewBuilder var board: some View {
        switch self {
        case .daily, .same, .voice, .flags: QuizGame(kind: self).fullHeightSession()
        case .match: SpeedMatchGame().fullHeightSession()
        case .letters: LetterSprintGame().fullHeightSession()
        case .mini: MiniGame().fullHeightSession()
        case .wordGroups: WordGroupsGame().fullHeightSession()
        case .polyword: PolywordGame()
        case .flagTiles: FlagTilesGame()
        case .babel: BabelGame()
        case .shift: ShiftGame()
        case .snake: SnakeGame()
        case .atlas: AtlasGame()
        case .forehead: ForeheadGame()
        case .ispy: ISpyGame()
        case .duel: DuelGame()
        case .tiles: TilesGame()
        case .polyboard: PolyboardGame()
        }
    }
}

struct TileRow: View {
    let symbol: String
    let title: String
    let detail: String
    var color = PL.lapis

    var body: some View {
        HStack(spacing: 14) {
            SymbolArt(name: symbol, size: 26)
                .font(PL.icon(22))
                .foregroundStyle(PL.paper)
                .frame(width: 48, height: 48)
                .background(color, in: .rect(cornerRadius: PL.Radius.md))
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(PL.heading.font(scale: 0.75)).foregroundStyle(PL.ink)
                Text(detail).font(PL.small.font()).foregroundStyle(PL.inkDim)
            }
        }
        .padding(.vertical, 4)
        .frame(maxWidth: .infinity, alignment: .leading)
        .contentShape(.rect)
    }
}

@MainActor
enum GameWordCache {
    static var key = ""
    static var words: [GameWord] = []
}

extension LangStore {
    var gameWords: [GameWord] {
        guard let corpus else { return [] }
        let key = gameSystems.map { "\($0.id):\($0.targets.joined(separator: ","))" }.joined(separator: "|") + "#" + String(states.values.reduce(0) { $0 + $1.cards.count }) + "#" + String(corpus.items.count)
        if key == GameWordCache.key { return GameWordCache.words }
        let words = freshGameWords(corpus)
        GameWordCache.key = key
        GameWordCache.words = words
        return words
    }

    var gameSystems: [LangSystem] { LobbyRace.system.map { [$0] } ?? systems }

    func freshGameWords(_ corpus: LangCorpus) -> [GameWord] {
        if let race = LobbyRace.system { return LobbyRacePool.words(race, corpus: corpus) }
        let learned = GameWords.learned(systems, states: states, corpus: corpus, now: Date().timeIntervalSince1970 * 1000)
        if learned.count >= 8 { return learned }
        let have = Set(learned.map(\.id))
        return learned + GameWords.starter(systems, corpus: corpus).filter { !have.contains($0.id) }
    }

    var gameLangs: [String] {
        var seen = Set<String>()
        return gameSystems.flatMap(\.targets).filter { seen.insert($0).inserted }
    }

    var dailySystem: LangSystem? { gameSystems.first }
    var sameWordSystem: LangSystem? { gameSystems.first { $0.targets.count >= 2 } }

    var gameStreak: Int {
        let now = Date().timeIntervalSince1970 * 1000
        return Int(combinedStreak(systems.map { state($0.id) }, inputDays: streakInputDays, now: now).days)
    }

    var hasLetterGame: Bool {
        var rng = SeededRandom(seed: 1)
        return GameLetters.deal(systems, states: states, now: 0, count: 4, using: &rng).count >= 4
    }

    @discardableResult
    func recordGame(_ kind: GameKind, played: [GameWord], hits: Int, points: Int?, missed: [GameWord], pattern: String? = nil, earned: Bool = true) -> Bool {
        let before = gameBest(kind.rawValue)
        GameTally.finished += 1
        LobbyRace.finished(kind, score: LobbyRules.raceScore(points: points, hits: hits))
        DailyLedger.shared.charge(cards: played.count)
        let race = LobbyRace.system
        let touched = race.map { LiveGames.credited(systems, root: $0.root, targets: $0.targets) } ?? (kind == .daily ? [dailySystem].compactMap { $0 } : systems.filter { s in played.contains { $0.root == s.root && s.targets.contains($0.lang) } })
        for s in touched {
            let mine = missed.filter { $0.root == s.root && s.targets.contains($0.lang) }
            let carded = mine.filter { state(s.id).cards.started($0.id) }
            finishGame(s.id, LiveGames.result(kind.rawValue, points: points, hits: hits, missed: carded.map(\.id), pattern: pattern, race: race != nil, countsForGroup: s.id == touched.first?.id))
            for w in mine where !carded.contains(w) && !w.itemId.hasPrefix("abc:") { WantedWords.add(w.itemId, to: s.id) }
        }
        Beta.shared.studyEnded("game:\(kind.rawValue)", graded: hits + missed.count, correct: hits)
        if earned { TodayPlanStore.shared.finish(TodayItem.game(kind).id) }
        guard let points, let before else { return false }
        return points > before
    }

    func recordRun(_ id: String, _ kind: GameKind, played: [GameWord], hits: Int, points: Int?, missed: [GameWord], pattern: String? = nil, earned: Bool = true, runs: CreditedRunStore = .shared) -> GameOutcome? {
        guard runs.claim(id) else { return nil }
        let before = gameDayCredit()
        let best = recordGame(kind, played: played, hits: hits, points: points, missed: missed, pattern: pattern, earned: earned)
        return GameOutcome(best: best, credit: .between(before: before, after: gameDayCredit(), hits: hits))
    }
}

extension LangStore {
    func gameLine(bestRun: Int) -> String {
        gameStreak > 0 ? dayStreak(gameStreak) : String(localized: "\(bestRun) in a row")
    }
}

struct GameOutcome: Equatable {
    let best: Bool
    let credit: GameCredit
}

@MainActor
final class CreditedRunStore {
    static let shared = CreditedRunStore()
    static let key = "polingual.creditedRuns"
    private let defaults: UserDefaults

    init(defaults: UserDefaults = .standard) { self.defaults = defaults }

    func claim(_ id: String) -> Bool {
        var runs = CreditedRuns(defaults.stringArray(forKey: Self.key) ?? [])
        guard runs.claim(id) else { return false }
        defaults.set(runs.ids, forKey: Self.key)
        return true
    }
}

@MainActor
enum GameTally {
    static var finished = 0
}

struct GamesView: View {
    @Environment(LangStore.self) private var langs
    var embedded = false
    @State private var open: GameKind?
    @State private var finishedAtOpen = 0

    var body: some View {
        if embedded {
            page
        } else {
            NavigationStack { page }
        }
    }

    var page: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: PL.Space.s4) {
                PLScreenTop(title: "Games", subtitle: SeasonClock.festive ? SeasonClock.greeting : "Free to play, every day", stickers: Stickers.games, onDark: true)
                    .holidayDecor(SeasonClock.festive, snow: PL.paper)
                GamesBoard(onDark: true, startsSet: true) { open = $0 }
            }
            .padding(.horizontal, PL.Space.s4)
            .padding(.bottom, PL.Space.s4)
        }
        .scrollContentBackground(.hidden)
        .plGround(.lattice, band: true)
        .navigationTitle("Games")
        .plChrome()
        .navigationDestination(item: $open) { $0.screen.modifier(ResultBannerSlot()) }
        .modifier(StagedLobbyHook())
        .onChange(of: open) { old, new in
            if new != nil { finishedAtOpen = GameTally.finished }
            if old != nil, new == nil { LobbyAds.shared.left(.gamesHub, finishedGame: GameTally.finished > finishedAtOpen) }
        }
        .task {
            await langs.load()
            #if DEBUG
            let args = ProcessInfo.processInfo.arguments
            if let i = args.firstIndex(of: "-openGame"), i + 1 < args.count { open = GameKind(rawValue: args[i + 1]) }
            #endif
        }
    }
}

struct GamesBoard: View {
    @Environment(LangStore.self) private var langs
    @Environment(GroupStore.self) private var groups
    var onDark = false
    var startsSet = false
    let open: (GameKind) -> Void
    @AppStorage("games.archiveOpen") private var archive = false

    var body: some View {
        VStack(spacing: 16) {
            if langs.systems.isEmpty && (langs.status == .idle || langs.status == .loading) {
                ProgressView().frame(maxWidth: .infinity).padding(.top, 60)
            } else if langs.systems.isEmpty && startsSet {
                GamesSetStart(onDark: onDark)
            } else if langs.systems.isEmpty {
                Text("Start a language set in Learn. The games use the words you study.")
                    .foregroundStyle(onDark ? PL.paper.opacity(0.85) : PL.inkDim)
                    .padding(.top, 60)
            } else {
                DailyHero(open: { open(.daily) })
                LobbiesTile()
                LiveNowRow()
                ForEach(groups.groups.compactMap { GroupQuest($0) }, id: \.group.id) { QuestCard(quest: $0) }
                grid(GameKind.featured.filter { $0 != .daily })
                let more = GameKind.allCases.filter { !$0.featured && shown($0) }
                if !more.isEmpty {
                    DisclosureGroup(isExpanded: $archive) {
                        grid(more)
                    } label: {
                        Text("More games").font(PL.heading.font(scale: 0.75)).foregroundStyle(onDark ? PL.paper : PL.ink)
                            .accessibilityIdentifier("games.archive")
                    }
                    .tint(onDark ? PL.paper : PL.ink)
                }
                Text("\(langs.gameWords.count) words from your reviews. A finished game keeps your streak. Misses come back in study.")
                    .font(PL.small.font())
                    .foregroundStyle(onDark ? PL.paper.opacity(0.85) : PL.inkDim)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
        .task { await groups.load() }
    }

    func grid(_ kinds: [GameKind]) -> some View {
        LazyVGrid(columns: [GridItem(.adaptive(minimum: 150), spacing: 14)], spacing: 14) {
            ForEach(kinds.filter(shown)) { kind in
                VStack(spacing: 6) {
                    GameTile(kind: kind, enabled: available(kind), open: { open(kind) })
                    if available(kind) { PlayLiveLink(kind: kind) }
                }
            }
        }
    }

    func shown(_ kind: GameKind) -> Bool { available(kind) || kind == .same }

    func available(_ kind: GameKind) -> Bool {
        switch kind {
        case .mini: langs.miniPuzzle != nil
        case .wordGroups: langs.wordGroupsPuzzle != nil
        case .same: langs.sameWordSystem != nil
        case .letters: langs.hasLetterGame
        default: true
        }
    }
}

struct GameLip: ViewModifier {
    let face: Color
    let lip: Color
    var radius: CGFloat = 18

    func body(content: Content) -> some View {
        content
            .environment(\.colorScheme, .light)
            .background(face, in: .rect(cornerRadius: radius))
            .background(lip, in: .rect(cornerRadius: radius).offset(y: 5))
            .padding(.bottom, 5)
    }
}

let learnColumns = [GridItem(.adaptive(minimum: 150), spacing: 14)]

struct LearnTile<Mark: View>: View {
    let title: String
    let detail: String
    let face: Color
    var lip: Color?
    var item: TodayItem?
    let open: () -> Void
    @ViewBuilder let mark: () -> Mark

    var body: some View {
        Button(action: open) {
            VStack(alignment: .leading, spacing: 6) {
                mark().frame(height: 34)
                Text(title).font(PL.wordFont(19)).foregroundStyle(PL.paper).lineLimit(1).minimumScaleFactor(0.7)
                Text(detail).font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.85))
                    .lineLimit(2, reservesSpace: true)
                    .multilineTextAlignment(.leading)
            }
            .padding(14)
            .frame(maxWidth: .infinity, alignment: .leading)
            .modifier(GameLip(face: face, lip: lip ?? face.mix(with: .black, by: 0.3)))
        }
        .buttonStyle(.plain)
        .overlay(alignment: .topTrailing) {
            if let item { AddToToday(item: item, look: .icon, color: PL.paper).padding(8) }
        }
    }
}

struct LearnSymbol: View {
    let name: String

    var body: some View {
        Image(systemName: name).font(PL.icon(26)).foregroundStyle(PL.paper)
    }
}

struct VoiceTile: View {
    let open: () -> Void

    var body: some View {
        Button(action: open) {
            HStack(spacing: 16) {
                PLGlyphView(.mic, size: 34).foregroundStyle(PL.vermilion)
                    .frame(width: 68, height: 68).background(PL.paper, in: .circle)
                VStack(alignment: .leading, spacing: 3) {
                    Text("Translate").font(PL.wordFont(24)).foregroundStyle(PL.paper)
                    Text("Tap and speak").font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.9))
                }
                Spacer(minLength: 0)
            }
            .padding(14)
            .modifier(GameLip(face: PL.vermilion, lip: PL.vermilionDeep))
        }
        .buttonStyle(.plain)
        .accessibilityIdentifier("voiceTile")
    }
}

struct TranslateScreen: View {
    @Environment(LangStore.self) private var langs

    var body: some View {
        List {
            PLScreenTop(title: "Translate", subtitle: "Any word, every language you study", stickers: Stickers.translate).plListTop()
            if langs.status == .ready && langs.systems.isEmpty {
                Section {
                    HStack(spacing: 12) {
                        PLArtView(.tornLabel).frame(width: 64)
                        Text("Start a language set in Learn to translate between your languages.")
                            .font(PL.body.font())
                            .foregroundStyle(PL.inkDim)
                    }
                }
                .listRowBackground(PL.card)
            } else if langs.corpus == nil {
                Section { ProgressView().frame(maxWidth: .infinity) }.listRowBackground(Color.clear)
            } else {
                Section { TranslateCard() }
                    .listRowBackground(PL.card)
            }
        }
        .task { await langs.load() }
        .paper()
        .navigationTitle("Translate")
        .plChrome()
        .environment(\.colorScheme, .light)
    }
}

struct DailyHero: View {
    @Environment(LangStore.self) private var langs
    let open: () -> Void

    var body: some View {
        let system = langs.dailySystem
        let played = system.flatMap { langs.gameDaily($0.id) }
        Button(action: open) {
            VStack(alignment: .leading, spacing: 12) {
                HStack(spacing: -8) {
                    ForEach(system?.targets.prefix(6) ?? [], id: \.self) { FlagTile(lang: $0, size: 44) }
                    Spacer(minLength: 0)
                }
                Text(GameKind.daily.title).font(PL.wordFont(30)).foregroundStyle(PL.paper)
                if let played {
                    GamePips(total: GameRounds.dailyLength, results: played.map { $0 == "1" })
                    Text("\(played.filter { $0 == "1" }.count) of \(GameRounds.dailyLength) today. See your result.")
                        .font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.85))
                } else {
                    Text(GameKind.daily.detail).font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.85))
                        .fixedSize(horizontal: false, vertical: true)
                    Text("Play today's set")
                        .font(PL.heading.font(scale: 17.0 / 24))
                        .foregroundStyle(PL.lapis)
                        .padding(.horizontal, 18).padding(.vertical, 10)
                        .background(PL.paper, in: .capsule)
                }
            }
            .padding(18)
            .frame(maxWidth: .infinity, alignment: .leading)
            .modifier(GameLip(face: GameKind.daily.color, lip: GameKind.daily.lip))
        }
        .buttonStyle(.plain)
        .overlay(alignment: .topTrailing) {
            AddToToday(item: .game(.daily), look: .icon, color: PL.paper).padding(10)
        }
    }
}

struct GameTile: View {
    @Environment(LangStore.self) private var langs
    let kind: GameKind
    let enabled: Bool
    let open: () -> Void

    var body: some View {
        Button(action: open) {
            VStack(alignment: .leading, spacing: 6) {
                Group {
                    if let art = kind.art {
                        PLArtView(art, shadow: true).frame(width: 44, height: 34)
                    } else {
                        Image(systemName: kind.symbol)
                            .font(PL.icon(26))
                            .foregroundStyle(PL.paper)
                    }
                }
                .frame(height: 34)
                Text(kind.title).font(PL.wordFont(19)).foregroundStyle(PL.paper).lineLimit(1).minimumScaleFactor(0.7)
                Text(enabled ? kind.detail : String(localized: "Add a second language to play."))
                    .font(PL.small.font()).foregroundStyle(PL.paper.opacity(0.85))
                    .lineLimit(3, reservesSpace: true)
                    .multilineTextAlignment(.leading)
                Text(langs.gameBest(kind.rawValue).flatMap { $0 > 0 ? String(localized: "Best \($0)") : nil } ?? " ")
                    .font(PL.label.font()).monospacedDigit().foregroundStyle(PL.paper)
            }
            .padding(14)
            .frame(maxWidth: .infinity, alignment: .leading)
            .modifier(GameLip(face: kind.color, lip: kind.lip))
            .opacity(enabled ? 1 : 0.55)
        }
        .buttonStyle(.plain)
        .disabled(!enabled)
        .accessibilityIdentifier("lobby-\(kind.rawValue)")
        .overlay(alignment: .topTrailing) {
            AddToToday(item: .game(kind), look: .icon, color: PL.paper).padding(8)
        }
    }
}

struct QuestCard: View {
    @Environment(GroupStore.self) private var groups
    let quest: GroupQuest
    @State private var sent: Set<String> = []

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(spacing: 8) {
                Image(systemName: quest.complete ? "checkmark.seal.fill" : "person.2.fill").foregroundStyle(quest.complete ? PL.malachite : PL.vermilion)
                Text("\(quest.group.name) quest").font(PL.heading.font(scale: 0.75)).foregroundStyle(PL.ink)
                Spacer(minLength: 0)
                Text("\(quest.shownDone) of \(quest.target)").font(PL.small.font()).monospacedDigit().foregroundStyle(PL.ink)
            }
            ProgressView(value: quest.progress).tint(quest.complete ? PL.malachite : PL.vermilion)
            Text(quest.complete ? String(localized: "Quest done. New one Monday.") : String(localized: "Words this week. \(quest.active.count) of \(quest.group.members.count) playing."))
                .font(PL.small.font()).foregroundStyle(PL.inkDim)
            if !quest.complete {
                ForEach(quest.nudgeable.prefix(3)) { m in
                    HStack {
                        Text(m.name).font(PL.small.font()).foregroundStyle(PL.ink).lineLimit(1)
                        Spacer(minLength: 8)
                        Button(sent.contains(m.userId) ? String(localized: "Nudged") : String(localized: "Nudge")) { nudge(m) }
                            .buttonStyle(PLOption(align: .center, compact: true))
                            .disabled(sent.contains(m.userId))
                    }
                }
            }
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .modifier(GameLip(face: PL.card, lip: PL.paper3))
    }

    func nudge(_ m: GroupMember) {
        sent.insert(m.userId)
        Task {
            _ = try? await groups.cheer(m, in: quest.group.id)
        }
    }
}

struct GamePips: View {
    let total: Int
    let results: [Bool]
    var empty: Color = PL.paper.opacity(0.3)

    var body: some View {
        HStack(spacing: 6) {
            ForEach(0..<total, id: \.self) { i in
                RoundedRectangle(cornerRadius: PL.Radius.xs)
                    .fill(i < results.count ? (results[i] ? PL.malachite : PL.vermilion) : empty)
                    .overlay { RoundedRectangle(cornerRadius: PL.Radius.xs).strokeBorder(.white.opacity(i < results.count ? 0.4 : 0), lineWidth: 1) }
                    .frame(height: 12)
            }
        }
        .accessibilityElement()
        .accessibilityLabel(Text("\(results.filter { $0 }.count) of \(total)"))
    }
}

struct GameWaiting: View {
    @Environment(LangStore.self) private var langs
    var message = String(localized: "Study a few words in Learn first.")

    var body: some View {
        Group {
            if langs.status == .ready || langs.status == .error {
                Text(message).foregroundStyle(PL.inkDim).multilineTextAlignment(.center)
            } else {
                ProgressView()
            }
        }
        .padding(.top, 60)
        .padding(.horizontal)
        .frame(maxWidth: .infinity)
    }
}

#if DEBUG
let gameEndForced = ProcessInfo.processInfo.arguments.contains("-endGame")
#else
let gameEndForced = false
#endif

func dayStreak(_ days: Int) -> String {
    days == 1 ? String(localized: "1 day streak") : String(localized: "\(days) day streak")
}

extension LangStore {
    func gameScore(_ source: String, right: Int, total: Int) -> ShareObject {
        .score(ShareScore(source: source, right: right, total: total, langs: gameLangs, root: gameSystems.first?.root ?? "en", streak: langStreak(self)))
    }
}

extension LangStore {
    func shareText(_ kind: GameKind, _ shape: GameShare.Shape) -> String {
        let seeded = kind.dailySeeded && (kind != .voice || dailySystem != nil)
        return GameShare(
            title: "\(Feedback.appName) \(kind.title)",
            dayKey: seeded ? dayKey(Date().timeIntervalSince1970 * 1000) : nil,
            shape: shape,
            streak: gameStreak,
            link: Feedback.isPolingual ? "https://polingual.com/play" : "https://bucket.foundation"
        ).text
    }
}

struct GameShareLog: ViewModifier {
    let kind: GameKind
    let form: String

    func body(content: Content) -> some View {
        content.simultaneousGesture(TapGesture().onEnded {
            Beta.shared.log("game_share", ["game": .string(kind.rawValue), "form": .string(form)])
        })
    }
}

struct GameShareButton<S: ButtonStyle>: View {
    let kind: GameKind
    let text: String
    let style: S

    var body: some View {
        ShareLink(item: text, preview: SharePreview(kind.title)) {
            Label("Share your result", systemImage: "square.and.arrow.up").frame(maxWidth: .infinity)
        }
        .buttonStyle(style)
        .modifier(GameShareLog(kind: kind, form: "text"))
        .accessibilityIdentifier("game-share")
    }
}

struct SymbolArt: View {
    let name: String
    var size: CGFloat = 20

    var body: some View {
        if name.hasPrefix("art:"), let art = PLArt(rawValue: String(name.dropFirst(4))) {
            PLArtView(art).frame(width: size * 1.3, height: size)
        } else {
            Image(systemName: name).font(PL.icon(size))
        }
    }
}

struct GamesSetStart: View {
    @Environment(LangStore.self) private var store
    var onDark = false
    @State private var root = InterfaceLanguage.deviceRoot
    @State private var speaking = false
    @State private var creating = false
    @State private var failure: SystemError?

    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            Eyebrow(text: "Start a set").environment(\.plOnDark, onDark)
            Text("Pick the languages your games use.")
                .font(PL.title.font(scale: 0.8))
                .foregroundStyle(onDark ? PL.paper : PL.ink)
                .fixedSize(horizontal: false, vertical: true)
            Button {
                speaking = true
            } label: {
                LabeledContent("Languages I speak") {
                    Text(KnownPrompt.summary(store.known, device: InterfaceLanguage.deviceRoot, name: langName))
                        .foregroundStyle(PL.inkDim)
                }
                .foregroundStyle(PL.ink)
                .padding(.horizontal, 14)
                .frame(minHeight: 48)
                .background(PL.card, in: .rect(cornerRadius: PL.Radius.lg))
            }
            .tint(PL.ink)
            .accessibilityIdentifier("games.speak")
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 150), spacing: 10)], spacing: 10) {
                ForEach(GamesSetStart.presets(root: root), id: \.name) { p in
                    PresetCard(name: p.name, langs: p.targets) { create(p.targets) }
                        .disabled(creating)
                }
            }
            if let failure {
                Text(LocalizedStringKey(failure.message))
                    .font(PL.small.font())
                    .foregroundStyle(onDark ? PL.paper : PL.ink)
            }
        }
        .padding(.top, PL.Space.s4)
        .onChange(of: store.known, initial: true) { _, known in
            root = KnownPrompt.root(current: root, known: known, device: InterfaceLanguage.deviceRoot)
        }
        .sheet(isPresented: $speaking) {
            KnownLanguagesSheet(mode: .settings, picks: KnownPicks(device: InterfaceLanguage.deviceRoot, stored: store.known)) { root = $0 }
        }
    }

    static func presets(root: String) -> [(name: String, targets: [String])] {
        LanguageSections.presets
            .map { (name: $0.name, targets: $0.targets.filter { $0 != root }) }
            .filter { !$0.targets.isEmpty }
    }

    func create(_ picked: [String]) {
        guard !creating, store.systems.isEmpty else { return }
        creating = true
        failure = nil
        let r = root
        Task {
            defer { creating = false }
            do {
                _ = try await store.create(root: r, targets: picked)
                haptic(true)
            } catch {
                failure = error as? SystemError ?? .noTargets
                haptic(false)
            }
        }
    }
}

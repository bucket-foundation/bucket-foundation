import BucketKit
import SwiftUI

struct InputReading: Hashable {
    let lang: String
    let level: InputLevel
    let unit: String
    let coverage: Double
    let items: [InputReadingItem]
}

struct InputReadingItem: Hashable, Identifiable {
    let id: String
    let text: String
    let meaning: String?
    let words: [InputReadingWord]
}

struct InputReadingWord: Hashable {
    let surface: String
    let lemma: String
}

struct InputWord: Identifiable {
    let id = UUID()
    let surface: String
    let lemma: String
    let sentence: String
    let meaning: String?
}

func inputLevelName(_ level: InputLevel) -> String {
    switch level {
    case .starter: String(localized: "Starter")
    case .band(let rank): String(localized: "Top \(rank) words")
    }
}

struct InputEntrySection: View {
    let open: () -> Void

    var body: some View {
        Section {
            LearnTile(title: String(localized: "Read with help"), detail: String(localized: "Sentences by language and level. Tap a word for help."), face: PL.malachite, lip: PL.malachiteDeep, open: open) {
                LearnSymbol(name: "text.magnifyingglass")
            }
            .accessibilityIdentifier("input-entry")
            .listRowInsets(EdgeInsets(top: 4, leading: 0, bottom: 4, trailing: 0))
            .listRowSeparator(.hidden)
            .listRowBackground(Color.clear)
        }
    }
}

private struct InputNotice<Value: Sendable>: View {
    let state: InputLoad<Value>
    let retry: () -> Void

    var body: some View {
        Section {
            switch state {
            case .offline:
                Text("You seem to be offline. Connect, then try again.").accessibilityIdentifier("input-offline")
            case .badData:
                Text("The sentences did not load. The problem is on our side.").accessibilityIdentifier("input-error")
            case .empty, .ready:
                Text("There are no sentence sets here yet.").accessibilityIdentifier("input-empty")
            }
            Button("Try again", action: retry).accessibilityIdentifier("input-retry")
        }
        .foregroundStyle(PL.ink)
        .listRowBackground(PL.card)
    }
}

private struct InputLoading: View {
    var body: some View {
        Section { ProgressView("Loading sentences").frame(maxWidth: .infinity) }
            .listRowBackground(Color.clear)
            .accessibilityIdentifier("input-loading")
    }
}

struct InputLanguages: View {
    @Environment(LangStore.self) private var langs
    let open: (String) -> Void

    var mine: [String] {
        var seen = Set<String>()
        return langs.systems.flatMap(\.targets).filter { Lang.codes.contains($0) && seen.insert($0).inserted }
    }

    var body: some View {
        List {
            if !mine.isEmpty { section("Your languages", mine) }
            section("All languages", Lang.codes.filter { !mine.contains($0) })
        }
        .paper()
        .navigationTitle("Read with help")
        .inlineTitle()
    }

    func section(_ title: LocalizedStringKey, _ codes: [String]) -> some View {
        Section {
            ForEach(codes, id: \.self) { code in
                Button { open(code) } label: {
                    HStack(spacing: PL.Space.s3) {
                        FlagTile(lang: code, size: 32)
                        Text(langName(code)).foregroundStyle(PL.ink)
                        Spacer()
                    }
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityIdentifier("input-lang-\(code)")
            }
        } header: {
            Text(title)
        }
        .listRowBackground(PL.card)
    }
}

struct InputLevels: View {
    let lang: String
    let open: (InputLevel) -> Void
    @State private var state: InputLoad<[InputLevel]>?
    @State private var tries = 0

    var body: some View {
        List {
            switch state {
            case nil: InputLoading()
            case .ready(let levels):
                Section {
                    ForEach(levels, id: \.self) { level in
                        Button { open(level) } label: {
                            Text(inputLevelName(level)).foregroundStyle(PL.ink)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier(level == .starter ? "input-level-starter" : "input-level-band")
                    }
                } header: {
                    Text("Choose a level")
                } footer: {
                    Text("Levels use the most common words. They are not CEFR levels.")
                }
                .listRowBackground(PL.card)
            case .some(let other): InputNotice(state: other) { tries += 1 }
            }
        }
        .paper()
        .navigationTitle(langName(lang))
        .inlineTitle()
        .task(id: tries) {
            state = nil
            let got = await InputConfig.repo.levels(lang)
            if !Task.isCancelled { state = got }
        }
    }
}

struct InputSets: View {
    @Environment(LangStore.self) private var langs
    let lang: String
    let level: InputLevel
    let open: (InputReading) -> Void
    @State private var state: InputLoad<[InputReading]>?
    @State private var tries = 0

    var body: some View {
        List {
            switch state {
            case nil: InputLoading()
            case .ready(let readings):
                Section {
                    ForEach(readings, id: \.unit) { reading in
                        Button { open(reading) } label: {
                            VStack(alignment: .leading, spacing: PL.Space.s1) {
                                Text("Sentence set").font(PL.text(13, .semibold)).foregroundStyle(PL.inkDim)
                                Text(reading.items[0].text).foregroundStyle(PL.ink).lineLimit(2)
                                InputCoverage(value: reading.coverage)
                            }
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier("input-set")
                    }
                } footer: {
                    Text("Each set holds separate sentences. They do not tell a story.")
                }
                .listRowBackground(PL.card)
            case .some(let other): InputNotice(state: other) { tries += 1 }
            }
        }
        .paper()
        .navigationTitle(inputLevelName(level))
        .inlineTitle()
        .task(id: tries) {
            state = nil
            let got = await load()
            if !Task.isCancelled { state = got }
        }
    }

    func load() async -> InputLoad<[InputReading]> {
        await langs.load()
        switch await InputConfig.repo.sets(lang, level: level) {
        case .empty: return .empty
        case .offline: return .offline
        case .badData: return .badData
        case .ready(let bundle):
            let system = langs.systems.first { $0.targets.contains(lang) }
            let state = system.map { langs.state($0.id) } ?? EngineState()
            let tier = Int(system?.placement[lang] ?? 0)
            let resolve = InputStage.resolver([lang: langs.corpus.map { InputStage.lemmaCardMap($0, lang: lang) } ?? [:]])
            let freq = InputStage.freqIndex((LangStore.topWords(lang) ?? []).map { ($0.word, Double($0.rank), false) })
            let learner = InputStage.learner(state, lang: lang, resolve: resolve, now: Date().timeIntervalSince1970 * 1000, tier: tier, due: [], freq: freq)
            let map = bundle.byId
            return .ready(InputStage.bestFirst(bundle, learner: learner).map { row in
                InputReading(lang: lang, level: level, unit: row.unit.id, coverage: row.coverage, items: row.unit.itemIds.compactMap { map[$0] }.map { item in
                    InputReadingItem(id: item.id, text: item.text, meaning: InputStage.humanMeaning(item), words: item.tokens.map { InputReadingWord(surface: $0.surface, lemma: $0.lemma) })
                })
            })
        }
    }
}

struct InputCoverage: View {
    let value: Double

    var body: some View {
        Text("You may know about \(Int((value * 100).rounded(.down)))% of the words")
            .font(PL.text(13)).foregroundStyle(PL.inkDim)
            .accessibilityIdentifier("input-coverage")
    }
}

struct InputReader: View {
    let reading: InputReading
    @State private var word: InputWord?

    var body: some View {
        ScrollView {
            PLCard {
                VStack(alignment: .leading, spacing: PL.Space.s4) {
                    Text("Sentence set").font(PL.text(13, .semibold)).foregroundStyle(PL.inkDim)
                    InputCoverage(value: reading.coverage)
                    Text("Tap a word for help.").foregroundStyle(PL.inkDim)
                    ForEach(reading.items) { item in
                        FlowLayout(spacing: 2) {
                            ForEach(Array(item.words.enumerated()), id: \.offset) { _, w in
                                Button { word = InputWord(surface: w.surface, lemma: w.lemma, sentence: item.text, meaning: item.meaning) } label: {
                                    Text(w.surface).font(PL.text(20)).foregroundStyle(PL.ink)
                                        .padding(.horizontal, 3).frame(minHeight: 44)
                                }
                                .buttonStyle(.plain)
                                .accessibilityIdentifier("input-word")
                            }
                        }
                        .environment(\.layoutDirection, Lang.isRTL(reading.lang) ? .rightToLeft : .leftToRight)
                    }
                    Text("No audio").font(PL.text(13)).foregroundStyle(PL.inkDim).accessibilityIdentifier("input-no-audio")
                    InputCredits(ids: reading.items.map(\.id))
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            .padding(PL.Space.s4)
        }
        .paper()
        .navigationTitle(langName(reading.lang))
        .inlineTitle()
        .sheet(item: $word) { InputMeaningSheet(word: $0, lang: reading.lang) }
    }
}

struct InputCredits: View {
    let ids: [String]

    var body: some View {
        VStack(alignment: .leading, spacing: PL.Space.s2) {
            Text("Sentences and translations: Tatoeba contributors, CC BY 2.0 FR. Word forms: Wiktionary through Kaikki, CC BY-SA.")
            Link("Licence", destination: URL(string: "https://creativecommons.org/licenses/by/2.0/fr/")!)
            ForEach(ids, id: \.self) { id in
                if let n = id.split(separator: ":").last.flatMap({ Int($0) }), let url = URL(string: "https://tatoeba.org/en/sentences/show/\(n)") {
                    Link(destination: url) { Text(verbatim: "Tatoeba #\(n)") }
                }
            }
        }
        .font(PL.text(12))
        .foregroundStyle(PL.inkDim)
        .accessibilityIdentifier("input-credits")
    }
}

struct InputMeaningSheet: View {
    @Environment(\.dismiss) private var dismiss
    let word: InputWord
    let lang: String

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: PL.Space.s3) {
                Text(word.surface).plType(PL.title).foregroundStyle(PL.ink)
                if word.lemma != word.surface {
                    Text("Dictionary form: \(word.lemma)").foregroundStyle(PL.inkDim)
                }
                Text(word.sentence).font(PL.text(18)).foregroundStyle(PL.ink)
                    .environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
                if let meaning = word.meaning {
                    Text("Sentence meaning in English").font(PL.text(13, .semibold)).foregroundStyle(PL.inkDim)
                    Text(meaning).font(PL.text(18)).foregroundStyle(PL.ink).accessibilityIdentifier("input-meaning")
                } else {
                    Text("No meaning available").foregroundStyle(PL.inkDim).accessibilityIdentifier("input-no-meaning")
                }
                Button("Close") { dismiss() }.buttonStyle(PLButtonStyle()).accessibilityIdentifier("input-close")
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(PL.Space.s5)
        }
        .background(PL.card)
        .presentationDetents([.medium, .large])
    }
}

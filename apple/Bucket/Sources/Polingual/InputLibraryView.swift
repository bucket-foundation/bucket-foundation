import BucketKit
import SwiftUI

struct InputReading: Hashable {
    let lang: String
    let level: InputLevel
    let unit: String
    let coverage: Double
    let beta: Bool
    let wordCredits: [String]
    let items: [InputReadingItem]
}

struct InputReadingItem: Hashable, Identifiable {
    let id: String
    let text: String
    let meaning: InputMeaning?
    let credit: InputCredit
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
    let meaning: InputMeaning?
}

func inputLevelName(_ level: InputLevel) -> String {
    switch level {
    case .starter: String(localized: "Starter")
    case .band(let rank): String(localized: "Top \(rank) words")
    }
}

func inputLevelID(_ level: InputLevel) -> String {
    switch level {
    case .starter: "input-level-starter"
    case .band(let rank): "input-level-band-\(rank)"
    }
}

struct InputPart: Hashable {
    var index = 0
    var tries = 0
}

struct InputEntrySection: View {
    let open: () -> Void

    var body: some View {
        Section {
            LearnTile(title: String(localized: "Read with help"), detail: String(localized: "Sentences by language and level. Tap a word to see the sentence meaning."), face: PL.malachite, lip: PL.malachiteDeep, open: open) {
                LearnSymbol(name: "text.magnifyingglass")
            }
            .accessibilityIdentifier("input-entry")
            .listRowInsets(EdgeInsets(top: 4, leading: 0, bottom: 4, trailing: 0))
            .listRowSeparator(.hidden)
            .listRowBackground(Color.clear)
        }
    }
}

struct InputBeta: View {
    var body: some View {
        Text("Beta").font(PL.text(13, .semibold)).foregroundStyle(PL.inkDim).accessibilityIdentifier("input-beta")
    }
}

struct InputInfoRows: View {
    let info: InputInfo

    var body: some View {
        if info.beta { InputBeta() }
        if let percent = info.percent {
            Text("Our word list covers \(percent)% of the words in the Starter sets. Other levels were not measured here.").accessibilityIdentifier("input-measured")
        } else {
            Text("Word list coverage is unknown.").accessibilityIdentifier("input-measured")
        }
        switch info.gap {
        case .noBands: Text("This language has no word levels yet. Only Starter sets are available.").accessibilityIdentifier("input-no-bands")
        case .someBands: Text("Some word levels are not available yet.").accessibilityIdentifier("input-some-bands")
        case nil: EmptyView()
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
    @State private var state: InputLoad<[String: InputInfo]>?
    @State private var tries = 0

    var catalog: [String: InputInfo]? {
        if case .ready(let found)? = state { return found }
        return nil
    }

    var mine: [String] {
        var seen = Set<String>()
        return langs.systems.flatMap(\.targets).filter { Lang.codes.contains($0) && seen.insert($0).inserted }
    }

    var body: some View {
        List {
            switch state {
            case nil: InputLoading()
            case .ready: EmptyView()
            case .some(let other): InputNotice(state: other) { tries += 1 }
            }
            if !mine.isEmpty { section("Your languages", mine) }
            section("All languages", Lang.codes.filter { !mine.contains($0) })
        }
        .paper()
        .navigationTitle("Read with help")
        .inlineTitle()
        .task(id: tries) {
            state = nil
            let got = await InputConfig.repo.catalog(Lang.codes)
            if !Task.isCancelled { state = got }
        }
    }

    func section(_ title: LocalizedStringKey, _ codes: [String]) -> some View {
        Section {
            ForEach(codes, id: \.self) { code in
                Button { open(code) } label: {
                    HStack(spacing: PL.Space.s3) {
                        FlagTile(lang: code, size: 32)
                        Text(langName(code)).foregroundStyle(PL.ink)
                        Spacer()
                        if let catalog {
                            if let info = catalog[code] {
                                if info.beta { Text("Beta").font(PL.text(13, .semibold)).foregroundStyle(PL.inkDim) }
                            } else {
                                Text("No sentences yet").font(PL.text(13)).foregroundStyle(PL.inkDim)
                            }
                        }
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
    @State private var state: InputLoad<InputLevelList>?
    @State private var tries = 0

    var body: some View {
        List {
            switch state {
            case nil: InputLoading()
            case .ready(let list):
                Section { InputInfoRows(info: list.info) }
                    .foregroundStyle(PL.ink)
                    .listRowBackground(PL.card)
                Section {
                    ForEach(list.levels, id: \.self) { level in
                        Button { open(level) } label: {
                            Text(inputLevelName(level)).foregroundStyle(PL.ink)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier(inputLevelID(level))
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
    @State private var part = InputPart()
    @State private var parts = 0
    @State private var shown = 0
    @State private var info: InputInfo?

    var body: some View {
        List {
            if info?.beta == true {
                Section { InputBeta() }.listRowBackground(PL.card)
            }
            if parts > 1 {
                Section {
                    Text("Part \(shown + 1) of \(parts)").accessibilityIdentifier("input-part")
                    Button("Next part") { go(shown + 1) }.disabled(state == nil || shown + 1 >= parts).accessibilityIdentifier("input-next")
                    Button("Previous part") { go(shown - 1) }.disabled(state == nil || shown == 0).accessibilityIdentifier("input-previous")
                } footer: {
                    Text("Each part downloads when you open it.")
                }
                .foregroundStyle(PL.ink)
                .listRowBackground(PL.card)
            }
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
                    Text("Each set holds separate sentences.")
                }
                .listRowBackground(PL.card)
            case .some(let other): InputNotice(state: other) { part.tries += 1 }
            }
        }
        .paper()
        .navigationTitle(inputLevelName(level))
        .inlineTitle()
        .task(id: part) {
            let wanted = part.index
            state = nil
            let page = await InputConfig.repo.sets(lang, level: level, part: wanted)
            let got = await readings(page)
            guard !Task.isCancelled else { return }
            if page.parts > 0 {
                parts = page.parts
                shown = page.part
            }
            if let found = page.info { info = found }
            state = got
        }
    }

    func go(_ index: Int) {
        shown = index
        part = InputPart(index: index, tries: part.tries + 1)
    }

    func readings(_ page: InputPage) async -> InputLoad<[InputReading]> {
        await langs.load()
        switch page.sets {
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
                InputReading(lang: lang, level: level, unit: row.unit.id, coverage: row.coverage, beta: page.info?.beta == true, wordCredits: bundle.attribution.filter { $0.hasPrefix("Lemmas from ") }, items: row.unit.itemIds.compactMap { map[$0] }.map { item in
                    InputReadingItem(id: item.id, text: item.text, meaning: InputStage.meaning(item), credit: InputStage.credit(item, in: row.unit), words: item.tokens.map { InputReadingWord(surface: $0.surface, lemma: $0.lemma) })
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
                    if reading.beta { InputBeta() }
                    InputCoverage(value: reading.coverage)
                    Text("Tap a word to see the sentence meaning.").foregroundStyle(PL.inkDim)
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
                    InputCredits(reading: reading)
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

struct InputOriginNote: View {
    var body: some View {
        Text("Translation origin unknown").font(PL.text(13)).foregroundStyle(PL.inkDim).accessibilityIdentifier("input-origin-unknown")
    }
}

struct InputCredits: View {
    let reading: InputReading

    var body: some View {
        VStack(alignment: .leading, spacing: PL.Space.s2) {
            ForEach(reading.items) { InputItemCredit(item: $0) }
            if reading.wordCredits.isEmpty {
                Text("Word forms: source and licence unknown").accessibilityIdentifier("input-credit-words")
            }
            ForEach(reading.wordCredits, id: \.self) { Text(verbatim: $0).accessibilityIdentifier("input-credit-words") }
        }
        .font(PL.text(12))
        .foregroundStyle(PL.inkDim)
    }
}

private struct InputItemCredit: View {
    let item: InputReadingItem

    var body: some View {
        VStack(alignment: .leading, spacing: PL.Space.s1) {
            Text(verbatim: item.text).lineLimit(1)
            if let source = item.credit.source {
                Text("Source: \(source)").accessibilityIdentifier("input-credit-source")
            } else {
                Text("Source unknown").accessibilityIdentifier("input-credit-unknown")
            }
            if let url = item.credit.url { Link("Open source", destination: url) }
            if let license = item.credit.license {
                if let url = item.credit.licenseURL {
                    Link(destination: url) { Text("Licence: \(license)") }.accessibilityIdentifier("input-credit-license")
                } else {
                    Text("Licence: \(license)").accessibilityIdentifier("input-credit-license")
                }
            } else {
                Text("Licence unknown").accessibilityIdentifier("input-credit-unknown")
            }
            ForEach(item.credit.sentences, id: \.self) { InputSentenceLine(credit: $0) }
        }
    }
}

private struct InputSentenceLine: View {
    let credit: InputSentenceCredit

    var label: String {
        let author = credit.author ?? String(localized: "author unknown")
        return "\(credit.lang) #\(credit.sentenceId), \(author)"
    }

    var body: some View {
        if let url = credit.url {
            Link(destination: url) { Text(verbatim: label) }
        } else {
            Text(verbatim: label)
        }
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
                    Text(verbatim: meaning.text).font(PL.text(18)).foregroundStyle(PL.ink).accessibilityIdentifier("input-meaning")
                    if meaning.origin == .unknown { InputOriginNote() }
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

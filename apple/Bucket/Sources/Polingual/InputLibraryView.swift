import BucketKit
import SwiftUI

struct InputReading: Hashable {
    let lang: String
    let level: InputLevel
    let unit: String
    let beta: Bool
    let attribution: [String]
    let items: [InputReadingItem]
}

struct InputReadingItem: Hashable, Identifiable {
    init(_ item: InputItem, in unit: InputUnitRef) {
        id = item.id
        text = item.text
        meaning = InputStage.meaning(item)
        credit = InputStage.credit(item, in: unit)
        lines = InputStage.pieces(item.text, item.tokens)
    }

    let id: String
    let text: String
    let meaning: InputMeaning?
    let credit: InputCredit
    let lines: [[InputPiece]]
}

struct InputText<Word: View>: View {
    let lines: [[InputPiece]]
    let lang: String
    @ViewBuilder let word: (InputToken) -> Word

    var body: some View {
        let rtl = Lang.isRTL(lang)
        VStack(alignment: .leading, spacing: 2) {
            ForEach(Array(lines.enumerated()), id: \.offset) { _, line in
                FlowLayout(spacing: 0) {
                    ForEach(Array(line.enumerated()), id: \.offset) { _, piece in
                        HStack(spacing: 0) {
                            gap(piece.before, rtl)
                            if let w = piece.word { word(w) }
                            gap(piece.after, rtl)
                        }
                        .frame(minHeight: 44)
                    }
                }
            }
        }
        .environment(\.layoutDirection, rtl ? .rightToLeft : .leftToRight)
    }

    @ViewBuilder func gap(_ text: String, _ rtl: Bool) -> some View {
        if !text.isEmpty {
            Text(verbatim: InputStage.shown(text, rtl: rtl)).font(PL.text(20)).foregroundStyle(PL.ink)
                .accessibilityHidden(!text.contains { $0.isLetter || $0.isNumber })
        }
    }
}

struct InputWord: Identifiable {
    let id = UUID()
    let surface: String
    let lemma: String
    let item: InputReadingItem
    var attribution: [String]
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

struct InputEntrySection: View {
    let open: () -> Void

    var body: some View {
        Section {
            Button(action: open) {
                VStack(alignment: .leading, spacing: 6) {
                    LearnSymbol(name: "text.magnifyingglass").frame(height: 34)
                    Text("Read with help").font(PL.wordFont(19)).foregroundStyle(PL.paper)
                }
                .padding(14)
                .frame(maxWidth: .infinity, alignment: .leading)
                .modifier(GameLip(face: PL.malachite, lip: PL.malachiteDeep))
            }
            .buttonStyle(.plain)
            .accessibilityIdentifier("input-entry")
            .listRowInsets(EdgeInsets(top: 4, leading: 0, bottom: 4, trailing: 0))
            .listRowSeparator(.hidden)
            .listRowBackground(Color.clear)
        }
    }
}

struct InputBeta: View {
    var body: some View {
        InputLabel(.beta).font(PL.text(13, .semibold)).foregroundStyle(PL.inkDim).accessibilityIdentifier("input-beta")
    }
}

struct InputInfoRows: View {
    let info: InputInfo

    var body: some View {
        if info.beta { InputBeta() }
        if let percent = info.percent {
            InputLabel(.coverage, percent).accessibilityIdentifier("input-starter-coverage")
        }
    }
}

struct InputNotice<Value: Sendable>: View {
    let state: InputLoad<Value>
    let retry: () -> Void

    var body: some View {
        Section {
            switch state {
            case .offline:
                InputLabel(.offline).accessibilityIdentifier("input-offline")
            case .badData:
                InputLabel(.badData).accessibilityIdentifier("input-error")
            case .empty, .ready:
                InputLabel(.empty).accessibilityIdentifier("input-empty")
            }
            Button(action: retry) { InputLabel(.retry) }.accessibilityIdentifier("input-retry")
        }
        .foregroundStyle(PL.ink)
        .listRowBackground(PL.card)
    }
}

struct InputLoading: View {
    var body: some View {
        Section { ProgressView { InputLabel(.loading) }.frame(maxWidth: .infinity) }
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
                                if info.beta { InputLabel(.beta).font(PL.text(13, .semibold)).foregroundStyle(PL.inkDim) }
                            } else {
                                InputLabel(.noSentences).font(PL.text(13)).foregroundStyle(PL.inkDim)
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
    @Environment(LangStore.self) private var langs
    let lang: String
    var study: (LangRoute) -> Void = { _ in }
    let open: (InputLevel) -> Void
    @State private var state: InputLoad<InputLevelList>?
    @State private var tries = 0
    @State private var counts: [Int: BandProgress] = [:]

    var system: LangSystem? {
        langs.systems.first { $0.targets == [lang] } ?? langs.systems.first { $0.targets.contains(lang) }
    }

    func studyRoute(_ level: InputLevel) -> LangRoute? {
        guard let system else { return nil }
        switch level {
        case .starter: return .study(system.id)
        case .band(let rank): return (counts[rank]?.total ?? 0) > 0 ? .band(system.id, StudyBand(lang: lang, rank: rank)) : nil
        }
    }

    func countBands(_ levels: [InputLevel]) async {
        await langs.load()
        guard let system, let corpus = langs.corpus else { return }
        let state = langs.state(system.id)
        let freq = FrequencyRank(LangStore.topWords(lang).map { [lang: $0] } ?? [:])
        var found: [Int: BandProgress] = [:]
        let held = StudyConfig.heldOut(system.targets)
        for case .band(let rank) in levels { found[rank] = BandStudy.progress(system, lang: lang, band: rank, corpus, state, freq: freq, heldOut: held) }
        counts = found
    }

    var body: some View {
        List {
            switch state {
            case nil: InputLoading()
            case .ready(let list):
                if list.info.beta || list.info.percent != nil {
                    Section { InputInfoRows(info: list.info) }
                        .foregroundStyle(PL.ink)
                        .listRowBackground(PL.card)
                }
                Section {
                    ForEach(list.levels, id: \.self) { level in
                        HStack(spacing: PL.Space.s3) {
                            Button { open(level) } label: {
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(inputLevelName(level)).foregroundStyle(PL.ink)
                                    if case .band(let rank) = level, let count = counts[rank], count.total > 0 {
                                        Text("\(count.started) of \(count.total) words studied").font(PL.text(13)).foregroundStyle(PL.inkDim)
                                            .accessibilityIdentifier("input-band-count")
                                    }
                                }
                                .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                                .contentShape(Rectangle())
                            }
                            .buttonStyle(.plain)
                            .accessibilityIdentifier(inputLevelID(level))
                            if let route = studyRoute(level) {
                                Button { study(route) } label: {
                                    Label("Flashcards", systemImage: "rectangle.on.rectangle.angled")
                                        .font(PL.text(14, .semibold))
                                        .foregroundStyle(PL.tyrian)
                                        .padding(.horizontal, 12)
                                        .frame(minHeight: 44)
                                        .background(PL.tyrian.opacity(0.12), in: Capsule())
                                }
                                .buttonStyle(.plain)
                                .accessibilityLabel(Text("Flashcards, \(inputLevelName(level))"))
                                .accessibilityIdentifier("input-study-\(inputLevelID(level))")
                            }
                        }
                    }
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
            if case .ready(let list) = got { await countBands(list.levels) }
        }
        .onAppear {
            guard case .ready(let list)? = state else { return }
            Task { await countBands(list.levels) }
        }
    }
}

struct InputSets: View {
    @Environment(LangStore.self) private var langs
    let lang: String
    let level: InputLevel
    let open: (InputReading) -> Void
    @State private var state: InputLoad<[InputReading]>?
    @State private var pager = InputPager()
    @State private var info: InputInfo?

    var body: some View {
        List {
            if info?.beta == true {
                Section { InputBeta() }.listRowBackground(PL.card)
            }
            if pager.parts > 1 {
                Section {
                    InputLabel(.part, pager.part + 1, pager.parts).accessibilityIdentifier("input-part")
                    Button { pager.next() } label: { InputLabel(.next) }.disabled(!pager.canNext).accessibilityIdentifier("input-next")
                    Button { pager.previous() } label: { InputLabel(.previous) }.disabled(!pager.canPrevious).accessibilityIdentifier("input-previous")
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
                            }
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier("input-set")
                    }
                }
                .listRowBackground(PL.card)
            case .some(let other): InputNotice(state: other) { pager.retry() }
            }
        }
        .paper()
        .navigationTitle(inputLevelName(level))
        .inlineTitle()
        .task(id: pager.request) {
            pager.begin()
            state = nil
            let page = await InputConfig.repo.sets(lang, level: level, part: pager.part)
            let got = await readings(page)
            guard !Task.isCancelled else { return }
            pager.finish(page)
            if let found = page.info { info = found }
            state = got
        }
    }

    func readings(_ page: InputPage) async -> InputLoad<[InputReading]> {
        await inputReadings(langs, lang: lang, level: level, page: page)
    }
}

@MainActor
func inputReadings(_ langs: LangStore, lang: String, level: InputLevel, page: InputPage) async -> InputLoad<[InputReading]> {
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
            InputReading(lang: lang, level: level, unit: row.unit.id, beta: page.info?.beta == true, attribution: bundle.attribution, items: row.unit.itemIds.compactMap { map[$0] }.map { InputReadingItem($0, in: row.unit) })
        })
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
                    ForEach(reading.items) { item in
                        InputText(lines: item.lines, lang: reading.lang) { w in
                            Button { word = InputWord(surface: w.surface, lemma: w.lemma, item: item, attribution: reading.attribution) } label: {
                                Text(w.surface).font(PL.text(20)).foregroundStyle(PL.ink).frame(minHeight: 44)
                            }
                            .buttonStyle(.plain)
                            .accessibilityIdentifier("input-word")
                        }
                    }
                    InputSourceRow(items: reading.items, attribution: reading.attribution)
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

struct InputMeaningText: View {
    let meaning: InputMeaning

    var spoken: AttributedString {
        var out = AttributedString(meaning.text)
        out.languageIdentifier = "en"
        return out
    }

    var body: some View {
        Text(spoken)
            .accessibilityLabel(Text("Sentence meaning in English"))
            .accessibilityValue(Text(spoken))
            .accessibilityIdentifier("input-meaning")
    }
}

struct InputSourceRow: View {
    let items: [InputReadingItem]
    var attribution: [String]
    @State private var shown = false

    var body: some View {
        Button { shown = true } label: {
            HStack {
                InputLabel(InputCopy.joined(InputCopy.sourceParts(items))).multilineTextAlignment(.leading)
                Spacer()
                Image(systemName: "chevron.right").accessibilityHidden(true)
            }
            .font(PL.text(12))
            .foregroundStyle(PL.inkDim)
            .frame(minHeight: 44)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityIdentifier("input-source")
        .sheet(isPresented: $shown) { InputCredits(items: items, attribution: attribution) }
    }
}

struct InputCredits: View {
    @Environment(\.dismiss) private var dismiss
    let items: [InputReadingItem]
    let attribution: [String]

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: PL.Space.s3) {
                ForEach(items) { InputItemCredit(item: $0) }
                if !attribution.contains(where: { $0.hasPrefix("Lemmas from ") }) {
                    InputLabel(.wordSourceUnknown).accessibilityIdentifier("input-credit-unknown")
                }
                ForEach(attribution, id: \.self) { InputLabel(InputCopy.english($0)).accessibilityIdentifier("input-credit-bundle") }
                Button("Close") { dismiss() }.buttonStyle(PLButtonStyle()).accessibilityIdentifier("input-source-close")
            }
            .font(PL.text(13))
            .foregroundStyle(PL.inkDim)
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(PL.Space.s5)
        }
        .background(PL.card)
    }
}

private struct InputItemCredit: View {
    let item: InputReadingItem

    var body: some View {
        VStack(alignment: .leading, spacing: PL.Space.s1) {
            Text(verbatim: item.text).lineLimit(1)
            if let source = item.credit.source {
                InputLabel(.source, InputCopy.sourceName(source)).accessibilityIdentifier("input-credit-source")
            } else {
                InputLabel(.sourceUnknown).accessibilityIdentifier("input-credit-unknown")
            }
            if let url = item.credit.url { Link(destination: url) { InputLabel(.openSource) } }
            if let license = item.credit.license {
                if let url = item.credit.licenseURL {
                    Link(destination: url) { InputLabel(.license, license) }.accessibilityIdentifier("input-credit-license")
                } else {
                    InputLabel(.license, license).accessibilityIdentifier("input-credit-license")
                }
            } else {
                InputLabel(.licenseUnknown).accessibilityIdentifier("input-credit-unknown")
            }
            ForEach(item.credit.sentences, id: \.self) { InputSentenceLine(credit: $0) }
            if item.meaning?.origin == .unknown {
                InputLabel(.originUnknown).accessibilityIdentifier("input-origin-unknown")
            }
        }
    }
}

private struct InputSentenceLine: View {
    let credit: InputSentenceCredit

    var label: AttributedString {
        AttributedString("\(credit.lang) #\(credit.sentenceId), ") + (credit.author.map { AttributedString($0) } ?? InputCopy.authorUnknown.text())
    }

    var body: some View {
        if let url = credit.url {
            Link(destination: url) { Text(label).accessibilityLabel(Text(label)) }
        } else {
            Text(label).accessibilityLabel(Text(label))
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
                Text(word.item.text).font(PL.text(18)).foregroundStyle(PL.ink)
                    .environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
                if let meaning = word.item.meaning {
                    InputMeaningText(meaning: meaning).font(PL.text(18)).foregroundStyle(PL.ink)
                } else {
                    Text("No meaning available").foregroundStyle(PL.inkDim).accessibilityIdentifier("input-no-meaning")
                }
                InputSourceRow(items: [word.item], attribution: word.attribution)
                Button("Close") { dismiss() }.buttonStyle(PLButtonStyle()).accessibilityIdentifier("input-close")
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(PL.Space.s5)
        }
        .background(PL.card)
        .presentationDetents([.medium, .large])
    }
}

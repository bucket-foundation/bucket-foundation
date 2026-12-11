import BucketKit
import SwiftUI

struct SystemView: View {
    @Environment(LangStore.self) private var store
    @Binding var path: NavigationPath
    let systemId: String
    @State private var unitLang: String?
    @State private var editing: [String]?
    @State private var editError: String?
    @State private var renaming = false
    @State private var draftName = ""

    var body: some View {
        Group {
            if store.status != .ready {
                ProgressView("Loading the system")
            } else if let system = store.system(systemId), let corpus = store.corpus {
                content(system, corpus)
            } else {
                StateMessage(title: "No such language system", detail: "It may have been removed on another device.", retry: nil)
            }
        }
        .paper()
        .sharePage(store.system(systemId).map { SharePage.langs($0, streak: langStreak(store)) })
        .navigationTitle(store.system(systemId)?.title ?? String(localized: "Language system"))
        .inlineTitle()
        .toolbar {
            if let system = store.system(systemId), let corpus = store.corpus {
                ToolbarItem(placement: .primaryAction) {
                    let learned = systemSummary(system, corpus, store.state(systemId), now: Date().timeIntervalSince1970 * 1000).started
                    ShareObjectButton(.system(name: system.name, root: system.root, targets: system.targets, streak: langStreak(store), learned: learned))
                }
            }
        }
        .task {
            await store.load()
            store.adoptSiblings(systemId)
        }
        .alert("Rename set", isPresented: $renaming) {
            TextField(store.system(systemId)?.title ?? "", text: $draftName)
                .accessibilityIdentifier("set.renameField")
            Button("Save name") { Task { await store.rename(systemId, to: draftName) } }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("Leave it empty to use the language names.")
        }
    }

    func content(_ system: LangSystem, _ corpus: LangCorpus) -> some View {
        let state = store.state(system.id)
        let now = Date().timeIntervalSince1970 * 1000
        let per = langProgress(system, corpus, state, now: now)
        let sum = systemSummary(system, corpus, state, now: now)
        let shown = unitLang ?? system.targets.first ?? ""
        let units = unitStatus(system, corpus, state, shown)
        let friends = falseFriendsFor(corpus, system)
        let families = Array(corpus.items.filter { $0.kind == .word && sharedRootLangs($0, system).count >= 2 }.prefix(8))
        return List {
            Section {
                Text("\(sum.started) of \(sum.total) cards started across \(system.targets.count) languages. \(sum.due) due now.")
                    .font(PL.script(17, .regular))
                Button(sum.due > 0 ? String(localized: "Review") : String(localized: "Study")) { path.append(LangRoute.study(system.id)) }
                    .buttonStyle(D8Primary(compact: true))
                AddToToday(item: .system(system))
                HStack(spacing: 18) {
                    Text("\(Int(sum.xp)) xp")
                    Text(dayStreak(langStreak(store)))
                }
                .font(PL.text(15))
                .foregroundStyle(PL.inkDim)
                .monospacedDigit()
            }
            .listRowBackground(PL.card)

            Section {
                if let draft = editing {
                    FlowLayout(spacing: 8) {
                        ForEach(Lang.codes.filter { $0 != system.root }, id: \.self) { c in
                            Chip(title: langName(c), langs: [c], on: draft.contains(c)) {
                                editing = draft.contains(c) ? draft.filter { $0 != c } : draft + [c]
                            }
                        }
                    }
                    HStack {
                        Button("Save languages") {
                            Task {
                                do {
                                    try await store.edit(system.id, targets: draft)
                                    editing = nil
                                } catch let e as SystemError {
                                    editError = e.message
                                }
                            }
                        }
                        .buttonStyle(D8Primary(compact: true))
                        .disabled(draft.isEmpty || draft.count > Lang.maxTargets)
                        Button("Cancel") { editing = nil }.buttonStyle(PLOption(align: .center, compact: true))
                    }
                    Text("Progress in a removed language stays saved and returns if you add it back.").noticeStyle()
                    if let editError { Text(editError).noticeStyle() }
                } else {
                    Button("Edit languages") { editing = system.targets }
                    Button("Rename set") {
                        draftName = hasCustomName(system) ? system.name : ""
                        renaming = true
                    }
                    .accessibilityIdentifier("set.rename")
                }
                SaveNotice(state: store.saveState)
            } header: {
                Eyebrow(text: String(localized: "Languages · \(system.targets.map(langName).joined(separator: ", "))"))
            }
            .listRowBackground(PL.card)

            Section {
                ForEach(per) { p in
                    VStack(alignment: .leading, spacing: 6) {
                        HStack {
                            HStack(spacing: 8) { FlagTile(lang: p.lang, size: 26); Text(langName(p.lang)).font(PL.text(17, .bold)) }
                            Spacer()
                            Text("\(p.started)/\(p.total) started").font(PL.text(12)).foregroundStyle(PL.inkDim).monospacedDigit()
                            if p.mastered > 0 {
                                ShareObjectButton(.mastered(lang: p.lang, count: Int(p.mastered), root: system.root, words: masteredWords(system, corpus, state, lang: p.lang)), .language(p.lang, root: system.root))
                            } else {
                                ShareObjectButton(.language(p.lang, root: system.root))
                            }
                        }
                        Button("Words, sounds and writing") { path.append(LangRoute.reference(p.lang)) }.buttonStyle(.borderless)
                        ProgressBar(started: p.total > 0 ? Double(p.started) / Double(p.total) : 0, mastered: p.total > 0 ? Double(p.mastered) / Double(p.total) : 0)
                            .accessibilityLabel("\(langName(p.lang)) \(p.started) started, \(p.mastered) mastered")
                        FlowLayout(spacing: 10) {
                            Text("\(p.mastered) mastered")
                            Text("\(p.due) due")
                            Text("recall \(Int((p.retention * 100).rounded()))%")
                            if p.grammarTotal > 0 { Text("grammar \(p.grammarStarted)/\(p.grammarTotal)") }
                            if let placed = p.placedAt {
                                Text("placed at tier \(JSON.number(placed))")
                                Button("Redo placement") { path.append(LangRoute.place(system.id, nil)) }.buttonStyle(.borderless)
                            } else {
                                Button("Take placement") { path.append(LangRoute.place(system.id, p.lang)) }.buttonStyle(.borderless)
                            }
                        }
                        .font(PL.text(12))
                        .foregroundStyle(PL.inkDim)
                        .monospacedDigit()
                    }
                    .padding(.vertical, 4)
                }
            } header: {
                Eyebrow(text: "Per language")
            }
            .listRowBackground(PL.card)

            Section {
                Picker("Language", selection: Binding(get: { shown }, set: { unitLang = $0 })) {
                    ForEach(system.targets, id: \.self) { Text(langName($0)).tag($0) }
                }
                .pickerStyle(.segmented)
                Text("A unit opens once 80% of the one before it has started.").noticeStyle()
                ForEach(units) { u in
                    HStack(alignment: .firstTextBaseline) {
                        VStack(alignment: .leading, spacing: 2) {
                            Text("\(u.unit.index + 1). \(u.unit.title)").foregroundStyle(PL.ink)
                            if !u.unit.grammar.isEmpty {
                                Text(u.unit.grammar.map(grammarLabel).joined(separator: ", ")).font(PL.text(12)).foregroundStyle(PL.inkDim)
                            }
                        }
                        Spacer()
                        Text(unitBadge(u)).font(PL.text(12)).foregroundStyle(PL.inkDim).monospacedDigit()
                    }
                    .opacity(u.unlocked ? 1 : 0.5)
                    .accessibilityElement(children: .combine)
                    .accessibilityIdentifier("unit.\(u.unit.index)")
                }
            } header: {
                Eyebrow(text: "Skill tree")
            }
            .listRowBackground(PL.card)

            if !friends.isEmpty {
                Section {
                    ForEach(friends, id: \.self) { f in
                        Text("**\(langName(f.lang)) \(f.word)** means \(f.means), looks like English \(f.looksLike)\(f.crossWith.map { "; \(langName($0.lang)) \($0.word) means \($0.means)" } ?? "")")
                            .font(PL.text(15))
                    }
                } header: {
                    Eyebrow(text: String(localized: "False friends · \(friends.count)"))
                }
                .listRowBackground(PL.card)
            }
            if !families.isEmpty {
                Section {
                    ForEach(families) { i in
                        Text("**\(i.root ?? "")** \(sharedRootLangs(i, system).map { "\(langName($0)) \(i.forms[$0] ?? "")" }.joined(separator: " · "))")
                            .font(PL.text(15))
                    }
                } header: {
                    Eyebrow(text: String(localized: "Shared roots in this set · \(sum.sharedRootItems) words"))
                }
                .listRowBackground(PL.card)
            }
            Section {
                Text("\(corpus.attribution) \(corpus.sources.joined(separator: " ")) Audio is device text-to-speech, with recorded clips where a language has no voice. Translate uses Wiktionary under CC BY-SA 4.0 and Tatoeba under CC BY 2.0 FR.")
                    .font(PL.text(11))
                    .foregroundStyle(PL.inkDim)
            }
            .listRowBackground(Color.clear)
        }
    }
}

struct ProgressBar: View {
    let started: Double
    let mastered: Double

    var body: some View {
        GeometryReader { g in
            ZStack(alignment: .leading) {
                Capsule().fill(PL.inkDim.opacity(0.15))
                Capsule().fill(PL.lapis.opacity(0.45)).frame(width: g.size.width * started)
                Capsule().fill(PL.malachite).frame(width: g.size.width * mastered)
            }
        }
        .frame(height: 8)
    }
}

func unitBadge(_ u: UnitStatus) -> String {
    if u.unlocked { return String(localized: "\(u.started)/\(u.total)") }
    if u.toOpen > 0 { return String(localized: "\(u.toOpen) more to open") }
    return String(localized: "after unit \(u.unit.index)")
}

func grammarLabel(_ g: Lang.Grammar) -> String {
    switch g {
    case .gender: String(localized: "articles and gender")
    case .conj: String(localized: "present tense")
    case .past: String(localized: "past tense")
    }
}

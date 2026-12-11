import BucketKit
import SwiftUI

struct StudyView: View {
    @Environment(Reminders.self) private var reminders
    @Environment(LangStore.self) private var store
    @Environment(Gate.self) private var gate
    @Environment(Account.self) private var account
    @Environment(\.verticalSizeClass) private var vertical
    @Binding var path: NavigationPath
    let systemId: String
    var band: StudyBand? = nil
    @State private var queue: [QueueEntry]?
    @State private var tally = SoundTally()
    @State private var i = 0
    @State private var graded = 0
    @State private var met = 0
    @State private var deferred = 0
    @State private var correct = 0
    @State private var xpStart = 0.0
    @State private var rng = Rng(seed: UInt32(UInt64(Date().timeIntervalSince1970 * 1000) % 2147483647))
    @State private var current: Exercise?
    @State private var currentKey = ""
    @State private var cardStart = Date()
    @State private var chorus: [VoiceLine] = []
    @State private var introduced: Set<String> = []
    @State private var limited = false
    @State private var input: InputPlanState?
    @State private var inputTick = 0
    @State private var studyStep: StudyPrefs.Step?
    @AppStorage("bucket.lang.readings") private var readings = true
    @AppStorage(SoundPolicy.silentKey) private var silent = false
    @AppStorage("bucket.lang.audioOffers") private var audioOffers = 0

    var body: some View {
        Group {
            if store.status == .error {
                StateMessage(title: "The session did not load", detail: "The language corpus files did not arrive.") { Task { await store.load(force: true) } }
            } else if store.status != .ready || (store.system(systemId) != nil && queue == nil) {
                ProgressView("Building your session")
            } else if let step = studyStep, let system = store.system(systemId), let lang = system.targets.first {
                ScrollView {
                    StudyPanel(step: step, lang: lang, onTest: { phase, items, yes, seconds in
                        let at = Date().timeIntervalSince1970 * 1000
                        let meta = LogRow.Meta(id: UUID().uuidString.lowercased(), at: at, device: LangStore.deviceId, tz: TimeZone.current.identifier, systemId: system.id)
                        store.log([YesNoTest.row(phase: phase, lang: lang, items: items, yes: yes, seconds: seconds, enrolment: StudyPrefs().enrolment, meta: meta)])
                        StudyPrefs().markTaken(phase)
                        finishStudyStep(system)
                    }, onDone: { finishStudyStep(system) })
                    .padding(PL.Space.s4).frame(maxWidth: 640).frame(maxWidth: .infinity)
                }
            } else if let system = store.system(systemId), let corpus = store.corpus, let queue {
                content(system, corpus, queue)
            } else {
                StateMessage(title: "No such language system", detail: "It may have been removed on another device.", retry: nil)
            }
        }
        .paper()
        .sharePage(sharePage)
        .shareObjects(wordObjects)
        .environment(\.lessonSystem, systemId)
        .navigationTitle(band.map { $0.holiday ? String(localized: "Holiday words") : inputLevelName(.band($0.rank)) } ?? store.system(systemId)?.title ?? String(localized: "Study"))
        .inlineTitle()
        .task {
            LangVoice.shared.warm()
            await store.load()
        }
        .onChange(of: store.status, initial: true) { _, _ in startIfReady() }
        .onChange(of: i) { _, _ in prepareInput() }
        .onChange(of: DailyLedger.shared.spent) { _, spent in
            guard limited, !spent else { return }
            limited = false
            queue = nil
            startIfReady()
        }
        .onDisappear { LangVoice.shared.hush() }
    }

    var wordObjects: [ShareObject] {
        guard let system = store.system(systemId), let ex = current, let item = store.corpus?.byId[ex.itemId] else { return [] }
        let forms = system.targets.compactMap { l in item.form(l).map { ShareForm(lang: l, form: $0) } }
        let gloss = item.form(system.root) ?? item.gloss
        return [.word(id: item.id, gloss: gloss, forms: ShareForm.leading(system.root, gloss, forms))] + forms.map { .tile(form: $0, gloss: gloss, reading: nil) }
    }

    var sharePage: SharePage? {
        guard let system = store.system(systemId) else { return nil }
        guard let ex = current, let item = store.corpus?.byId[ex.itemId] else { return .langs(system) }
        return .word(item, system)
    }

    #if DEBUG
    static var tappedNextSet = false
    #endif

    func startIfReady() {
        guard queue == nil, store.status == .ready, let system = store.system(systemId), let corpus = store.corpus else { return }
        store.adoptSiblings(systemId)
        let state = store.state(systemId)
        xpStart = state.xp
        let wanted = band == nil ? WantedWords.take(systemId, carded: { id in system.targets.contains { state.cards.has(cardId($0, id)) } }) : []
        let asked = wanted.flatMap { id in
            system.targets.filter { corpus.byId[id]?.form($0) != nil }.flatMap { l in [QueueEntry(itemId: id, lang: l, stage: .intro), QueueEntry(itemId: id, lang: l, stage: .check)] }
        }
        let replay = GameLedger.queue(system, state)
        let now = Date().timeIntervalSince1970 * 1000
        let planned = band.map { bandQueue($0, system, corpus, state, now: now) }
            ?? SessionMix.session(system, corpus, state, now: now, freq: frequency(system), lead: asked, replay: replay, writing: WritingMode.queue(system, state, now: now, corpus: corpus), heritage: HeritageMode.on(systemId))
        queue = budgeted(InputExperiment.withoutHeldOut(planned, corpus: corpus, sets: StudyConfig.heldOut(system.targets)), state, now: now)
        for id in wanted where queue?.contains(where: { $0.itemId == id }) != true { WantedWords.add(id, to: systemId) }
        Beta.shared.studyStarted("lang:\(system.targets.joined(separator: ","))")
        makeExercise()
        StudyPrefs.signedIn = account.session?.userId
        studyStep = StudyPrefs().step(flag: StudyConfig.flag, now: now)
        if studyStep == nil { loadInput(system) }
        Task { _ = await store.flushStudy() }
    }

    func bandQueue(_ band: StudyBand, _ system: LangSystem, _ corpus: LangCorpus, _ state: EngineState, now: Double) -> [QueueEntry] {
        band.holiday ? HolidayWords.queue(system, lang: band.lang, corpus, state, now: now)
            : BandStudy.queue(system, lang: band.lang, band: band.rank, corpus, state, now: now, freq: frequency(system), heldOut: StudyConfig.heldOut(system.targets))
    }

    func finishStudyStep(_ system: LangSystem) {
        studyStep = nil
        loadInput(system)
        Task { _ = await store.flushStudy() }
    }

    func loadInput(_ system: LangSystem) {
        input = nil
        let cards = queue?.count ?? 0
        Task {
            let plan = await InputConfig.load(store: store, system: system, cards: cards, account: account.session?.userId, token: await account.freshToken())
            input = plan
            prepareInput()
        }
    }

    func prepareInput() {
        guard let input else { return }
        input.prepare(answered: i, state: store.state(systemId))
        inputTick += 1
    }

    func endInput() {
        if let input, let row = input.end(answered: graded) { store.log([row]) }
        Task { _ = await store.flushStudy() }
    }

    func budgeted(_ planned: [QueueEntry], _ state: EngineState, now: Double) -> [QueueEntry] {
        let isNew: (QueueEntry) -> Bool = { !state.cards.started(cardId($0.lang, $0.itemId)) }
        let isDue: (QueueEntry) -> Bool = { e in state.cards[cardId(e.lang, e.itemId)]?.due.map { $0 <= now } ?? false }
        let gate = DailyLedger.shared.gate(dueReviews: planned.filter { !isNew($0) && isDue($0) }.count)
        limited = gate == .limit
        return LessonTrim.queue(planned, gate: gate, isNew: isNew, isDue: isDue)
    }

    func frequency(_ system: LangSystem) -> FrequencyRank {
        FrequencyRank(Dictionary(uniqueKeysWithValues: system.targets.compactMap { l in LangStore.topWords(l).map { (l, $0) } }))
    }

    func makeExercise() {
        chorus = []
        #if DEBUG
        if let kind = Self.forcedKind, let system = store.system(systemId), let corpus = store.corpus {
            current = forced(kind, system, corpus)
            currentKey = "\(i)-forced"
            return
        }
        if ProcessInfo.processInfo.arguments.contains("-endSession"), let queue {
            i = queue.count
            graded = 12
            correct = 9
            current = nil
            return
        }
        #endif
        guard let queue, i < queue.count, let system = store.system(systemId), let corpus = store.corpus else {
            current = nil
            return
        }
        let entry = queue[i]
        if entry.stage == .letter {
            let key = cardId(entry.lang, entry.itemId)
            let fresh = !store.state(systemId).cards.has(key) && !introduced.contains(key)
            current = fresh ? ScriptCourse.intro(entry.lang, system.root, entry.itemId) : SessionMix.letterExercise(entry, system, store.state(systemId), tally: tally, &rng)
            if fresh { introduced.insert(key) }
            currentKey = "\(i)-\(entry.itemId)-\(entry.lang)-letter\(fresh ? "-intro" : "")"
            if let ex = current { tally.record(ex.kind, key: "\(i)") }
            cardStart = .now
            if let ex = current, !SilentDeck.shows(ex.kind, spoken: ex.spoken != nil, silent: silent) { deferred += 1; current = nil }
            if current == nil { self.i += 1; makeExercise() }
            return
        }
        guard let item = corpus.byId[entry.itemId] else {
            i += 1
            makeExercise()
            return
        }
        let state = store.state(systemId)
        if entry.stage == .match {
            current = matchExercise(corpus, system, item, &rng)
        } else {
            let made = exerciseFor(corpus, system, item, entry.lang, state.cards[cardId(entry.lang, entry.itemId)], &rng, speech: LangListener.shared.supported, afterIntro: entry.stage == .check, level: learnerLevel(state, entry.lang), heritage: HeritageMode.on(systemId), mix: SessionMix.exerciseMix(system, item, entry.lang, state, tally: tally))
            let banked = phraseBank(corpus, item, made, system.root, &rng)
            let crossed = !Beta.shared.flags.crossLanguageOptions ? banked : crossLanguageOptions(banked, item, system, &rng)
            current = crossed
            tally.record(crossed.kind, key: "\(i)")
        }
        if let ex = current, !SilentDeck.shows(ex.kind, spoken: ex.spoken != nil, silent: silent) {
            deferred += 1
            i += 1
            makeExercise()
            return
        }
        if let ex = current, SilentDeck.chorusAllowed(ex.kind) {
            if AudioPace.due(audioOffers) {
                let lead = VoiceLine(lang: ex.answerLang, text: ex.kind == .intro ? ex.answer : item.form(ex.answerLang) ?? "")
                chorus = AudioPace.chorus(lead: lead, targets: system.targets, root: system.root, form: item.form)
            }
            audioOffers += 1
        }
        if current != nil {
            let streak = langStreak(store)
            Beta.shared.wordSeen(entry.lang, entry.itemId, stage: entry.stage.rawValue, streak: streak)
            if !chorus.isEmpty { Beta.shared.wordsHeard(chorus.map(\.lang), entry.itemId, stage: entry.stage.rawValue, streak: streak) }
        }
        currentKey = "\(i)-\(entry.itemId)-\(entry.lang)-\(entry.stage.rawValue)"
        cardStart = .now
    }

    static func clock() -> Date {
        #if DEBUG
        DrillProbe.shared.time()
        #else
        Date()
        #endif
    }

    func done(_ results: [ExerciseResult]) {
        #if DEBUG
        for r in results { DrillProbe.shared.record("rated:\(r.rating)") }
        #endif
        guard let q = queue, i < q.count else { return }
        LangVoice.shared.hush()
        let entry = q[i]
        if entry.stage == .letter && current?.kind == .intro {
            makeExercise()
            return
        }
        var next = q
        let sentenceId = current?.sentenceId
        let apply = {
            for r in results { store.grade(systemId, lang: r.lang, itemId: entry.itemId, rating: r.rating) }
            if let sid = sentenceId { for r in results { store.grade(systemId, lang: r.lang, itemId: SessionMix.sentenceItemId(sid), rating: r.rating, counted: false) } }
        }
        if !results.isEmpty {
            let before = store.state(systemId)
            DailyLedger.shared.charge(newWords: results.filter { !before.cards.started(cardId($0.lang, entry.itemId)) }.count, cards: results.count)
        }
        let ms = Int(Date.now.timeIntervalSince(cardStart) * 1000)
        let streak = langStreak(store)
        for r in results { Beta.shared.answered("lang:\(r.lang)", correct: r.rating > 1, ms: ms, kind: current?.kind.rawValue ?? "", streak: streak) }
        if !results.isEmpty {
            reminders.noteStudy()
            if gate.guest && !store.guestMayStudy(systemId) { gate.require(apply) } else { apply() }
        }
        for r in results where r.rating == 1 {
            next = requeueAfterMiss(next, i, QueueEntry(itemId: entry.itemId, lang: r.lang, stage: entry.stage == .letter ? .letter : .review))
        }
        met += SessionTally.met(answered: results.count, kind: current?.kind)
        graded += results.count
        correct += results.filter { $0.rating > 1 }.count
        queue = next
        i += 1
        makeExercise()
    }

    func progressBar(_ total: Int) -> some View {
        HStack(spacing: 10) {
            ProgressView(value: Double(i), total: Double(total)).tint(PL.malachite)
                .accessibilityIdentifier("lesson-progress")
            Text("\(i + 1)/\(total)").font(PL.text(12, .semibold)).foregroundStyle(PL.inkDim).monospacedDigit()
        }
    }

    @ViewBuilder
    func content(_ system: LangSystem, _ corpus: LangCorpus, _ queue: [QueueEntry]) -> some View {
        let state = store.state(systemId)
        if limited {
            ScrollView { DailyLimitCard(place: "lesson").padding(PL.Space.s4).frame(maxWidth: 520) }.frame(maxWidth: .infinity)
        } else if queue.isEmpty {
            if band?.holiday == true {
                StateMessage(title: "Nothing due", detail: "No holiday words are ready to study.", retry: nil)
            } else if band != nil {
                StateMessage(title: "Nothing due", detail: "No words from this band are ready to study.", retry: nil)
            } else {
                StateMessage(title: "Nothing due", detail: "You have met today's new words in every language of this set. Come back tomorrow.", retry: nil)
            }
        } else if (i >= queue.count || current == nil) && SilentDeck.onlySound(graded: graded, deferred: deferred) {
            VStack(spacing: PL.Space.s4) {
                PLArtView(.scriptKo).frame(width: 70).padding(PL.Space.s3).background(PL.tyrian, in: .rect(cornerRadius: PL.Radius.md))
                Text("Every card left needs sound").font(PL.heading.font())
                Text("Silent mode saved \(deferred) listening cards for later. Their schedule waits until you hear them.")
                    .font(PL.body.font()).foregroundStyle(PL.inkDim).multilineTextAlignment(.center)
                Button("Turn off silent mode") {
                    silent = false
                    deferred = 0
                    i = 0
                    makeExercise()
                }
                .buttonStyle(.pl(.primary))
            }
            .padding(PL.Space.s5)
        } else if let input, i < queue.count, let choice = input.due(answered: i) {
            VStack(spacing: 0) {
                progressBar(queue.count)
                    .padding(.horizontal, PL.Space.s4)
                    .padding(.vertical, PL.Space.s1)
                    .frame(maxWidth: 640)
                GeometryReader { outer in
                    ScrollView {
                        InputStageView(choice: choice, lang: input.lang, viewport: outer.size, gloss: { input.itemId($0).flatMap { corpus.byId[$0]?.gloss } }) { rows, seconds in
                            store.log(input.finish(rows, seconds: seconds))
                            inputTick += 1
                        }
                        .id("input-\(i)-\(inputTick)")
                        .padding(PL.Space.s4)
                        .frame(maxWidth: 640)
                        .frame(maxWidth: .infinity)
                    }
                }
                .coordinateSpace(name: InputStageView.space)
            }
        } else if i >= queue.count || current == nil {
            FitPage(center: true) {
                let gap = vertical == .compact ? 10.0 : 16.0
                let columns = vertical == .compact ? AnyLayout(HStackLayout(alignment: .center, spacing: 24)) : AnyLayout(VStackLayout(spacing: gap))
                columns {
                    VStack(spacing: gap) {
                        PLGlyphView(.check, size: 44).foregroundStyle(PL.malachite)
                            .frame(width: 76, height: 76)
                            .onAppear {
                                haptic(true)
                                endInput()
                                Beta.shared.studyEnded("lang:\(system.targets.joined(separator: ","))", graded: graded, correct: correct)
                                FirstLesson.mark(graded: graded)
                                if let band, band.holiday { TodayPlanStore.shared.finish(TodayActivity.holiday(band.lang).id) }
                            }
                        Text("Session done").font(PL.script(30, .bold))
                        SessionTally(correct: correct, graded: graded, met: met, xp: Int(state.xp - xpStart), streak: langStreak(store))
                            .foregroundStyle(PL.inkDim)
                            .monospacedDigit()
                        StudyLeaveLink()
                        if vertical == .compact {
                            FeedbackLink()
                            ShareObjectButton(sessionShare(system, corpus, langStreak(store)), wide: true)
                        }
                    }
                    .frame(maxWidth: .infinity)
                    VStack(spacing: gap) {
                        if vertical != .compact {
                            FeedbackLink()
                            ShareObjectButton(sessionShare(system, corpus, langStreak(store)), wide: true)
                        }
                        Button("Next lesson") {
                            let now = Date().timeIntervalSince1970 * 1000
                            let planned = band.map { bandQueue($0, system, corpus, state, now: now) }
                                ?? SessionMix.session(system, corpus, state, now: now, freq: frequency(system), writing: WritingMode.queue(system, state, now: now, corpus: corpus), heritage: HeritageMode.on(systemId))
                            self.queue = budgeted(InputExperiment.withoutHeldOut(planned, corpus: corpus, sets: StudyConfig.heldOut(system.targets)), state, now: now)
                            tally = SoundTally()
                            i = 0
                            graded = 0
                            met = 0
                            correct = 0
                            xpStart = state.xp
                            makeExercise()
                            loadInput(system)
                        }
                        .buttonStyle(D8Primary())
                        ForEach(NextLesson.otherSets(after: system.id, systems: store.systems, lastStudyDay: { store.state($0).lastStudyDay })) { other in
                            Button {
                                path.replaceTop(with: LangRoute.study(other.id))
                            } label: {
                                Label(other.title, systemImage: "arrow.right").lineLimit(1).minimumScaleFactor(0.7)
                            }
                            .buttonStyle(PLOption(align: .center))
                        }
                        Button("See progress") {
                            path.replaceTop(with: LangRoute.system(system.id))
                        }
                        .buttonStyle(PLOption(align: .center))
                    }
                    .frame(maxWidth: .infinity)
                }
                .padding(vertical == .compact ? 8 : 24)
            }
            #if DEBUG
            .task {
                guard ProcessInfo.processInfo.arguments.contains("-tapNextSet"), !Self.tappedNextSet else { return }
                guard let other = NextLesson.otherSets(after: system.id, systems: store.systems, lastStudyDay: { store.state($0).lastStudyDay }).first else { return }
                Self.tappedNextSet = true
                try? await Task.sleep(for: .seconds(3))
                path.replaceTop(with: LangRoute.study(other.id))
            }
            #endif
            .modifier(EnjoyPrompt(streak: langStreak(store), graded: graded, correct: correct))
        } else if let ex = current {
            let maps = readingMaps(ex, corpus)
            let page = VStack(alignment: .leading, spacing: 12) {
                progressBar(queue.count)
                ExerciseView(ex: ex, readings: readings, reading: { form, lang in maps[lang]?[form] }, onDone: done,
                             flagNamed: { store.showsFlagName(systemId, lang: $0) },
                             onSlip: { store.recordFlagMiss(systemId, lang: $0) },
                             onMatch: { assign in
                                 let rated = store.gradeMatchFlags(systemId, ex.pairs ?? [], assign)
                                 done(rated.compactMap { r in r.rating.map { ExerciseResult(lang: r.lang, rating: $0) } })
                             },
                             chorus: chorus, now: Self.clock)
                    .environment(\.phraseSheets, true)
                    .id(currentKey)
            }
            .padding(.horizontal, 16)
            .padding(.top, 4)
            .padding(.bottom, 12)
            .frame(maxWidth: 900, alignment: .top)
            .frame(maxWidth: .infinity)
            FitPage { page }
            #if DEBUG
            .overlay(alignment: .bottom) { DrillProbeLine() }
            #endif
            .toolbar {
                ToolbarItem(placement: .primaryAction) {
                    Menu {
                        Button("Skip this one", systemImage: "forward") {
                            LangVoice.shared.hush()
                            i += 1
                            makeExercise()
                        }
                        Toggle("Show readings and IPA", systemImage: "character.phonetic", isOn: $readings)
                        Toggle("Silent mode", isOn: $silent)
                        if let system = store.system(systemId), system.targets.contains(where: { !ScriptCourse.units($0, root: system.root).isEmpty }) {
                            Toggle("Learn the writing", systemImage: "character.textbox", isOn: Binding(get: { WritingMode.on(systemId) }, set: { UserDefaults.standard.set($0, forKey: WritingMode.key(systemId)) }))
                        }
                        if let system = store.system(systemId), system.targets.contains(where: { LangScript.alphabetUnit($0) != nil }) {
                            Toggle("Heritage mode: spell what you hear", systemImage: "pencil.and.scribble", isOn: Binding(get: { HeritageMode.on(systemId) }, set: { UserDefaults.standard.set($0, forKey: HeritageMode.key(systemId)) }))
                            ForEach(system.targets.filter { LangScript.alphabetUnit($0) != nil }, id: \.self) { l in
                                Button(LangScript.alphabetUnit(l)?.title ?? l, systemImage: "character.book.closed") { path.append(LangRoute.alphabet(systemId, l)) }
                            }
                        }
                    } label: {
                        Image(systemName: "ellipsis")
                    }
                    .accessibilityLabel("Session options")
                }
            }
        }
    }

    func sessionShare(_ system: LangSystem, _ corpus: LangCorpus, _ streak: Int) -> ShareObject {
        if graded > 0 { return .score(ShareScore(source: system.name, right: correct, total: graded, langs: system.targets, root: system.root, streak: streak)) }
        let learned = systemSummary(system, corpus, store.state(systemId), now: Date().timeIntervalSince1970 * 1000).started
        return .system(name: system.name, root: system.root, targets: system.targets, streak: streak, learned: learned)
    }

    func readingMaps(_ ex: Exercise, _ corpus: LangCorpus) -> [String: [String: Reading]] {
        var langs: Set<String> = [ex.answerLang, ex.lang, ex.promptLang]
        langs.formUnion((ex.optionLangs ?? [:]).values)
        langs.formUnion((ex.family ?? []).map(\.lang))
        langs.formUnion((ex.pairs ?? []).map(\.lang))
        var out: [String: [String: Reading]] = [:]
        for l in langs { out[l] = readingsByForm(corpus, l) }
        return out
    }

    #if DEBUG
    static let forcedKind: ExerciseKind? = {
        let args = ProcessInfo.processInfo.arguments
        guard let i = args.firstIndex(of: "-forceKind"), i + 1 < args.count else { return nil }
        return ExerciseKind(rawValue: args[i + 1])
    }()

    func forcedDrill(_ kind: ExerciseKind, _ system: LangSystem, pinned: String?) -> Exercise? {
        for lang in system.targets {
            let letters = ScriptCourse.units(lang, root: system.root).flatMap(\.letters).map(\.ch)
            var met = EngineState()
            for ch in letters { met.cards[LangScript.letterCardId(lang, ch)] = Card(state: "review") }
            for ch in pinned.map({ [$0] }) ?? shuffle(letters, &rng) {
                let id = LangScript.letterItemId(ch)
                let made = kind == .intro ? ScriptCourse.intro(lang, system.root, id) : ScriptCourse.drill(kind, lang, system.root, id, &rng, state: met)
                if let made, made.kind == kind { return made }
            }
        }
        return nil
    }

    func forced(_ kind: ExerciseKind, _ system: LangSystem, _ corpus: LangCorpus) -> Exercise? {
        let letterArgs = ProcessInfo.processInfo.arguments
        let pinnedLetter = letterArgs.firstIndex(of: "-forceLetter").flatMap { $0 + 1 < letterArgs.count ? letterArgs[$0 + 1] : nil }
        if pinnedLetter != nil || [.letterSound, .blend, .minimalPair].contains(kind) { return forcedDrill(kind, system, pinned: pinnedLetter) }
        if kind == .letter, let l = system.targets.first(where: { LangScript.alphabetUnit($0) != nil }) {
            return letterExercise(l, system.root, rng.index(LangScript.alphabetUnit(l)!.letters.count), &rng)
        }
        if kind == .letter, let e = ScriptCourse.queue(system, EngineState(), now: 0).randomElement() {
            return ScriptCourse.exercise(e.lang, system.root, e.itemId, &rng)
        }
        let args = ProcessInfo.processInfo.arguments
        if kind == .intro, args.contains("-letterIntro"), let e = ScriptCourse.queue(system, EngineState(), now: 0).randomElement() {
            return ScriptCourse.intro(e.lang, system.root, e.itemId)
        }
        let pinned = args.firstIndex(of: "-forceItem").flatMap { $0 + 1 < args.count ? corpus.byId[args[$0 + 1]] : nil }
        for _ in 0..<4000 {
            let item = pinned ?? corpus.items[rng.index(corpus.items.count)]
            let lang = system.targets[rng.index(system.targets.count)]
            guard item.form(lang) != nil, item.form(system.root) != nil else { continue }
            if item.kind == .conj && item.conj[lang] == nil { continue }
            if item.kind == .gender && item.gender[lang] == nil { continue }
            if kind == .match {
                if let m = matchExercise(corpus, system, item, &rng) { return m }
                continue
            }
            var card = Card(state: rng.next() < 0.3 ? "relearning" : "review")
            card.reps = Double(rng.index(6))
            card.lapses = Double(rng.index(2))
            let made = exerciseFor(corpus, system, item, lang, kind == .intro ? nil : card, &rng, speech: true, afterIntro: false, level: 3, heritage: kind == .spellHeard)
            let banked = phraseBank(corpus, item, made, system.root, &rng)
            if banked.kind == kind { return crossLanguageOptions(banked, item, system, &rng) }
        }
        return nil
    }
    #endif
}

struct SessionTally: View {
    let correct: Int
    let graded: Int
    let met: Int
    let xp: Int
    let streak: Int

    var body: some View {
        line
    }

    enum Kind: Equatable { case score, met, streak }

    static func met(answered: Int, kind: ExerciseKind?) -> Int {
        answered == 0 && kind == .intro ? 1 : 0
    }

    static func kind(graded: Int, met: Int) -> Kind {
        graded > 0 ? .score : met > 0 ? .met : .streak
    }

    var line: Text {
        switch Self.kind(graded: graded, met: met) {
        case .score: Text("\(correct) of \(graded) right · +\(xp) xp · \(streak) day streak")
        case .met: Text("New words met: \(met) · \(streak) day streak")
        case .streak: Text("\(streak) day streak")
        }
    }
}

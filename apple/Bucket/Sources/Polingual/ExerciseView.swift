import BucketKit
import SwiftUI

struct ExerciseResult {
    let lang: String
    let rating: Rating
}

extension View {
    func exerciseCard(tight: Bool = false) -> some View {
        padding(tight ? 12 : 18)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(PL.card, in: .rect(cornerRadius: PL.Radius.xl))
            .overlay(RoundedRectangle(cornerRadius: PL.Radius.xl).stroke(PL.hairline2))
    }

    func langInput(_ lang: String) -> some View {
        environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
            #if os(iOS)
            .textInputAutocapitalization(.never)
            #endif
    }
}

struct ReadingLine: View {
    let reading: Reading?
    let on: Bool

    var body: some View {
        if on, let r = reading {
            let parts = [r.kana, r.roman, r.ipa.map { "/\($0)/" }].compactMap { $0 }.filter { !$0.isEmpty }
            if !parts.isEmpty { Text(parts.joined(separator: " · ")).font(PL.text(12)).foregroundStyle(PL.inkDim) }
        }
    }
}

struct OptionButton: View {
    let text: String
    let lang: String
    let reading: Reading?
    var selected = false
    var tall = false
    var glyph = false
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            VStack(alignment: tall ? .center : .leading, spacing: 2) {
                Text(text).font(glyph ? .largeTitle.weight(.bold) : nil).multilineTextAlignment(tall ? .center : .leading).lineLimit(tall ? 2 : nil).minimumScaleFactor(tall ? 0.6 : 1)
                if let r = readingText(reading) { Text(r).font(PL.text(12)).foregroundStyle(PL.inkDim) }
            }
            .padding(.vertical, 10)
            .frame(maxWidth: tall ? .infinity : nil, minHeight: tall ? 72 : nil)
        }
        .buttonStyle(PLOption(selected: selected))
        .environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
        .accessibilityLabel("\(text), \(langName(lang))")
        .accessibilityAddTraits(selected ? .isSelected : [])
    }
}

struct ExerciseView: View {
    @Environment(LangStore.self) private var langs
    @Environment(\.phraseSheets) private var phraseSheets
    @Environment(\.dynamicTypeSize) private var type
    let ex: Exercise
    let readings: Bool
    let reading: (String, String) -> Reading?
    let onDone: ([ExerciseResult]) -> Void
    var flagNamed: (String) -> Bool = { _ in true }
    var onSlip: (String) -> Void = { _ in }
    var onMatch: (([String: String]) -> Void)?
    var chorus: [VoiceLine] = []
    var now: () -> Date = { Date() }

    @State private var selected: String?
    @State private var picked: String?
    @State private var typed = ""
    @State private var verdict: Verdict?
    @State private var heard: String?
    @State private var listening = false
    @State private var assign: [String: String] = [:]
    @State private var holding: String?
    @State private var matchDone = false
    @State private var drillAnswered = false
    @State private var built: [Int] = []
    @State private var started = Date()
    @State private var autoFocused = false
    @FocusState private var focused: Bool
    @Environment(\.verticalSizeClass) private var vertical
    var sideways: Bool { vertical == .compact }
    var columns: AnyLayout { sideways ? AnyLayout(HStackLayout(alignment: .top, spacing: 20)) : AnyLayout(VStackLayout(alignment: .leading, spacing: 14)) }

    var accepted: [String] { ex.accept ?? [ex.answer] }
    var answered: Bool { ex.kind == .intro || picked != nil || verdict != nil || matchDone || drillAnswered }
    var slow: Bool { DrillSelection.slow(started: started, now: now()) }
    var reportable: Bool { answered || [.letter, .letterSound, .minimalPair, .blend].contains(ex.kind) }
    var targetName: String { langName(ex.lang) }

    func finish(_ ok: Bool, _ v: Verdict? = nil) {
        onDone([ExerciseResult(lang: ex.lang, rating: v.map { verdictRating($0, hesitated: slow) } ?? (ok ? (slow ? 2 : 3) : 1))])
    }

    func finishChoice(_ picked: String) {
        let grade = choiceGrade(ex, picked: picked, slow: slow)
        if let slip = grade.slip { onSlip(slip) }
        onDone([ExerciseResult(lang: ex.lang, rating: grade.rating)])
    }

    func r(_ form: String, _ lang: String) -> Reading? { readings ? reading(form, lang) : nil }

    var completed: Bool { verdict != nil || picked != nil || matchDone }

    var headerText: String {
        let level = ex.level.flatMap { Lang.levelLabel[Int($0)] }.map { " · \($0)" } ?? ""
        let letter = ex.itemId == LangScript.letterItemId(ex.answer)
        let character = letter && ScriptCourse.isCharacter(ex.lang, ex.answer)
        let label = switch ex.kind {
        case .letter: character ? String(localized: "find the character") : ScriptCourse.isTone(ex.lang, ex.answer) ? String(localized: "find the tone") : String(localized: String.LocalizationValue(ex.kind.label))
        case .intro where ex.spoken != nil: String(localized: "hear the difference")
        case .intro where letter: character ? String(localized: "new character") : ex.lang == "zh" ? String(localized: "new sound") : String(localized: "new letter")
        default: String(localized: String.LocalizationValue(ex.kind.label))
        }
        return ex.kind == .match ? "\(ex.prompt) · \(label)\(level)" : "\(label)\(level)"
    }

    var body: some View {
        VStack(alignment: .leading, spacing: sideways ? 8 : 16) {
            if type.isAccessibilitySize {
                WrongTranslationLink(subject: ReportSubject(ex, surface: "card"), visible: reportable, wraps: true)
                    .frame(maxWidth: .infinity, alignment: .trailing)
            }
            if !compactTyping { CardHeader(lang: ex.kind == .match ? nil : ex.lang, text: headerText, flagSize: sideways ? 34 : 64) }
            if completed, !RootGloss.letterKinds.contains(ex.kind), let gloss = RootGloss.text(ex, langs.corpus) {
                RootGlossLine(lang: ex.root, text: gloss)
            }
            switch ex.kind {
            case .intro where ex.spoken != nil: PairMeet(ex: ex) { onDone([]) }
            case .intro: intro
            case .letter where letterSound != nil: LetterQuiz(ex: ex, sound: letterSound!, say: letterSay!, onDone: drillDone, onReveal: { drillAnswered = true }, asks: false)
            case .letterSound where letterSound != nil: LetterSoundDrill(ex: ex, sound: letterSound!, say: letterSay!, now: now, onDone: checkedDrillDone)
            case .minimalPair: PairDrill(ex: ex, now: now, onDone: checkedDrillDone)
            case .blend: BlendDrill(ex: ex, onDone: drillDone)
            case .match: match
            case .wordbank: wordbank
            default:
                if compactTyping { typingRow } else { standard }
            }
        }
        .exerciseCard(tight: sideways)
        .overlay(alignment: .topTrailing) {
            if !type.isAccessibilitySize {
                WrongTranslationLink(subject: ReportSubject(ex, surface: "card"), visible: reportable).padding(8)
            }
        }
        .wordTaps(reveal: answered, card: phraseSheets ? ex : nil)
        .onAppear {
            #if DEBUG
            if ProcessInfo.processInfo.arguments.contains("-pickWrong") {
                picked = ex.options?.first { !accepted.contains($0) }
                if ex.options == nil { verdict = .wrong; typed = "xyz" }
                if ex.kind == .match, let pairs = ex.pairs {
                    let langs = pairs.map(\.lang)
                    assign = Dictionary(uniqueKeysWithValues: zip(langs, langs.dropFirst() + langs.prefix(1)))
                    matchDone = true
                }
            }
            #endif
            started = now()
            if ex.kind == .listen || ex.kind == .typeHeard || ex.kind == .spellHeard { LangVoice.shared.speak(ex.prompt, ex.promptLang, kind: .auto) }
            if let say = letterSay, ex.kind != .letterSound { LangVoice.shared.speak(say, ex.lang, kind: .auto) } else if ex.kind == .intro { LangVoice.shared.speakTogether(chorus, kind: .auto, intro: true) }
        }
    }

    func drillDone(_ right: Bool, _ helped: Bool) {
        onDone([ExerciseResult(lang: ex.lang, rating: DrillSelection.rating(right: right, helped: helped, slow: slow))])
    }

    func checkedDrillDone(_ right: Bool, _ excluded: TimeInterval) {
        let slow = DrillSelection.slow(started: started, now: now(), excluded: excluded)
        onDone([ExerciseResult(lang: ex.lang, rating: DrillSelection.rating(right: right, helped: false, slow: slow))])
    }

    var letterSound: LetterSound? { ex.itemId == LangScript.letterItemId(ex.answer) ? LetterSounds.lookup(ex.lang, ex.answer) : nil }
    var letterSay: String? { letterSound.map { LetterSounds.spoken(ex.lang, $0) } }

    @ViewBuilder var intro: some View {
        if let s = letterSound, let say = letterSay {
            LetterMeet(ex: ex, sound: s, say: say) { onDone([]) }
        } else {
            columns {
                WordTile(word: ex.answer, lang: ex.answerLang, reading: readings ? ex.answerReading : nil, size: sideways ? 170 : 190)
                    .overlay(alignment: .topTrailing) {
                        ShareObjectButton(.tile(form: ShareForm(lang: ex.answerLang, form: ex.answer), gloss: ex.prompt, reading: readings ? readingText(ex.answerReading) : nil))
                    }
                VStack(spacing: 12) {
                    PhraseWords(text: ex.answer, lang: ex.answerLang)
                    Text(tapText(ex.prompt, ex.promptLang, color: PL.inkDim)).font(PL.text(15)).frame(maxWidth: .infinity)
                    Notes(ex: ex, showNote: true, readings: readings)
                    Button("Got it") { onDone([]) }.buttonStyle(D8Primary())
                }
            }
        }
    }

    var match: some View {
        let pairs = ex.pairs ?? []
        let langs = pairs.map(\.lang)
        let placed = Set(assign.keys)
        return columns {
            HStack(alignment: .top, spacing: 10) {
                ForEach(langs, id: \.self) { l in
                    let owner = assign.first { $0.value == l }?.key
                    let word = owner.flatMap { k in pairs.first { $0.lang == k }?.word }
                    let ok = owner == l
                    let truth = pairs.first { $0.lang == l }?.word ?? ""
                    Button {
                        if matchDone {
                            LangVoice.shared.speak(truth, l)
                            return
                        }
                        guard let h = holding else { return }
                        assign = assign.filter { $0.value != l }
                        assign[h] = l
                        holding = nil
                        tap()
                    } label: {
                        VStack(spacing: 6) {
                            FlagTile(lang: l, size: 64)
                                .overlay(alignment: .topTrailing) {
                                    if matchDone {
                                        Image(systemName: ok ? "checkmark" : "xmark").font(PL.text(12, .heavy)).foregroundStyle(.white)
                                            .frame(width: 24, height: 24).background(ok ? PL.malachite : PL.vermilion, in: .circle).offset(x: 7, y: -7)
                                    }
                                }
                            if flagNamed(l) || matchDone { Text(langName(l)).font(PL.text(12, .bold)).foregroundStyle(PL.inkDim) }
                            Text(word ?? " ").font(PL.wordFont(16)).strikethrough(matchDone && !ok, color: PL.vermilion)
                                .foregroundStyle(matchDone ? (ok ? PL.malachite : PL.inkDim) : PL.ink).lineLimit(1).minimumScaleFactor(0.6)
                            if matchDone && !ok { Text(truth).font(PL.wordFont(16)).foregroundStyle(PL.malachite).lineLimit(1).minimumScaleFactor(0.6) }
                            if matchDone && LangVoice.shared.canSpeak(truth, l) {
                                Image(systemName: "speaker.wave.2.fill").font(PL.text(13)).foregroundStyle(PL.inkDim)
                            }
                        }
                        .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("\(langName(l))\(word.map { ", holds \($0)" } ?? "")\(matchDone ? (ok ? ", right" : ", wrong, the answer is \(truth)") : "")")
                    .accessibilityHint(matchDone ? String(localized: "Plays the word") : "")
                }
            }
            VStack(alignment: .leading, spacing: 14) {
                if matchDone {
                    Notes(ex: ex, showNote: false, readings: readings)
                    Button("Continue") {
                        if let onMatch { onMatch(assign) } else { onDone(gradeMatch(pairs, assign).map { ExerciseResult(lang: $0.lang, rating: $0.correct ? 3 : 1) }) }
                    }
                    .buttonStyle(D8Primary())
                } else {
                    LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 10), count: sideways ? 2 : 1), spacing: 10) {
                        ForEach(pairs.filter { !placed.contains($0.lang) }, id: \.lang) { p in
                            OptionButton(text: p.word, lang: p.lang, reading: nil, selected: holding == p.lang) { holding = p.lang; tap() }
                        }
                    }
                    Button("Check") {
                        matchDone = true
                        haptic(gradeMatch(pairs, assign).allSatisfy(\.correct))
                        LangVoice.shared.speakTogether(chorus, intro: true)
                    }
                        .buttonStyle(D8Primary())
                        .disabled(assign.count < pairs.count)
                }
            }
        }
    }

    var wordbank: some View {
        let tokens = ex.tokens ?? []
        let answerText = joinTokens(built.map { tokens[$0] }, ex.lang)
        return columns {
            VStack(alignment: .leading, spacing: 14) {
                SentencePrompt(text: ex.prompt, lang: ex.promptLang)
                FlowLayout(spacing: 8) {
                    ForEach(Array(built.enumerated()), id: \.offset) { k, ti in
                        Button(tokens[ti]) { built.remove(at: k) }
                            .buttonStyle(PLOption())
                            .fixedSize()
                            .disabled(verdict != nil)
                    }
                }
                .frame(maxWidth: .infinity, minHeight: 54, alignment: .topLeading)
                .overlay(alignment: .bottom) { Rectangle().fill(PL.hairline2).frame(height: 2) }
                .environment(\.layoutDirection, Lang.isRTL(ex.lang) ? .rightToLeft : .leftToRight)
            }
            VStack(alignment: .leading, spacing: 14) {
                if verdict == nil {
                    FlowLayout(spacing: 8) {
                        ForEach(Array(tokens.enumerated()), id: \.offset) { ti, t in
                            Button(t) { built.append(ti) }
                                .buttonStyle(PLOption())
                                .fixedSize()
                                .disabled(built.contains(ti))
                                .opacity(built.contains(ti) ? 0.25 : 1)
                        }
                    }
                    .environment(\.layoutDirection, Lang.isRTL(ex.lang) ? .rightToLeft : .leftToRight)
                    Button("Check") { verdict = judgeTyped(answerText, accepted, ex.lang) }
                        .buttonStyle(D8Primary())
                        .disabled(built.isEmpty)
                } else if let verdict {
                    Answered(ex: ex, ok: verdict != .wrong, verdict: verdict, given: answerText, reading: r(ex.answer, ex.answerLang)) { finish(verdict != .wrong, verdict) }
                }
            }
        }
    }

    var typedKind: Bool { Self.typed(ex, speech: LangListener.shared.supported, heard: heard) }

    static func typed(_ ex: Exercise, speech: Bool, heard: String?) -> Bool {
        ex.kind == .translate || ex.kind == .typeHeard || ex.kind == .spellHeard || (ex.kind == .conjugate && ex.options == nil) || (ex.kind == .speak && (!speech || heard == ""))
    }

    static func spokenArticle(_ article: String, _ ex: Exercise) -> String {
        "\(article)\(ex.cloze?.after ?? "")"
    }

    static func choiceKeys(_ ex: Exercise, speech: Bool, heard: String?) -> Bool {
        ex.options != nil && !typed(ex, speech: speech, heard: heard)
    }

    func judgeAnswer(_ s: String) -> Verdict {
        ex.kind == .spellHeard ? LangScript.judgeSpelled(s, accepted, ex.answerLang) : judgeTyped(s, accepted, ex.answerLang)
    }

    func optionLang(_ o: String) -> String { ex.optionLangs?[o] ?? ex.answerLang }

    var standard: some View {
        let mc = Self.choiceKeys(ex, speech: LangListener.shared.supported, heard: heard)
        let sameLangReadings = ex.kind != .gender && ex.kind != .conjugate
        let prompt = Prompt(ex: ex, readings: readings, cousins: { l in r(ex.family?.first { $0.lang == l }?.word ?? "", l) }, answered: picked != nil || verdict != nil)
        let answers = VStack(alignment: .leading, spacing: 14) {
            if mc, let options = ex.options {
                if let picked {
                    VStack(spacing: 8) {
                        ForEach(sideways ? options.filter { accepted.contains($0) || $0 == picked } : options, id: \.self) { o in
                            AnswerRow(word: o, lang: optionLang(o), state: accepted.contains(o) ? .right : o == picked ? .wrong : .other,
                                      flag: ex.optionLangs != nil || accepted.contains(o), reading: sameLangReadings ? r(o, optionLang(o)) : nil,
                                      say: ex.kind == .gender ? Self.spokenArticle(o, ex) : nil,
                                      foreign: optionLang(o) != ex.answerLang, meaning: ex.optionLangs == nil ? ex.optionMeanings?[o] : nil, meaningLang: ex.root)
                        }
                    }
                    Notes(ex: ex, showNote: !accepted.contains(picked) || ex.kind == .conjugate || ex.kind == .gender, readings: readings)
                    Button("Continue") { finishChoice(picked) }
                        .buttonStyle(D8Primary())
                        .keyboardShortcut(.defaultAction)
                        .onAppear { haptic(accepted.contains(picked)) }
                } else {
                    let row = ex.kind == .gender && options.count <= 3
                    let cols = row ? Array(repeating: GridItem(.flexible(), spacing: 10), count: options.count) : sideways || ex.kind == .letter ? [GridItem(.flexible(), spacing: 10), GridItem(.flexible())] : [GridItem(.flexible())]
                    if ex.optionLangs != nil {
                        Text("Some options are from other languages. Pick the right answer in \(targetName).")
                            .font(PL.text(15)).foregroundStyle(PL.inkDim)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    LazyVGrid(columns: cols, spacing: 10) {
                        ForEach(Array(options.enumerated()), id: \.element) { k, o in
                            OptionButton(text: o, lang: optionLang(o), reading: nil, selected: selected == o, tall: sideways || ex.kind == .letter, glyph: ex.kind == .letter) { selected = o; tap() }
                                .optionKey(k)
                        }
                    }
                    if ex.kind == .gender { ArticleKey(lang: ex.lang) }
                    Button("Check") { picked = selected }
                        .buttonStyle(D8Primary())
                        .disabled(selected == nil)
                        .keyboardShortcut(.defaultAction)
                }
            }
            if ex.kind == .speak && !typedKind && verdict == nil {
                if listening {
                    Text(LangListener.shared.live.isEmpty ? String(localized: "Listening…") : LangListener.shared.live)
                        .font(PL.script(20, .semibold))
                        .foregroundStyle(LangListener.shared.live.isEmpty ? PL.inkDim : PL.ink)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .contentTransition(.opacity)
                }
                Button {
                    if listening { LangListener.shared.stop() } else { Task { await micTry() } }
                } label: {
                    Label(listening ? String(localized: "Stop") : String(localized: "Speak"), systemImage: listening ? "stop.fill" : "mic.fill")
                }
                .buttonStyle(D8Primary())
                Button("Type instead") { heard = "" }.buttonStyle(PlainLink())
            }
            if typedKind && verdict == nil {
                answerField
                checkTyped
            }
            if let verdict {
                Answered(ex: ex, ok: verdict != .wrong, verdict: verdict, given: ex.kind == .speak ? heard : typed, reading: r(ex.lang == ex.answerLang ? ex.answer : ex.prompt, ex.lang)) { finish(verdict != .wrong, verdict) }
            }
        }
        return columns {
            prompt.frame(maxWidth: sideways ? .infinity : nil)
            answers.frame(maxWidth: sideways ? .infinity : nil)
        }
    }

    var compactTyping: Bool { Self.compactTyping(sideways: sideways, typing: typedKind, verdict: verdict) }

    static func compactTyping(sideways: Bool, typing: Bool, verdict: Verdict?) -> Bool {
        sideways && typing && verdict == nil
    }

    var answerField: some View {
        TextField(ex.kind == .typeHeard ? "Type what you hear" : ex.kind == .spellHeard ? "Spell it in its own script" : "Your answer", text: $typed)
            .font(PL.script(18, .semibold))
            .foregroundStyle(PL.ink)
            .padding(.horizontal, 16)
            .frame(minHeight: 52)
            .background(PL.card, in: .rect(cornerRadius: PL.Radius.md))
            .overlay { RoundedRectangle(cornerRadius: PL.Radius.md).strokeBorder(PL.paper3, lineWidth: 2) }
            .autocorrectionDisabled()
            .langInput(ex.answerLang)
            .focused($focused)
            .onSubmit { if !typed.isEmpty { verdict = judgeAnswer(typed) } }
            .task {
                guard !autoFocused else { return }
                do { try await Task.sleep(for: .milliseconds(350)) } catch { return }
                autoFocused = true
                focused = true
            }
    }

    var checkTyped: some View {
        Button("Check") { verdict = judgeAnswer(typed) }
            .buttonStyle(D8Primary())
            .disabled(typed.trimmingCharacters(in: .whitespaces).isEmpty)
    }

    var typingRow: some View {
        HStack(spacing: 12) {
            TypingPrompt(ex: ex).frame(maxWidth: 220)
            answerField
            checkTyped.frame(width: 110)
        }
    }

    func micTry() async {
        listening = true
        let alts = await LangListener.shared.listenOnce(ex.answerLang)
        listening = false
        if alts.isEmpty {
            heard = ""
            return
        }
        let rank: (Verdict) -> Int = { $0 == .exact ? 0 : $0 == .close ? 1 : 2 }
        let best = alts.map { judgeTyped($0, accepted, ex.answerLang) }.sorted { rank($0) < rank($1) }[0]
        heard = alts[0]
        verdict = best
    }
}

func tap() {
    #if os(iOS)
    UIImpactFeedbackGenerator(style: .light).impactOccurred()
    #endif
}

func haptic(_ ok: Bool) {
    #if os(iOS)
    UINotificationFeedbackGenerator().notificationOccurred(ok ? .success : .error)
    #endif
}

struct Answered: View {
    let ex: Exercise
    let ok: Bool
    let verdict: Verdict?
    let given: String?
    let reading: Reading?
    let onNext: () -> Void

    var body: some View {
        let target = ex.answerLang == ex.lang ? shownAnswer(ex) : ex.prompt
        VStack(alignment: .leading, spacing: 12) {
            if verdict == .close {
                Text("Close. Check the spelling and accents.").font(PL.text(15, .semibold)).foregroundStyle(PL.malachite)
            } else if !ok {
                (Text("Not quite. ") + Text(given.flatMap { $0.isEmpty ? nil : "You wrote \($0)." } ?? "")).font(PL.text(15, .semibold)).foregroundStyle(PL.vermilion)
            }
            AnswerRow(word: target, lang: ex.lang, state: .right, reading: reading)
            Notes(ex: ex, showNote: !ok || ex.kind == .conjugate || ex.kind == .gender)
            Button("Continue", action: onNext)
                .buttonStyle(D8Primary())
                .keyboardShortcut(.defaultAction)
        }
        .onAppear { haptic(ok) }
    }
}

struct Notes: View {
    let ex: Exercise
    let showNote: Bool
    var readings = true

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            FamilyLine(ex: ex, readings: readings)
            if ex.kind == .gender { ArticleKey(lang: ex.lang) }
            FalseFriendNote(ex: ex)
            if showNote, let note = ex.note, !note.isEmpty { Text(tapText(note, ex.root, color: PL.inkDim)).font(PL.text(12)) }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct ArticleKey: View {
    let lang: String

    static func gender(_ g: String) -> String {
        switch g {
        case "m": String(localized: "masculine")
        case "f": String(localized: "feminine")
        case "n": String(localized: "neuter")
        case "de": String(localized: "common")
        case "pl": String(localized: "plural")
        default: String(localized: "neuter")
        }
    }

    var body: some View {
        if let table = Lang.articles[lang] {
            Text(table.map { "\($0.1): \(String(localized: "the")), \(Self.gender($0.0))" }.joined(separator: " · "))
                .font(PL.text(12))
                .foregroundStyle(PL.inkDim)
                .frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}

struct FamilyLine: View {
    let ex: Exercise
    var readings = true

    var words: [LangWord] {
        if ex.kind == .match { return ex.pairs ?? [] }
        return (ex.family ?? []).filter { $0.lang != ex.lang && $0.lang != ex.root }
    }

    var sharedRoot: Bool {
        guard ex.kind == .match else { return true }
        return Set((ex.pairs ?? []).map(\.lang)).isSubset(of: (ex.family ?? []).map(\.lang))
    }

    var body: some View {
        let shown = words
        if !shown.isEmpty {
            VStack(alignment: .leading, spacing: 6) {
                Text(sharedRoot ? "SAME ROOT" : "IN EACH LANGUAGE").font(PL.text(11, .semibold)).foregroundStyle(PL.inkDim)
                FlowLayout(spacing: 8) {
                    ForEach(shown, id: \.self) { w in
                        HStack(spacing: 6) {
                            FlagTile(lang: w.lang, size: 20)
                            VStack(alignment: .leading, spacing: 0) {
                                Text(w.word).font(PL.text(15, .semibold)).foregroundStyle(PL.ink)
                                if readings, let r = readingText(w.reading) { Text(r).font(PL.text(11)).foregroundStyle(PL.inkDim) }
                            }
                            PlayButton(text: w.word, lang: w.lang, roomy: true)
                        }
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                        .background(PL.card, in: .rect(cornerRadius: PL.Radius.sm))
                        .overlay { RoundedRectangle(cornerRadius: PL.Radius.sm).strokeBorder(PL.paper3, lineWidth: 1.5) }
                        .accessibilityElement(children: .combine)
                        .fixedSize()
                    }
                }
            }
        }
    }
}

struct FalseFriendNote: View {
    let ex: Exercise

    var body: some View {
        if let f = ex.falseFriend {
            Text("False friend: \(f.word) means \(f.means). It looks like English \(f.looksLike).\(f.crossWith.map { " \(langName($0.lang)) \($0.word) means \($0.means)." } ?? "")")
                .font(PL.text(12))
                .foregroundStyle(PL.ink.opacity(0.8))
        }
    }
}

func shownAnswer(_ ex: Exercise) -> String {
    if ex.kind == .gender { return "\(ex.answer)\(ex.cloze?.after ?? "")" }
    if ex.kind == .conjugate { return (ex.person ?? "").hasSuffix("'") ? "\(ex.person ?? "")\(ex.answer)" : "\(ex.person ?? "") \(ex.answer)" }
    return ex.answer
}

struct SentencePrompt: View {
    let text: String
    let lang: String
    @Environment(\.phraseRoot) private var phraseRoot

    var body: some View {
        Text(tapText(text, lang, phrase: WordTaps.phrase(text, lang: lang, root: phraseRoot))).font(PL.script(22, .semibold)).multilineTextAlignment(.center).frame(maxWidth: .infinity)
    }
}

struct AskWord: View {
    let word: String
    let lang: String
    let sub: LocalizedStringKey?
    @ScaledMetric(relativeTo: .body) private var typeScale: CGFloat = 1
    @Environment(\.phraseRoot) private var phraseRoot

    var body: some View {
        VStack(spacing: 4) {
            Text(tapText(word, lang, phrase: WordTaps.phrase(word, lang: lang, root: phraseRoot)))
                .font(PL.script(D8Fit.promptFont(word, full: 46, typeScale: typeScale), .bold)).multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
            if let sub { Text(sub).font(PL.script(20, .semibold)).foregroundStyle(PL.inkDim).multilineTextAlignment(.center) }
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 8)
    }
}

struct TypingPrompt: View {
    let ex: Exercise
    @ScaledMetric(relativeTo: .body) private var typeScale: CGFloat = 1
    @Environment(\.phraseRoot) private var phraseRoot

    var body: some View {
        switch ex.kind {
        case .typeHeard, .spellHeard:
            WordTile(word: LangVoice.shared.canSpeak(ex.prompt, ex.promptLang) ? nil : ex.prompt, lang: ex.promptLang, reading: nil, size: 54, speakText: ex.prompt)
        case .conjugate:
            line(ex.prompt, ex.lang, "\(ex.person ?? "") ______")
        case .speak:
            line(ex.prompt, ex.promptLang, String(localized: "say it in \(langName(ex.lang))"))
        default:
            line(ex.prompt, ex.promptLang, String(localized: "in \(langName(ex.lang))"))
        }
    }

    func line(_ word: String, _ lang: String, _ sub: String) -> some View {
        VStack(spacing: 2) {
            Text(tapText(word, lang, phrase: WordTaps.phrase(word, lang: lang, root: phraseRoot)))
                .font(PL.script(D8Fit.promptFont(word, full: 22, width: 220, typeScale: typeScale), .bold)).multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
            Text(sub).font(PL.text(15)).foregroundStyle(PL.inkDim).lineLimit(1).minimumScaleFactor(0.7)
        }
        .frame(maxWidth: .infinity)
    }
}

struct Prompt: View {
    @Environment(\.verticalSizeClass) private var vertical
    @Environment(\.phraseRoot) private var phraseRoot
    let ex: Exercise
    let readings: Bool
    let cousins: (String) -> Reading?
    var answered = false

    var body: some View {
        let name = langName(ex.lang)
        switch ex.kind {
        case .cloze:
            VStack(spacing: 6) {
                if let c = ex.cloze {
                    let phrase = WordTaps.gapPhrase(before: c.before, answer: ex.answer, after: c.after, revealed: answered, lang: ex.lang, root: phraseRoot)
                    (Text(tapText(c.before, ex.lang, phrase: phrase)) + Text("______").foregroundStyle(PL.inkDim) + Text(tapText(c.after, ex.lang, phrase: phrase)))
                        .font(PL.script(22, .semibold)).multilineTextAlignment(.center)
                }
                Text(tapText(ex.prompt, ex.promptLang, color: PL.inkDim)).font(PL.text(15))
            }
            .frame(maxWidth: .infinity)
        case .listen, .typeHeard, .spellHeard:
            VStack(spacing: 10) {
                let seen = answered || ex.showsScriptWithSound
                WordTile(word: seen || !LangVoice.shared.canSpeak(ex.prompt, ex.promptLang) ? ex.prompt : nil, lang: ex.promptLang, reading: seen && readings ? ex.promptReading : nil, size: vertical == .compact ? 100 : 140, speakText: ex.prompt)
                if answered { PhraseWords(text: ex.prompt, lang: ex.promptLang) }
                if answered, let meaning = ex.meaning {
                    Text(tapText(meaning, ex.root, color: PL.inkDim))
                        .font(PL.script(18, .semibold))
                        .multilineTextAlignment(.center)
                        .lineLimit(2).minimumScaleFactor(0.7)
                        .accessibilityIdentifier("heardMeaning")
                }
                if ex.kind == .listen { Text("Pick the meaning").font(PL.text(15)).foregroundStyle(PL.inkDim) }
            }
        case .gender:
            VStack(spacing: 4) {
                (Text("______ ").foregroundStyle(PL.inkDim) + Text(tapText(ex.prompt, ex.lang, phrase: WordTaps.phrase(ex.prompt, lang: ex.lang, root: phraseRoot)))).font(PL.script(28, .semibold))
                if let g = ex.promptReading?.roman { Text(g).font(PL.text(15)).foregroundStyle(PL.inkDim) }
            }
            .frame(maxWidth: .infinity)
        case .conjugate:
            VStack(spacing: 8) {
                WordTile(word: ex.prompt, lang: ex.lang, reading: nil, size: vertical == .compact ? 100 : 130)
                Text([ex.promptReading?.roman, ex.tense == "past" ? "past" : "present"].compactMap { $0 }.joined(separator: " · ")).font(PL.text(15)).foregroundStyle(PL.inkDim)
                (Text("\(ex.person ?? "") ") + Text("______").foregroundStyle(PL.inkDim)).font(PL.script(22, .semibold)).foregroundStyle(PL.ink)
            }
        case .falseFriend, .reverse:
            VStack(spacing: 10) {
                if D8Fit.wide(ex.prompt) {
                    WideTile(word: ex.prompt, lang: ex.lang, reading: readings ? ex.promptReading : nil, label: false)
                } else {
                    WordTile(word: ex.prompt, lang: ex.lang, reading: readings ? ex.promptReading : nil, size: vertical == .compact ? 120 : 160)
                }
                PhraseWords(text: ex.prompt, lang: ex.lang)
                Text("What does it mean?").font(PL.text(15)).foregroundStyle(PL.inkDim)
            }
        case .sentence:
            SentencePrompt(text: ex.prompt, lang: ex.promptLang)
        case .cognate:
            VStack(spacing: 12) {
                AskWord(word: ex.prompt, lang: ex.promptLang, sub: "its \(name) cousin")
                if let f = ex.family?.filter({ $0.lang != ex.lang && $0.lang != ex.root }), !f.isEmpty {
                    HStack(spacing: 10) {
                        ForEach(f.prefix(3), id: \.lang) { w in MiniTile(word: w.word, lang: w.lang, reading: readings ? cousins(w.lang) : nil) }
                        MiniTile(word: answered ? ex.answer : nil, lang: ex.lang, reading: answered && readings ? ex.answerReading : nil, dashed: true)
                    }
                }
            }
        case .speak:
            AskWord(word: ex.prompt, lang: ex.promptLang, sub: "say it in \(name)")
        default:
            AskWord(word: ex.prompt, lang: ex.promptLang, sub: "in \(name)")
        }
    }
}

extension View {
    func optionKey(_ index: Int) -> some View {
        modifier(OptionKey(index: index))
    }
}

struct OptionKey: ViewModifier {
    let index: Int

    func body(content: Content) -> some View {
        if index < 9 {
            content.keyboardShortcut(KeyEquivalent(Character(String(index + 1))), modifiers: [])
        } else {
            content
        }
    }
}

struct RootGlossLine: View {
    let lang: String
    let text: String
    @Environment(\.dynamicTypeSize) private var type
    @ScaledMetric(relativeTo: .body) private var typeScale: CGFloat = 1

    var body: some View {
        let large = type.isAccessibilitySize
        let size = PL.heading.size * 0.75
        let fit = large ? D8Fit.wordFont(text, size: size, floor: 11, width: 240, typeScale: typeScale) : size
        (large ? AnyLayout(VStackLayout(alignment: .leading, spacing: PL.Space.s1)) : AnyLayout(HStackLayout(spacing: PL.Space.s2))) {
            Text(Lang.name(lang)).plType(PL.label).foregroundStyle(PL.inkDim)
                .lineLimit(large ? 1 : nil).minimumScaleFactor(large ? 0.5 : 1)
            Text(text).font(PL.heading.font(scale: fit / PL.heading.size)).foregroundStyle(PL.ink)
                .lineLimit(large ? nil : 2).minimumScaleFactor(large ? 1 : 0.7)
        }
        .padding(.horizontal, PL.Space.s3)
        .padding(.vertical, PL.Space.s2)
        .background(PL.paper2, in: .rect(cornerRadius: PL.Radius.sm))
        .accessibilityElement(children: .combine)
        .accessibilityIdentifier("rootGloss")
    }
}

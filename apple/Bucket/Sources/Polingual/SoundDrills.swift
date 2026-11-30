import BucketKit
import SwiftUI

struct SpokenTile: View {
    let text: String
    var detail: String?
    var detailShown = true
    let lang: String
    let state: RowState
    var symbol: String?
    var selected = false
    let action: () -> Void
    @Environment(\.verticalSizeClass) private var vertical

    var body: some View {
        Button(action: action) {
            VStack(spacing: 2) {
                if let symbol { Image(systemName: symbol).font(PL.text(20, .bold)) }
                Text(text).font(PL.script(vertical == .compact ? 20 : 24, .heavy)).lineLimit(1).minimumScaleFactor(0.5)
                if let detail {
                    Text(detail).font(PL.small.font()).foregroundStyle(state == .other ? PL.inkDim : PL.paper.opacity(0.85)).lineLimit(2).minimumScaleFactor(0.7).multilineTextAlignment(.center)
                        .opacity(detailShown ? 1 : 0)
                }
            }
            .padding(.horizontal, 6).padding(.vertical, 6)
            .frame(maxWidth: .infinity, minHeight: vertical == .compact ? 52 : 68)
        }
        .buttonStyle(GameAnswerStyle(state: state))
        .overlay { if selected { RoundedRectangle(cornerRadius: PL.Radius.lg).strokeBorder(PL.lapis, lineWidth: 3).padding(.bottom, PL.Lip.md) } }
        .accessibilityAddTraits(selected ? .isSelected : [])
        .accessibilityLabel(detail.flatMap { detailShown ? "\(text), \($0)" : nil } ?? text)
    }
}

struct TileGrid<Content: View>: View {
    @ViewBuilder let content: Content

    var body: some View {
        LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 10), count: 2), spacing: 10) { content }
    }
}

struct NativeVoiceNote: View {
    var body: some View {
        Text("Device voice only. A native recording would show this contrast better.")
            .font(PL.text(12, .semibold)).foregroundStyle(PL.inkDim)
            .frame(maxWidth: .infinity, alignment: .leading)
            .fixedSize(horizontal: false, vertical: true)
    }
}

struct DrillLine: View {
    let shown: Bool
    let text: String

    var body: some View {
        Label(text, systemImage: "arrow.uturn.left")
            .lineLimit(1).minimumScaleFactor(0.7)
            .font(PL.text(17, .bold)).foregroundStyle(PL.vermilion)
            .frame(maxWidth: .infinity)
            .opacity(shown ? 1 : 0)
            .accessibilityHidden(!shown)
    }
}

struct DrillResult: View {
    let shown: Bool
    let right: Bool
    let wrongText: String
    let onContinue: () -> Void

    var body: some View {
        DrillLine(shown: shown && !right, text: wrongText)
        Button("Continue", action: onContinue)
            .buttonStyle(D8Primary()).keyboardShortcut(.defaultAction)
            .disabled(!shown)
            .opacity(shown ? 1 : 0)
            .accessibilityHidden(!shown)
    }
}

@MainActor
func hearAll(_ words: [SpokenOption], _ lang: String) {
    LangVoice.shared.speakTogether(words.map { VoiceLine(lang: lang, text: $0.say) })
}

struct DrillCheck: View {
    @Binding var selection: DrillSelection
    let right: Bool
    let wrongText: String
    let now: () -> Date
    let onCheck: () -> Void
    let onDone: (_ right: Bool, _ excluded: TimeInterval) -> Void

    var body: some View {
        DrillLine(shown: selection.checked && !right, text: wrongText)
        Button(selection.checked ? String(localized: "Continue") : String(localized: "Check")) {
            if selection.checked {
                if selection.finish() { onDone(right, selection.excluded) }
            } else if selection.check(at: now()) {
                haptic(right)
                let result = right ? String(localized: "Right") : wrongText
                #if DEBUG
                DrillProbe.shared.record("announce:\(result)")
                #endif
                AccessibilityNotification.Announcement(result).post()
                onCheck()
            }
        }
        .buttonStyle(D8Primary()).keyboardShortcut(.defaultAction)
        .disabled(selection.selected == nil || selection.finished)
    }
}

struct PairMeet: View {
    let ex: Exercise
    let onDone: () -> Void

    var words: [SpokenOption] { ex.spoken ?? [] }

    var body: some View {
        VStack(spacing: 12) {
            Text("Tap each one and hear the difference.").font(PL.text(15, .semibold)).foregroundStyle(PL.inkDim).frame(maxWidth: .infinity)
            TileGrid {
                ForEach(words, id: \.key) { w in
                    SpokenTile(text: w.text, detail: w.gloss, lang: ex.lang, state: .other, symbol: "speaker.wave.2.fill") { LangVoice.shared.speak(w.say, ex.lang) }
                }
            }
            if let hint = ex.hint { Text(hint).font(PL.text(15, .medium)).foregroundStyle(PL.ink).frame(maxWidth: .infinity, alignment: .leading).fixedSize(horizontal: false, vertical: true) }
            if ex.nativeVoice { NativeVoiceNote() }
            Button("Got it", action: onDone).buttonStyle(D8Primary())
        }
        .onAppear { hearAll(words, ex.lang) }
    }
}

struct PairDrill: View {
    let ex: Exercise
    let now: () -> Date
    let onDone: (_ right: Bool, _ excluded: TimeInterval) -> Void
    @State private var plays = 0
    @State private var selection = DrillSelection()

    var words: [SpokenOption] { ex.spoken ?? [] }
    var target: SpokenOption? { words.first { $0.key == ex.answer } }
    var picked: String? { selection.selected }
    var checked: Bool { selection.checked }
    var right: Bool { picked == ex.answer }

    var body: some View {
        VStack(spacing: 12) {
            Text("Which one did you hear?").font(PL.text(15, .semibold)).foregroundStyle(PL.inkDim).frame(maxWidth: .infinity)
            SoundButtons(text: ex.prompt, lang: ex.lang, size: 64, plays: $plays)
            TileGrid {
                ForEach(words, id: \.key) { w in
                    let state: RowState = !checked ? .other : w.key == ex.answer ? .right : w.key == picked ? .wrong : .other
                    SpokenTile(text: w.text, detail: w.gloss, lang: ex.lang, state: state, selected: !checked && w.key == picked) { choose(w) }
                        .accessibilityIdentifier("drill-option-\(w.key)")
                }
            }
            Group {
                if let hint = ex.hint { Text(hint).font(PL.text(15, .medium)).foregroundStyle(PL.ink).frame(maxWidth: .infinity, alignment: .leading).fixedSize(horizontal: false, vertical: true) }
                Button { hearAll(words, ex.lang) } label: { Label("Hear them again", systemImage: "speaker.wave.2.fill") }.buttonStyle(PLOption(align: .center, compact: true)).disabled(!checked)
                if ex.nativeVoice { NativeVoiceNote() }
            }
            .opacity(checked ? 1 : 0)
            .accessibilityHidden(!checked)
            DrillCheck(selection: $selection, right: right, wrongText: String(localized: "That was “\(target?.text ?? picked ?? "")”."), now: now, onCheck: playResult, onDone: onDone)
        }
        .animation(.easeOut(duration: 0.18), value: checked)
        .onAppear {
            LangVoice.shared.speak(ex.prompt, ex.lang, kind: .auto)
            #if DEBUG
            let args = ProcessInfo.processInfo.arguments
            if args.contains("-pickWrong") { reveal(words.first { $0.key != ex.answer }?.key) }
            if args.contains("-pickRight") { reveal(ex.answer) }
            #endif
        }
    }

    func choose(_ o: SpokenOption) {
        if !selection.pick(o.key, at: now()) { LangVoice.shared.speak(o.say, ex.lang) }
    }

    func playResult() {
        guard let mine = words.first(where: { $0.key == picked }) else { return }
        if right {
            LangVoice.shared.speak(mine.say, ex.lang)
        } else {
            hearAll([mine] + words.filter { $0.key == ex.answer }, ex.lang)
        }
    }

    #if DEBUG
    func reveal(_ key: String?) {
        guard let key else { return }
        selection.pick(key, at: now())
        selection.check(at: now())
    }
    #endif
}

struct LetterSoundDrill: View {
    let ex: Exercise
    let sound: LetterSound
    let say: String
    let now: () -> Date
    let onDone: (_ right: Bool, _ excluded: TimeInterval) -> Void
    @State private var selection = DrillSelection()

    var picked: String? { selection.selected }
    var checked: Bool { selection.checked }
    var right: Bool { picked == ex.answer }
    var character: Bool { ScriptCourse.isCharacter(ex.lang, ex.answer) }

    var body: some View {
        VStack(spacing: 12) {
            Text(character ? String(localized: "What does this character say?") : String(localized: "What sound does this make?"))
                .font(PL.text(15, .semibold)).foregroundStyle(PL.inkDim).frame(maxWidth: .infinity)
            Text(ex.answer.replacingOccurrences(of: "◌", with: ""))
                .font(PL.script(76, .heavy)).lineLimit(1).minimumScaleFactor(0.5)
                .foregroundStyle(PL.ink)
                .environment(\.layoutDirection, Lang.isRTL(ex.lang) ? .rightToLeft : .leftToRight)
            TileGrid {
                ForEach(ex.spoken ?? [], id: \.key) { o in
                    let state: RowState = !checked ? .other : o.key == ex.answer ? .right : o.key == picked ? .wrong : .other
                    SpokenTile(text: o.text, detail: o.gloss, detailShown: checked, lang: ex.lang, state: state, selected: !checked && o.key == picked) { choose(o) }
                        .accessibilityIdentifier("drill-option-\(o.key)")
                }
            }
            SoundHint(sound: sound).opacity(checked ? 1 : 0).accessibilityHidden(!checked)
            DrillCheck(selection: $selection, right: right, wrongText: String(localized: "It's “\(ex.spoken?.first { $0.key == ex.answer }?.text ?? ex.answer)”, as in \(sound.example)."), now: now, onCheck: { LangVoice.shared.speak(say, ex.lang) }, onDone: onDone)
        }
        .animation(.easeOut(duration: 0.18), value: checked)
        .onAppear {
            #if DEBUG
            let args = ProcessInfo.processInfo.arguments
            if args.contains("-pickWrong") { reveal(ex.spoken?.first { $0.key != ex.answer }?.key) }
            if args.contains("-pickRight") { reveal(ex.answer) }
            #endif
        }
    }

    func choose(_ o: SpokenOption) {
        if !selection.pick(o.key, at: now()) { LangVoice.shared.speak(o.say, ex.lang) }
    }

    #if DEBUG
    func reveal(_ key: String?) {
        guard let key else { return }
        selection.pick(key, at: now())
        selection.check(at: now())
    }
    #endif
}

struct BlendDrill: View {
    let ex: Exercise
    let onDone: (_ right: Bool, _ helped: Bool) -> Void
    @State private var chosen: String?
    @State private var checked = false

    var options: [SpokenOption] { ex.spoken ?? [] }
    var right: Bool { chosen == ex.answer }
    var voiced: Bool { options.allSatisfy { LangVoice.shared.canSpeak($0.say, ex.lang) } }
    var taught: String { (ex.hint ?? "").replacingOccurrences(of: "◌", with: "").lowercased() }

    var body: some View {
        VStack(spacing: 12) {
            Text(voiced ? String(localized: "Sound it out, then find the word you hear.") : String(localized: "Sound it out, then find its meaning."))
                .font(PL.text(15, .semibold)).foregroundStyle(PL.inkDim).frame(maxWidth: .infinity).multilineTextAlignment(.center)
            chips.environment(\.layoutDirection, Lang.isRTL(ex.lang) ? .rightToLeft : .leftToRight)
            ForEach(Array(options.enumerated()), id: \.element.key) { k, o in
                SpokenTile(text: label(k, o), detail: checked ? o.gloss : nil, lang: ex.lang, state: state(o), symbol: voiced && !checked ? "speaker.wave.2.fill" : nil, selected: !checked && o.key == chosen) { choose(o) }
            }
            DrillLine(shown: checked && !right, text: String(localized: "That word was “\(ex.answer)”."))
            Button(checked ? String(localized: "Continue") : String(localized: "Check")) {
                if checked { onDone(right, false); return }
                checked = true
                haptic(right)
                if let say = options.first(where: { $0.key == ex.answer })?.say { LangVoice.shared.speak(say, ex.lang) }
            }
            .buttonStyle(D8Primary()).keyboardShortcut(.defaultAction).disabled(chosen == nil)
        }
        .animation(.easeOut(duration: 0.18), value: checked)
        .onAppear {
            #if DEBUG
            let args = ProcessInfo.processInfo.arguments
            if args.contains("-pickWrong") { chosen = options.first { $0.key != ex.answer }?.key; checked = true }
            if args.contains("-pickRight") { chosen = ex.answer; checked = true }
            #endif
        }
    }

    var chips: some View {
        HStack(spacing: 4) {
            ForEach(Array((ex.segments ?? []).enumerated()), id: \.offset) { _, seg in
                Text(seg)
                    .font(PL.wordFont(30)).lineLimit(1).minimumScaleFactor(0.4)
                    .padding(.horizontal, 8).padding(.vertical, 6)
                    .foregroundStyle(seg.lowercased() == taught ? .white : PL.ink)
                    .background(seg.lowercased() == taught ? PL.vermilion : PL.card, in: .rect(cornerRadius: PL.Radius.sm))
                    .overlay(RoundedRectangle(cornerRadius: PL.Radius.sm).strokeBorder(PL.paper3))
            }
        }
        .frame(maxWidth: .infinity)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(ex.answer)
    }

    func label(_ k: Int, _ o: SpokenOption) -> String {
        checked ? o.text : voiced ? String(localized: "Word \(k + 1)") : o.gloss
    }

    func state(_ o: SpokenOption) -> RowState {
        guard checked else { return .other }
        return o.key == ex.answer ? .right : o.key == chosen ? .wrong : .other
    }

    func choose(_ o: SpokenOption) {
        LangVoice.shared.speak(o.say, ex.lang)
        if !checked { chosen = o.key }
    }
}

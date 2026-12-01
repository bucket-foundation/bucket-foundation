import BucketKit
import SwiftUI

struct FlagTile: View {
    let lang: String
    var size: CGFloat = 44

    var body: some View {
        FlagFace(flag: D8Flag.of(lang))
            .frame(width: size, height: size)
            .overlay { Shine() }
            .modifier(Glaze(radius: size * 0.23))
            .accessibilityElement()
            .accessibilityLabel("\(langName(lang)) flag")
    }
}

struct CardHeader: View {
    let lang: String?
    let text: String
    var flagSize: CGFloat = 44

    var body: some View {
        HStack(spacing: 10) {
            if let lang {
                (flagSize < 44 ? AnyLayout(HStackLayout(spacing: 6)) : AnyLayout(VStackLayout(spacing: 2))) {
                    FlagTile(lang: lang, size: flagSize)
                    Text(langName(lang)).font(PL.text(12, .bold)).foregroundStyle(PL.inkDim)
                        .lineLimit(1).minimumScaleFactor(0.7).fixedSize()
                }
                .accessibilityElement(children: .combine)
                .accessibilityLabel(langName(lang))
            }
            Text(text).font(PL.text(15)).foregroundStyle(PL.inkDim)
        }
    }
}

func readingText(_ r: Reading?) -> String? {
    guard let r else { return nil }
    let parts = [r.kana, r.roman, r.ipa.map { "/\($0)/" }].compactMap { $0 }.filter { !$0.trimmingCharacters(in: .whitespaces).isEmpty && $0 != "//" }
    return parts.isEmpty ? nil : parts.joined(separator: " · ")
}

struct WordTile: View {
    let word: String?
    let lang: String
    let reading: Reading?
    var size: CGFloat = 200
    var speakText: String?
    var onTap: (() -> Void)?
    @Environment(\.wordTapsHosted) private var hosted
    @Environment(\.openURL) private var open
    var glyph = false

    var body: some View {
        let say = speakText ?? word ?? ""
        let canSay = LangVoice.shared.canSpeak(say, lang)
        Button {
            if let onTap { onTap(); return }
            if hosted, let word, let url = WordTaps.tileLink(word, lang: lang) { open(url); return }
            if canSay { LangVoice.shared.speak(say, lang) }
        } label: {
            TileFace(word: word, lang: lang, reading: readingText(reading), size: size, speaker: canSay, glyph: glyph)
                .frame(width: size, height: size)
                .modifier(Glaze(radius: 14, lip: 6))
        }
        .buttonStyle(TilePress())
        .frame(maxWidth: .infinity)
        .accessibilityLabel([langName(lang), word, readingText(reading).map { "IPA \($0)" }].compactMap { $0 }.joined(separator: ", "))
        .accessibilityHint(canSay ? "Plays the word" : "")
        .shareMenu(word.map { .tile(form: ShareForm(lang: lang, form: $0), gloss: $0, reading: readingText(reading)) })
    }
}

struct TileFace: View {
    let word: String?
    let lang: String
    let reading: String?
    let size: CGFloat
    var speaker = false
    var glyph = false

    var body: some View {
        let inset = size * 0.06
        let phrase = word.map(D8Fit.wraps) ?? false
        ZStack {
            FlagFace(flag: D8Flag.of(lang), emblem: false)
            RoundedRectangle(cornerRadius: max(6, size * 0.03)).fill(PL.paper.opacity(0.8)).padding(inset)
            VStack(spacing: 4) {
                HStack(spacing: 4) {
                    Text(langName(lang).uppercased()).font(PL.capsFont(size * 0.055)).tracking(0.8).foregroundStyle(PL.inkDim).lineLimit(1).minimumScaleFactor(0.6)
                    Spacer(minLength: 0)
                    if phrase && speaker { Image(systemName: "speaker.wave.2.fill").font(PL.text(size * 0.08)).foregroundStyle(PL.ink.opacity(0.55)) }
                }
                .fixedSize(horizontal: false, vertical: true)
                Spacer(minLength: 0)
                if let word {
                    HStack(spacing: 6) {
                        Text(word)
                            .font(PL.wordFont(phrase ? D8Fit.tileFont(word, side: size) : size * (glyph ? 0.42 : D8Fit.long(word) ? 0.15 : 0.21)))
                            .lineLimit(phrase ? 6 : 1)
                            .multilineTextAlignment(.center)
                            .minimumScaleFactor(phrase ? 0.8 : 0.4)
                            .foregroundStyle(PL.ink)
                        if speaker && !glyph && !phrase { Image(systemName: "speaker.wave.2.fill").font(PL.text(size * 0.09)).foregroundStyle(PL.ink.opacity(0.55)) }
                    }
                    .layoutPriority(1)
                    .environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
                } else {
                    Image(systemName: "speaker.wave.2.fill").font(PL.text(size * 0.24)).foregroundStyle(PL.ink.opacity(0.6))
                }
                Spacer(minLength: 0)
                Text(word == nil ? " " : reading ?? " ").font(PL.text(size * (phrase ? 0.062 : 0.075))).foregroundStyle(PL.inkDim).lineLimit(phrase ? 3 : 1).minimumScaleFactor(0.6).multilineTextAlignment(.center)
                    .fixedSize(horizontal: false, vertical: phrase)
            }
            .padding(.horizontal, inset * 1.7)
            .padding(.vertical, inset * 1.5)
            Shine()
        }
    }
}

struct TilePress: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label.offset(y: configuration.isPressed ? 3 : 0).animation(.snappy(duration: 0.12), value: configuration.isPressed)
    }
}

enum TileState { case plain, right }

struct WideTile: View {
    let word: String
    let lang: String
    let reading: Reading?
    var state: TileState = .plain
    var label: Bool = true

    var body: some View {
        let canSay = LangVoice.shared.canSpeak(word, lang)
        Button {
            if canSay { LangVoice.shared.speak(word, lang) }
        } label: {
            VStack(spacing: 2) {
                HStack(spacing: 6) {
                    Text(word)
                        .font(PL.wordFont(D8Fit.wide(word) && !word.contains(" ") ? 18 : 24))
                        .multilineTextAlignment(.center)
                        .fixedSize(horizontal: false, vertical: true)
                        .foregroundStyle(PL.ink)
                    if canSay { PLGlyphView(.speaker, size: 17).foregroundStyle(PL.ink.opacity(0.55)) }
                }
                .environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
                if let r = readingText(reading) {
                    Text(r).font(PL.text(13)).foregroundStyle(PL.inkDim).lineLimit(2).multilineTextAlignment(.center)
                }
            }
            .frame(maxWidth: .infinity)
            .padding(.horizontal, 12)
            .padding(.top, label ? 22 : 10)
            .padding(.bottom, 8)
            .overlay(alignment: .topLeading) {
                if label {
                    Text(langName(lang).uppercased()).font(PL.capsFont(11)).tracking(0.9).foregroundStyle(PL.inkDim).padding(.leading, 10).padding(.top, 7)
                }
            }
            .background(PL.paper.opacity(0.8), in: .rect(cornerRadius: PL.Radius.xs))
            .padding(10)
            .background { FlagFace(flag: D8Flag.of(lang), emblem: false) }
            .overlay { Shine() }
            .modifier(Glaze(radius: 14, lip: 6))
            .padding(state == .right ? 6 : 0)
            .overlay {
                if state == .right { RoundedRectangle(cornerRadius: PL.Radius.lg).strokeBorder(PL.malachite, lineWidth: 3) }
            }
            .overlay(alignment: .topTrailing) {
                if state == .right {
                    PLGlyphView(.check, size: 14)
                        .foregroundStyle(PL.paper)
                        .frame(width: 26, height: 26)
                        .background(PL.malachite, in: .circle)
                        .offset(x: 8, y: -8)
                }
            }
        }
        .buttonStyle(TilePress())
        .accessibilityLabel("\(langName(lang)), \(word)\(state == .right ? ", right answer" : "")")
        .accessibilityHint(canSay ? "Plays the word" : "")
    }
}

enum RowState { case right, wrong, other }

struct AnswerRow: View {
    let word: String
    let lang: String
    let state: RowState
    var flag = true
    var reading: Reading?
    var say: String?
    var foreign = false
    var meaning: String?
    var meaningLang = "en"
    @ScaledMetric(relativeTo: .body) private var typeScale: CGFloat = 1
    @Environment(\.phraseRoot) private var phraseRoot

    var body: some View {
        let spoken = say ?? word
        let canSay = LangVoice.shared.canSpeak(spoken, lang)
        row(canSay, spoken)
        .accessibilityElement(children: .combine)
        .accessibilityLabel("\(word), \(langName(lang))\(state == .right ? ", right answer" : state == .wrong ? ", your pick, wrong" : "")")
    }

    var wordSize: CGFloat { state == .right ? 19 : 17 }

    func needed(_ canSay: Bool) -> CGFloat {
        let wordWidth = WordWidth.longest(word, font: PL.heading.postScriptName, size: wordSize * typeScale) + (canSay ? FitScale.naturalTarget + 6 : 0)
        let name = langName(lang).uppercased()
        let nameWidth = WordWidth.longest(name, font: PL.label.postScriptName, size: PL.label.size * typeScale, tracking: PL.label.size * 0.12)
        let meaningWidth = WordWidth.longest(meaning ?? "", font: "Nunito-Medium", size: 13 * typeScale)
        return max(wordWidth, nameWidth, meaningWidth)
    }

    func row(_ canSay: Bool, _ spoken: String) -> some View {
        let needed = needed(canSay)
        return ViewThatFits(in: .horizontal) {
            HStack(spacing: 10) {
                if flag { FlagTile(lang: lang, size: state == .right ? 30 : 26) }
                VStack(alignment: .leading, spacing: 1) {
                    name
                    HStack(spacing: 6) {
                        wordText(wordSize)
                        if canSay { speaker(spoken) }
                    }
                    .environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
                    details(13)
                }
                .frame(minWidth: needed, idealWidth: needed, alignment: .leading)
                Spacer(minLength: 0)
                mark
            }
            VStack(alignment: .leading, spacing: 4) {
                HStack(spacing: 10) {
                    if flag { FlagTile(lang: lang, size: state == .right ? 30 : 26) }
                    if canSay { speaker(spoken) }
                    Spacer(minLength: 0)
                    mark
                }
                name.lineLimit(1).minimumScaleFactor(0.5)
                wordText(D8Fit.wordFont(word, size: wordSize, floor: 11, width: 265, typeScale: typeScale))
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
                details(D8Fit.wordFont(meaning ?? "", size: 13, floor: 11, width: 265, typeScale: typeScale))
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, state == .right ? 8 : 0)
        .frame(minHeight: FitScale.naturalTarget)
        .background(state == .right ? PL.malachite.opacity(0.1) : .clear, in: .rect(cornerRadius: PL.Radius.md))
        .overlay {
            if state != .other { RoundedRectangle(cornerRadius: PL.Radius.md).strokeBorder(state == .right ? PL.malachite : PL.vermilion, lineWidth: 2) }
        }
        .opacity(state != .other ? 1 : foreign || meaning != nil ? 0.75 : 0.38)
    }

    var name: some View { Text(langName(lang)).plType(PL.label).foregroundStyle(PL.inkDim) }

    func wordText(_ size: CGFloat) -> some View {
        Text(tapText(word, lang, phrase: WordTaps.phrase(word, lang: lang, root: phraseRoot))).font(PL.heading.font(scale: size / PL.heading.size))
            .strikethrough(state == .wrong, color: PL.vermilion).fixedSize(horizontal: false, vertical: true).layoutPriority(1)
    }

    func speaker(_ spoken: String) -> some View {
        Button { LangVoice.shared.speak(spoken, lang) } label: {
            PLGlyphView(.speaker, size: 15).foregroundStyle(PL.inkDim).frame(minWidth: FitScale.naturalTarget, minHeight: FitScale.naturalTarget).contentShape(.rect).padding(.vertical, -9)
        }
        .buttonStyle(.plain)
        .accessibilityHint("Plays the word")
    }

    @ViewBuilder func details(_ meaningSize: CGFloat) -> some View {
        if state == .right, let r = readingText(reading) { Text(r).font(PL.text(12)).foregroundStyle(PL.inkDim) }
        if let meaning, !meaning.isEmpty { Text(tapText(meaning, meaningLang, color: PL.inkDim)).font(PL.text(meaningSize)).fixedSize(horizontal: false, vertical: true) }
    }

    @ViewBuilder var mark: some View {
        if state != .other {
            PLGlyphView(state == .right ? .check : .close, size: 12).foregroundStyle(PL.paper)
                .frame(width: 22, height: 22).background(state == .right ? PL.malachite : PL.vermilion, in: .circle)
        }
    }
}

struct MiniTile: View {
    let word: String?
    let lang: String
    let reading: Reading?
    var dashed = false
    @Environment(\.wordTapsHosted) private var hosted
    @Environment(\.openURL) private var open

    var body: some View {
        let canSay = word.map { LangVoice.shared.canSpeak($0, lang) } ?? false
        Button {
            guard let word else { return }
            if hosted, let url = WordTaps.tileLink(word, lang: lang) { open(url); return }
            if canSay { LangVoice.shared.speak(word, lang) }
        } label: {
            face
        }
        .buttonStyle(TilePress())
        .disabled(word == nil)
        .accessibilityElement(children: .combine)
        .accessibilityIdentifier(dashed ? "cousinAnswer" : "cousinTile")
        .accessibilityHint(canSay ? "Plays the word" : "")
    }

    private var face: some View {
        VStack(spacing: 1) {
            Text(word ?? "?").font(PL.wordFont(18)).lineLimit(1).minimumScaleFactor(0.5).foregroundStyle(word == nil ? PL.inkFaint : PL.ink)
            Text(readingText(reading) ?? " ").font(PL.text(11)).foregroundStyle(PL.inkDim).lineLimit(1).minimumScaleFactor(0.6)
        }
        .frame(maxWidth: .infinity)
        .padding(.top, 16)
        .padding(.bottom, 6)
        .padding(.horizontal, 4)
        .overlay(alignment: .topLeading) {
            Text(langName(lang).uppercased()).font(PL.capsFont(8)).tracking(0.6).foregroundStyle(PL.inkDim).padding(.leading, 6).padding(.top, 5)
        }
        .background(PL.paper.opacity(0.8), in: .rect(cornerRadius: PL.Radius.xs))
        .padding(6)
        .background { FlagFace(flag: D8Flag.of(lang)) }
        .modifier(Glaze(radius: 10, lip: 4))
        .overlay {
            if word == nil || dashed { RoundedRectangle(cornerRadius: PL.Radius.md).strokeBorder(PL.inkDim, style: StrokeStyle(lineWidth: 2, dash: [5, 4])).padding(-3) }
        }
    }
}

struct D8Primary: ButtonStyle {
    @Environment(\.isEnabled) private var enabled
    var compact = false

    func makeBody(configuration: Configuration) -> some View {
        let pressed = configuration.isPressed && enabled
        configuration.label
            .font(PL.heading.font(scale: 18 / PL.heading.size))
            .foregroundStyle(enabled ? PL.paper : PL.inkFaint)
            .multilineTextAlignment(.center)
            .lineLimit(2)
            .minimumScaleFactor(0.8)
            .padding(.horizontal, compact ? 18 : 14)
            .padding(.vertical, compact ? 0 : 6)
            .frame(maxWidth: compact ? nil : .infinity, minHeight: FitScale.naturalTarget)
            .background(enabled ? PL.vermilion : PL.paper2, in: .rect(cornerRadius: PL.Radius.md, style: .continuous))
            .background(enabled ? PL.vermilionDeep : PL.paper2.opacity(0.6), in: .rect(cornerRadius: PL.Radius.md, style: .continuous).offset(y: pressed ? 1 : PL.Lip.md))
            .offset(y: pressed ? 3 : 0)
            .padding(.bottom, 4)
    }
}

struct PlainLink: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label.font(PL.text(15, .bold)).underline().foregroundStyle(PL.inkDim).frame(maxWidth: .infinity, minHeight: FitScale.naturalTarget).contentShape(.rect).opacity(configuration.isPressed ? 0.6 : 1)
    }
}

struct BranchTile: View {
    let branch: String
    var size: CGFloat = 44

    static let pigments: [String: (UInt32, String)] = [
        "00": (0xC8952C, "✦"), "01": (0x1F4E9A, "∑"), "02": (0xD9381E, "Φ"), "03": (0x1E7A5A, "χ"),
        "04": (0x231F20, "∫"), "05": (0x5B1A4A, "ψ"), "06": (0x2E6FA8, "★"), "07": (0x8E2312, "∞"), "la": (0x5B1A4A, "Aa"),
    ]

    static func face(_ branch: String) -> Color { Color(plHex: pigments[String(branch.prefix(2))]?.0 ?? 0x5d5650) }

    static func glyph(_ branch: String) -> String { pigments[String(branch.prefix(2))]?.1 ?? String(branch.prefix(1)).uppercased() }

    var body: some View {
        let p = Self.pigments[String(branch.prefix(2))] ?? (0x5d5650, String(branch.prefix(1)).uppercased())
        Text(p.1)
            .font(PL.script(size * 0.48, .bold))
            .foregroundStyle(PL.paper)
            .frame(width: size, height: size)
            .background(Color(plHex: p.0))
            .overlay { Shine() }
            .modifier(Glaze(radius: size * 0.23))
            .accessibilityHidden(true)
    }
}

func langName(_ code: String) -> String {
    let locale = InterfaceLanguage.locale
    guard locale.language.languageCode?.identifier != "en",
          let tag = Lang.info[code]?.bcp47,
          let name = locale.localizedString(forLanguageCode: String(tag.prefix { $0 != "-" })) else { return Lang.name(code) }
    return name.prefix(1).uppercased() + name.dropFirst()
}

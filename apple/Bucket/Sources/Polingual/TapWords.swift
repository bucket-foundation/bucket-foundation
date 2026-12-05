import BucketKit
import SwiftUI

func tapText(_ text: String, _ lang: String, color: Color = PL.ink, phrase: String? = nil) -> AttributedString {
    var out = WordTaps.attributed(text, lang: lang, phrase: phrase)
    for range in out.runs.filter({ $0.link != nil }).map(\.range) {
        out[range].foregroundColor = color
    }
    return out
}

struct PhraseWords: View {
    let text: String
    let lang: String
    @Environment(\.phraseRoot) private var phraseRoot

    var body: some View {
        if WordTaps.words(text).count > 1 {
            Text(tapText(text, lang, phrase: WordTaps.phrase(text, lang: lang, root: phraseRoot)))
                .font(PL.script(18, .semibold))
                .multilineTextAlignment(.center)
                .frame(maxWidth: .infinity)
                .environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
        }
    }
}

extension EnvironmentValues {
    @Entry var wordTapsHosted = false
    @Entry var phraseSheets = false
    @Entry var phraseRoot: String? = nil
    @Entry var lessonSystem: String? = nil
}

extension View {
    func wordTaps(reveal: Bool, card: Exercise? = nil) -> some View { modifier(WordTapHost(reveal: reveal, card: card)) }
}

struct PhraseTap: Hashable {
    let word: String
    let lang: String
    let phrase: String
}

enum TapSheet: Hashable, Identifiable {
    case word(WordDetail)
    case phrase(PhraseTap)

    var id: Self { self }
}

struct WordTapHost: ViewModifier {
    let reveal: Bool
    var card: Exercise?
    @Environment(LangStore.self) private var store: LangStore?
    @Environment(\.lessonSystem) private var lessonSystem
    @State private var shown: TapSheet?

    func body(content: Content) -> some View {
        content
            .environment(\.openURL, OpenURLAction { url in
                guard let p = WordTaps.parse(url) else { return .systemAction }
                if !LangListener.shared.active { LangVoice.shared.speak(p.word, p.lang) }
                if card != nil, let phrase = WordTaps.phrase(in: url) {
                    shown = .phrase(PhraseTap(word: p.word, lang: p.lang, phrase: phrase))
                    return .handled
                }
                shown = .word(WordLookup.detail(p.word, lang: p.lang, corpus: store?.corpus, top: LangStore.topWords(p.lang) ?? [], root: store?.meaningRoot(p.lang, lesson: lessonSystem) ?? "en"))
                return .handled
            })
            .environment(\.wordTapsHosted, true)
            .environment(\.phraseRoot, card?.root)
            .sheet(item: $shown) { s in
                sheet(s)
                    .presentationDetents([.height(260)])
                    .presentationBackgroundInteraction(.enabled)
                    .presentationBackground(PL.card)
            }
    }

    @ViewBuilder func sheet(_ s: TapSheet) -> some View {
        switch s {
        case .word(let detail): WordCard(detail: detail, reveal: reveal)
        case .phrase(let tap):
            PhraseCard(tap: tap, meaning: card.flatMap { PhraseMeaning.text(tap.phrase, lang: tap.lang, in: $0, revealed: reveal) }, root: card?.root ?? "en")
        }
    }
}

struct PhraseCard: View {
    let tap: PhraseTap
    let meaning: String?
    let root: String

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                HStack(spacing: 10) {
                    FlagTile(lang: tap.lang, size: 30)
                    Text(tap.word).font(PL.wordFont(26)).foregroundStyle(PL.ink).fixedSize(horizontal: false, vertical: true)
                    Spacer(minLength: 0)
                    PlayButton(text: tap.word, lang: tap.lang)
                }
                .environment(\.layoutDirection, Lang.isRTL(tap.lang) ? .rightToLeft : .leftToRight)
                Text(langName(tap.lang)).plType(PL.label).foregroundStyle(PL.inkDim)
                line(tap.phrase, tap.lang, font: PL.script(19, .semibold), color: PL.ink)
                    .accessibilityIdentifier("phraseText")
                if let meaning {
                    line(meaning, root, font: PL.text(17), color: PL.inkDim)
                        .accessibilityIdentifier("phraseMeaning")
                }
            }
            .padding(20)
            .frame(maxWidth: .infinity, alignment: .topLeading)
        }
        .scrollBounceBehavior(.basedOnSize)
    }

    func line(_ text: String, _ lang: String, font: Font, color: Color) -> some View {
        Text(text).font(font).foregroundStyle(color)
            .fixedSize(horizontal: false, vertical: true)
            .frame(maxWidth: .infinity, alignment: .leading)
            .environment(\.layoutDirection, Lang.isRTL(lang) ? .rightToLeft : .leftToRight)
    }
}

struct WordCard: View {
    static let stripCount = 6
    let detail: WordDetail
    let reveal: Bool
    @Environment(LangStore.self) private var store: LangStore?
    @State private var full = false
    @State private var web = WordWeb.empty

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                HStack(spacing: 10) {
                    FlagTile(lang: detail.lang, size: 30)
                    Text(detail.word).font(PL.wordFont(26)).foregroundStyle(PL.ink).lineLimit(1).minimumScaleFactor(0.5)
                    Spacer(minLength: 0)
                    PlayButton(text: detail.word, lang: detail.lang)
                }
                .environment(\.layoutDirection, Lang.isRTL(detail.lang) ? .rightToLeft : .leftToRight)
                if let r = readingText(detail.reading) { Text(r).font(PL.text(15)).foregroundStyle(PL.inkDim) }
                switch detail.cardLine(reveal: reveal) {
                case .meaning(let gloss):
                    HStack(alignment: .firstTextBaseline, spacing: 6) {
                        Text(langName(detail.rootLang).uppercased()).font(PL.text(11).monospaced()).foregroundStyle(PL.inkDim).accessibilityLabel("\(langName(detail.rootLang)) meaning")
                        Text(gloss).font(PL.text(17)).foregroundStyle(PL.ink)
                    }
                case .afterAnswer:
                    Text("The meaning shows after you answer.").font(PL.text(15)).foregroundStyle(PL.inkDim)
                case .noEntry:
                    Text("No entry for this word yet.").font(PL.text(15)).foregroundStyle(PL.inkDim)
                }
                if reveal {
                    strip
                    HStack {
                        Button("Full detail") { full = true }.buttonStyle(.borderless)
                        Spacer(minLength: 8)
                        WrongTranslationLink(subject: detail.gloss.map { ReportSubject(lang: detail.lang, itemId: detail.itemId, text: detail.word, shown: $0, context: "word:tap") })
                    }
                }
            }
            .padding(20)
            .frame(maxWidth: .infinity, alignment: .topLeading)
        }
        .scrollBounceBehavior(.basedOnSize)
        .task(id: detail) {
            guard reveal else { return }
            await WordWebLoader.load(detail, mine: store?.gameLangs ?? [], corpus: store?.corpus, all: false) { web = $0 }
        }
        .sheet(isPresented: $full) {
            NavigationStack {
                WordFactsView(detail: detail)
                    .toolbar {
                        ToolbarItem(placement: .confirmationAction) {
                            Button("Done") { full = false }
                        }
                    }
            }
        }
    }

    @ViewBuilder var strip: some View {
        let forms = web.forms.prefix(Self.stripCount)
        if !forms.isEmpty {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 12) {
                    ForEach(Array(forms)) { f in
                        HStack(spacing: 4) {
                            FlagTile(lang: f.lang, size: 18)
                            Text(f.word).font(PL.text(15)).foregroundStyle(PL.ink).lineLimit(1)
                        }
                        .accessibilityElement(children: .combine)
                        .accessibilityLabel("\(Lang.name(f.lang)): \(f.word)")
                    }
                }
            }
            .accessibilityIdentifier("word-strip")
        }
    }
}

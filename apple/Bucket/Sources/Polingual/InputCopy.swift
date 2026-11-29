import BucketKit
import SwiftUI

enum InputCopy: String, CaseIterable {
    case beta = "Beta"
    case measured = "Our word list covers %lld%% of the words in the Starter sets. Other levels were not measured here."
    case unmeasured = "Word list coverage is unknown."
    case noBands = "This language has no word levels yet. Only Starter sets are available."
    case someBands = "Some word levels are not available yet."
    case noSentences = "No sentences yet"
    case part = "Part %lld of %lld"
    case next = "Next part"
    case previous = "Previous part"
    case partDownload = "Each part downloads when you open it."
    case setNote = "Each set holds separate sentences."
    case entryDetail = "Sentences by language and level. Tap a word to see the sentence meaning."
    case tapHint = "Tap a word to see the sentence meaning."
    case originUnknown = "Translation origin unknown"
    case wordSourceUnknown = "Word forms: source and licence unknown"
    case source = "Source: %@"
    case sourceUnknown = "Source unknown"
    case openSource = "Open source"
    case license = "Licence: %@"
    case licenseUnknown = "Licence unknown"
    case authorUnknown = "author unknown"
    case offline = "You seem to be offline. Connect, then try again."
    case badData = "The sentences did not load. The problem is on our side."
    case empty = "There are no sentence sets here yet."
    case retry = "Try again"
    case loading = "Loading sentences"

    static let mark = "(English)"

    static var localization: String {
        InterfaceLanguage.current ?? Bundle.main.preferredLocalizations.first ?? "en"
    }

    static func isEnglish(_ localization: String) -> Bool {
        localization == "en" || localization.hasPrefix("en-")
    }

    static func english(_ text: String, in localization: String = InputCopy.localization) -> AttributedString {
        guard !isEnglish(localization) else { return AttributedString(text) }
        var out = AttributedString("\(text) \(mark)")
        out.languageIdentifier = "en"
        return out
    }

    static func lookup(_ key: String) -> String? {
        let missing = "\u{1}missing"
        let found = InterfaceLanguage.bundle.localizedString(forKey: key, value: missing, table: nil)
        return found == missing ? nil : found
    }

    func text(_ args: [CVarArg] = [], in localization: String = InputCopy.localization, lookup: (String) -> String? = InputCopy.lookup) -> AttributedString {
        if !Self.isEnglish(localization), let found = lookup(rawValue) {
            return AttributedString(String(format: found, locale: Locale(identifier: localization), arguments: args))
        }
        return Self.english(String(format: rawValue, locale: Locale(identifier: "en"), arguments: args), in: localization)
    }
}

struct InputLabel: View {
    @Environment(\.locale) private var locale
    let text: AttributedString

    init(_ copy: InputCopy, _ args: CVarArg...) { text = copy.text(args) }

    init(_ text: AttributedString) { self.text = text }

    var body: some View {
        let english = text.runs.contains { $0.languageIdentifier == "en" }
        Text(text)
            .accessibilityLabel(Text(text))
            .environment(\.locale, english ? Locale(identifier: "en") : locale)
    }
}

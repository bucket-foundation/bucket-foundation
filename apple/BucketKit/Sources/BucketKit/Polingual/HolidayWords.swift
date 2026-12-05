import Foundation

public enum HolidayWords {
    public static let file = "lang-holiday.json"
    public static let category = "holiday"
    public static func greetingId(_ kind: Season.Greeting) -> String {
        switch kind {
        case .holidays: "hol-happy-holidays"
        case .newYear: "hol-happy-new-year"
        }
    }

    static func items(_ json: JSValue?) -> [LangItem] {
        (json?["atoms"]?.array ?? []).enumerated().compactMap { index, a in
            guard let id = a["id"]?.string else { return nil }
            var forms: [String: String] = [:]
            var readings: [String: Reading] = [:]
            for (l, f) in a["forms"]?.object?.entries ?? [] {
                guard let w = f["word"]?.nonEmptyString else { continue }
                forms[l] = w
                if f["roman"] != nil || f["kana"] != nil || f["ipa"] != nil { readings[l] = Reading(js: f, lang: l) }
            }
            let kind: ItemKind = a["kind"]?.string == "phrase" ? .phrase : .word
            return LangItem(
                id: id, kind: kind, baseId: id, tier: Double(index), unit: Lang.units.count - 1, category: category,
                gloss: a["gloss"]?.string ?? id, forms: forms, readings: readings, root: nil, cognateLangs: [], note: nil,
                example: [:], sentences: [:], gender: OrderedMap(), conj: [:], conjPast: [:], falseFriends: [:])
        }
    }

    public static func items(_ corpus: LangCorpus, root: String, lang: String) -> [LangItem] {
        corpus.holiday.filter { usable($0, root, lang) }
    }

    public static func langs(_ corpus: LangCorpus, root: String, among langs: [String]) -> [String] {
        langs.filter { !items(corpus, root: root, lang: $0).isEmpty }
    }

    public static func progress(_ system: LangSystem, lang: String, _ corpus: LangCorpus, _ state: EngineState) -> BandProgress {
        let all = items(corpus, root: system.root, lang: lang)
        return BandProgress(started: all.filter { state.cards.started(cardId(lang, $0.id)) }.count, total: all.count)
    }

    public static func queue(_ system: LangSystem, lang: String, _ corpus: LangCorpus, _ state: EngineState, now: Double) -> [QueueEntry] {
        guard system.targets.contains(lang) else { return [] }
        return BandStudy.queue(items(corpus, root: system.root, lang: lang), lang: lang, state, now: now)
    }

    public static func greeting(_ corpus: LangCorpus?, lang: String, kind: Season.Greeting) -> String? {
        corpus?.byId[greetingId(kind)]?.form(lang)
    }
}

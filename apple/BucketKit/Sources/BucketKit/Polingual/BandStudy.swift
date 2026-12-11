import Foundation

public struct BandProgress: Sendable, Equatable {
    public let started: Int
    public let total: Int
}

public enum BandStudy {
    public static let newPerRound = 6
    public static let reviewsPerRound = 14

    public static func listedRank(_ item: LangItem, _ lang: String, _ freq: FrequencyRank) -> Int? {
        guard let form = item.form(lang)?.lowercased(), let table = freq.ranks[lang] else { return nil }
        if let r = table[form] { return r }
        guard item.kind == .phrase else { return nil }
        let words = form.split { !$0.isLetter && $0 != "'" }.map(String.init)
        let hits = words.compactMap { table[$0] }
        guard !words.isEmpty, hits.count == words.count else { return nil }
        return hits.max()
    }

    public static func heldOut(_ item: LangItem, _ sets: [String: Set<String>]) -> Bool {
        item.kind == .word && item.forms.contains { l, f in sets[l]?.contains(YesNoTest.normalizeWord(f)) == true }
    }

    public static func items(_ system: LangSystem, lang: String, band: Int, _ corpus: LangCorpus, freq: FrequencyRank, heldOut sets: [String: Set<String>] = [:]) -> [(item: LangItem, rank: Int)] {
        guard system.targets.contains(lang) else { return [] }
        let found = corpus.items.compactMap { item -> (item: LangItem, rank: Int)? in
            guard isVocab(item), usable(item, system.root, lang), !heldOut(item, sets), let r = listedRank(item, lang, freq), r <= band else { return nil }
            return (item, r)
        }
        return found.stableSorted { $0.rank < $1.rank }
    }

    public static func progress(_ system: LangSystem, lang: String, band: Int, _ corpus: LangCorpus, _ state: EngineState, freq: FrequencyRank, heldOut sets: [String: Set<String>] = [:]) -> BandProgress {
        let all = items(system, lang: lang, band: band, corpus, freq: freq, heldOut: sets)
        return BandProgress(started: all.filter { state.cards.started(cardId(lang, $0.item.id)) }.count, total: all.count)
    }

    public static func queue(_ system: LangSystem, lang: String, band: Int, _ corpus: LangCorpus, _ state: EngineState, now: Double, freq: FrequencyRank, heldOut sets: [String: Set<String>] = [:], newLimit: Int = newPerRound, reviewLimit: Int = reviewsPerRound) -> [QueueEntry] {
        queue(items(system, lang: lang, band: band, corpus, freq: freq, heldOut: sets).map(\.item), lang: lang, state, now: now, newLimit: newLimit, reviewLimit: reviewLimit)
    }

    public static func queue(_ all: [LangItem], lang: String, _ state: EngineState, now: Double, newLimit: Int = newPerRound, reviewLimit: Int = reviewsPerRound) -> [QueueEntry] {
        let card = { (item: LangItem) in state.cards[cardId(lang, item.id)] }
        let due = all.filter { isStarted(card($0)) && (card($0)?.due ?? .infinity) <= now }
            .stableSorted { (card($0)?.due ?? 0) < (card($1)?.due ?? 0) }
            .prefix(max(0, reviewLimit))
            .map { QueueEntry(itemId: $0.id, lang: lang, stage: .review) }
        let fresh = all.filter { !isStarted(card($0)) }.prefix(max(0, newLimit))
            .flatMap { [QueueEntry(itemId: $0.id, lang: lang, stage: .intro), QueueEntry(itemId: $0.id, lang: lang, stage: .check)] }
        if due.isEmpty && fresh.isEmpty {
            return all.filter { isStarted(card($0)) }
                .stableSorted { FSRS().mastery(card($0)!) < FSRS().mastery(card($1)!) }
                .prefix(max(0, reviewLimit))
                .map { QueueEntry(itemId: $0.id, lang: lang, stage: .review) }
        }
        return spacedChecks(SessionMix.disperse(Array(due), into: fresh))
    }
}

import Foundation

public struct ContextLemmaRule: Sendable {
    public var surfaces: Set<String>
    public var lemma: String
    public var subjects: Set<String>
    public var objects: Set<String>
    public var copulas: Set<String>
    public var leaders: Set<String>
    public var subordinators: Set<String>

    static let particles: Set<String> = ["an", "aus", "ab", "ein", "machen", "streichen", "färben"]

    func participleLike(_ w: String) -> Bool {
        Self.particles.contains(w) || (w.hasPrefix("ge") && (w.hasSuffix("t") || w.hasSuffix("en")))
    }

    func applies(_ tokens: [InputToken], at i: Int) -> Bool {
        let surface = tokens[i].surface
        guard surfaces.contains(surface.lowercased()), InputStage.lemmaKey(tokens[i].lemma) != lemma else { return false }
        if i > 0, surface.first?.isUppercase == true { return false }
        let low = tokens.map { $0.surface.lowercased() }
        if low[max(0, i - 2)..<i].contains(where: copulas.contains) { return false }
        let next = i + 1 < low.count ? low[i + 1] : nil
        if i == 0 {
            guard i + 1 < tokens.count else { return false }
            let after = tokens[i + 1].surface
            return subjects.contains(next!) || objects.contains(next!) || (after.first?.isUppercase == true && next != "gott")
        }
        if i == 1 { return !leaders.contains(low[0]) }
        if subjects.contains(low[i - 1]) { return true }
        if let next, subjects.contains(next) { return true }
        if let next, tokens[i - 1].surface.first?.isUppercase == true, !copulas.contains(next), !leaders.contains(next), !participleLike(next) { return true }
        return next == nil && low[..<i].contains(where: subordinators.contains)
    }
}

public enum InputLemmaContext {
    static let germanSubjects: Set<String> = ["ich", "du", "er", "wir", "ihr", "man", "wer", "jemand", "niemand", "keiner", "jeder"]
    static let germanObjects: Set<String> = ["es", "sie", "das", "dies"]
    static let germanCopulas: Set<String> = ["ist", "sind", "war", "waren", "bin", "bist", "seid", "wird", "werden", "wurde", "wurden", "wirst",
                                             "bleibt", "bleiben", "blieb", "blieben", "sein"]
    static let germanLeaders: Set<String> = ["ganz", "sehr", "so", "zu", "fast", "rein", "schwarz", "und", "oder", "nicht"]
    static let germanSubordinators: Set<String> = ["dass", "daß", "ob", "wenn", "weil", "was", "wie", "wo", "obwohl", "warum"]

    public static let rules: [String: [ContextLemmaRule]] = [
        "de": [ContextLemmaRule(surfaces: ["weiß", "weiss"], lemma: "wissen", subjects: germanSubjects, objects: germanObjects,
                               copulas: germanCopulas, leaders: germanLeaders, subordinators: germanSubordinators)],
    ]

    public static func fix(_ tokens: [InputToken], lang: String) -> [InputToken] {
        guard let rules = rules[lang] else { return tokens }
        var out = tokens
        for i in tokens.indices {
            if let rule = rules.first(where: { $0.applies(tokens, at: i) }) { out[i].lemma = rule.lemma }
        }
        return out
    }

    public static func fix(_ item: InputItem, lang: String) -> InputItem {
        var out = item
        out.tokens = fix(item.tokens, lang: lang)
        return out
    }

    public static func fixTargets(_ unit: InputUnitRef, items: [String: InputItem]) -> InputUnitRef {
        let lemmas = Set(unit.itemIds.flatMap { items[$0]?.tokens.map(\.lemma) ?? [] })
        var out = unit
        var targets: [String] = []
        for t in unit.targetLemmas {
            var pick = t
            if !lemmas.contains(t) {
                let moved = Set(unit.itemIds.flatMap { id in (items[id]?.tokens ?? []).filter { InputStage.lemmaKey($0.surface) == InputStage.lemmaKey(t) }.map(\.lemma) })
                if moved.count == 1, let m = moved.first { pick = m }
            }
            if !targets.contains(pick) { targets.append(pick) }
        }
        out.targetLemmas = targets
        return out
    }
}

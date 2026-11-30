import Foundation

public struct ContextLemmaRule: Sendable {
    public var surfaces: Set<String>
    public var lemma: String
    public var subjects: Set<String>
    public var copulas: Set<String>
    public var modifiers: Set<String>

    func applies(_ tokens: [InputToken], at i: Int) -> Bool {
        let surface = tokens[i].surface
        guard surfaces.contains(surface.lowercased()), InputStage.lemmaKey(tokens[i].lemma) != lemma else { return false }
        if i > 0, surface.first?.isUppercase == true { return false }
        let prev = i > 0 ? tokens[i - 1].surface : nil
        let next = i + 1 < tokens.count ? tokens[i + 1].surface.lowercased() : nil
        if let first = tokens.first?.surface.lowercased(), copulas.contains(first), i > 0 { return false }
        if let prev {
            if copulas.contains(prev.lowercased()) || modifiers.contains(prev.lowercased()) { return false }
            if subjects.contains(prev.lowercased()) { return true }
            if surface.first?.isLowercase == true, prev.first?.isUppercase == true { return true }
        }
        if let next, subjects.contains(next) { return true }
        return false
    }
}

public enum InputLemmaContext {
    static let germanSubjects: Set<String> = ["ich", "du", "er", "sie", "es", "man", "wer", "jemand", "niemand", "keiner", "jeder", "das", "dies"]
    static let germanCopulas: Set<String> = ["ist", "sind", "war", "waren", "bin", "bist", "seid", "wird", "werden", "wurde", "wurden", "wirst",
                                             "bleibt", "bleiben", "blieb", "blieben", "sein"]
    static let germanModifiers: Set<String> = ["ganz", "sehr", "so", "zu", "nicht", "und", "oder", "schwarz", "rein", "fast", "noch", "wie"]

    public static let rules: [String: [ContextLemmaRule]] = [
        "de": [ContextLemmaRule(surfaces: ["weiß", "weiss"], lemma: "wissen", subjects: germanSubjects, copulas: germanCopulas, modifiers: germanModifiers)],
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

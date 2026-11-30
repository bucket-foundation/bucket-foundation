import Foundation

public enum PhraseMeaning {
    public static func text(_ phrase: String, lang: String, in ex: Exercise, revealed: Bool) -> String? {
        guard revealed, lang != ex.root else { return nil }
        let found = target(phrase, lang, ex) ?? option(phrase, lang, ex)
        return found.flatMap { $0.isEmpty ? nil : $0 }
    }

    static func target(_ phrase: String, _ lang: String, _ ex: Exercise) -> String? {
        let isAnswer = phrase == ex.answer && lang == ex.answerLang
        let isPrompt = phrase == ex.prompt && lang == ex.promptLang
        guard isAnswer || isPrompt, ex.kind != .gender, ex.kind != .conjugate else { return nil }
        if let meaning = ex.meaning, !meaning.isEmpty { return meaning }
        if isAnswer, ex.promptLang == ex.root { return ex.prompt }
        if isPrompt, ex.answerLang == ex.root { return ex.answer }
        return nil
    }

    static func option(_ phrase: String, _ lang: String, _ ex: Exercise) -> String? {
        guard ex.options?.contains(phrase) == true, lang == ex.optionLangs?[phrase] ?? ex.answerLang else { return nil }
        if let meaning = ex.optionMeanings?[phrase] { return meaning }
        return ex.kind == .choose && lang != ex.answerLang && ex.promptLang == ex.root ? ex.prompt : nil
    }
}

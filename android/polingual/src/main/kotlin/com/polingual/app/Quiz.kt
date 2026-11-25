package com.polingual.app

import foundation.bucket.core.auth.KeyValue
import kotlin.math.roundToInt

data class QuizQuestion(val id: String, val title: String, val options: List<Pair<String, String>>)

data class QuizPlan(val goal: String, val schedule: String, val words: Int, val weeks: Int?, val focus: String, val reason: String)

object Quiz {
    const val KEY_PREFIX = "polingual.quiz."
    const val MOTIVATION_AFTER = 4
    const val EXERCISES_PER_MINUTE = 4
    const val NEW_PER_LANG_PER_DAY = 5

    val QUESTIONS = listOf(
        QuizQuestion("reason", "Why are you learning?", listOf("travel" to "Travel", "family" to "Family and friends", "work" to "Work", "school" to "School", "culture" to "Books, film and music", "brain" to "Keep my mind sharp")),
        QuizQuestion("deadline", "When do you want to hold a conversation?", listOf("1" to "In 1 month", "3" to "In 3 months", "6" to "In 6 months", "12" to "In a year", "none" to "No date, I am in it for good")),
        QuizQuestion("minutes", "How many minutes a day can you give?", listOf("5" to "5 minutes", "10" to "10 minutes", "15" to "15 minutes", "20" to "20 minutes")),
        QuizQuestion("level", "How much do you know already?", listOf("new" to "Nothing yet", "words" to "A few words", "basics" to "Simple sentences", "talk" to "I can hold a short chat")),
        QuizQuestion("days", "How many days a week will you study?", listOf("3" to "3 days", "5" to "5 days", "7" to "Every day")),
        QuizQuestion("time", "When in the day will you study?", listOf("morning" to "Morning", "lunch" to "Lunch break", "evening" to "Evening", "bed" to "Before bed")),
        QuizQuestion("focus", "What do you want to get good at first?", listOf("speak" to "Speaking", "listen" to "Listening", "read" to "Reading", "all" to "A bit of each")),
        QuizQuestion("tried", "Have you studied a language before?", listOf("never" to "This is my first", "apps" to "With other apps", "class" to "In a class", "abroad" to "Living abroad")),
    )

    fun screen(id: String) = "quiz_$id"

    fun read(kv: KeyValue): Map<String, String> = QUESTIONS.mapNotNull { q ->
        kv.get(KEY_PREFIX + q.id)?.takeIf { v -> q.options.any { it.first == v } }?.let { q.id to it }
    }.toMap()

    fun save(kv: KeyValue, id: String, value: String) = kv.set(KEY_PREFIX + id, value)

    fun lessonLimit(answers: Map<String, String>): Int? = answers["minutes"]?.toIntOrNull()?.takeIf { it > 0 }?.let { it * EXERCISES_PER_MINUTE }

    private fun label(id: String, value: String?): String = QUESTIONS.firstOrNull { it.id == id }?.options?.firstOrNull { it.first == value }?.second ?: ""

    fun plan(answers: Map<String, String>, languages: List<String>): QuizPlan {
        val minutes = answers["minutes"]?.toIntOrNull() ?: 10
        val days = answers["days"]?.toIntOrNull() ?: 5
        val months = answers["deadline"]?.toIntOrNull()
        val weeks = months?.let { (it * 4.33).roundToInt() }
        val words = NEW_PER_LANG_PER_DAY * maxOf(1, languages.size) * days * (weeks ?: 12)
        val list = if (languages.size > 1) languages.dropLast(1).joinToString(", ") + " and " + languages.last() else languages.firstOrNull() ?: "your language"
        val goal = if (weeks != null) "Hold a short conversation in $list in ${label("deadline", answers["deadline"]).removePrefix("In ")}" else "Hold a short conversation in $list"
        val schedule = "$minutes minutes, ${if (days == 7) "every day" else "$days days a week"}, ${label("time", answers["time"]).lowercase()}"
        return QuizPlan(goal, schedule, words, weeks, label("focus", answers["focus"]), label("reason", answers["reason"]))
    }

    fun firstWord(items: List<Triple<Double, String?, String?>>): Pair<String, String>? =
        items.filter { (_, w, m) -> !w.isNullOrEmpty() && !m.isNullOrEmpty() && ' ' !in w }.minByOrNull { it.first }?.let { it.second!! to it.third!! }
}

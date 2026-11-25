package com.polingual.app

import foundation.bucket.core.auth.KeyValue
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNull
import kotlin.test.assertTrue

class QuizTest {
    private class Mem : KeyValue {
        val m = mutableMapOf<String, String>()
        override fun get(key: String) = m[key]
        override fun set(key: String, value: String?) { if (value == null) m.remove(key) else m[key] = value }
    }

    private val full = mapOf("reason" to "travel", "deadline" to "3", "minutes" to "15", "level" to "new", "days" to "5", "time" to "evening", "focus" to "speak", "tried" to "apps")

    @Test
    fun screenNamesMatchTheWeb() {
        assertEquals(8, Quiz.QUESTIONS.size)
        val web = listOf("quiz_reason", "quiz_deadline", "quiz_minutes", "quiz_level", "motivation", "quiz_days", "quiz_time", "quiz_focus", "quiz_tried", "languages", "plan", "micro_lesson")
        assertTrue(Funnel.SCREENS.containsAll(web))
    }

    @Test
    fun answersRoundTripAndBadValuesDrop() {
        val kv = Mem()
        full.forEach { (k, v) -> Quiz.save(kv, k, v) }
        assertEquals(full, Quiz.read(kv))
        Quiz.save(kv, "minutes", "99")
        assertNull(Quiz.read(kv)["minutes"])
    }

    @Test
    fun lessonLengthFollowsMinutes() {
        assertEquals(20, Quiz.lessonLimit(mapOf("minutes" to "5")))
        assertNull(Quiz.lessonLimit(emptyMap()))
    }

    @Test
    fun planEchoesAnswers() {
        val p = Quiz.plan(full, listOf("Spanish", "French"))
        assertEquals("Hold a short conversation in Spanish and French in 3 months", p.goal)
        assertEquals("15 minutes, 5 days a week, evening", p.schedule)
        assertEquals(13, p.weeks)
        assertEquals(5 * 2 * 5 * 13, p.words)
        assertNull(Quiz.plan(full + ("deadline" to "none"), listOf("Spanish")).weeks)
    }

    @Test
    fun firstWordIsLowestTierSingleWord() {
        val items = listOf(Triple(2.0, "perro", "dog"), Triple(1.0, "buenos días", "good morning"), Triple(1.0, "agua", "water"))
        assertEquals("agua" to "water", Quiz.firstWord(items))
    }
}

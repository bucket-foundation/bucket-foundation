package com.polingual.app

import kotlin.test.Test
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class EnjoyAskTest {
    private val day = EnjoyAsk.DAY_MS
    private val start = 1_000_000_000L

    @Test
    fun waitsForDayThreeOrAWeekStreak() {
        assertFalse(EnjoyAsk.due(1, 5, 5, start, null, start + day))
        assertTrue(EnjoyAsk.due(1, 5, 5, start, null, start + 2 * day))
        assertTrue(EnjoyAsk.due(7, 5, 5, start, null, start + day))
        assertFalse(EnjoyAsk.due(7, 10, 6, start, null, start + day))
        assertFalse(EnjoyAsk.due(7, 0, 0, start, null, start + day))
    }

    @Test
    fun asksAtMostOnceIn120Days() {
        assertFalse(EnjoyAsk.due(9, 5, 5, start, start + 3 * day, start + 100 * day))
        assertTrue(EnjoyAsk.due(9, 5, 5, start, start + 3 * day, start + 123 * day))
    }
}

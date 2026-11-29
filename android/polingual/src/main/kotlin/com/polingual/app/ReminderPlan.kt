package com.polingual.app

import foundation.bucket.core.engine.ItemKind
import foundation.bucket.core.engine.LangCorpus
import foundation.bucket.core.engine.LangItem
import foundation.bucket.core.engine.StudyState
import foundation.bucket.core.model.LangSystem
import java.time.LocalDate
import java.time.ZoneId
import java.time.ZonedDateTime

object ReminderPlan {
    const val WORD_HOUR = 9
    const val SAVER_MINUTE = 22 * 60
    const val RETURN_MS = 23L * 3_600_000L + 30L * 60_000L
    const val FALLBACK_MINUTE = 19 * 60
    const val DAY_MS = 86_400_000L

    const val QUIET_START = 21 * 60 + 30
    const val QUIET_END = 8 * 60

    fun outOfQuiet(atMs: Long, zone: ZoneId = ZoneId.systemDefault()): Long {
        val t = ZonedDateTime.ofInstant(java.time.Instant.ofEpochMilli(atMs), zone)
        val m = t.hour * 60 + t.minute
        val day = when {
            m >= QUIET_START -> t.toLocalDate().plusDays(1)
            m < QUIET_END -> t.toLocalDate()
            else -> return atMs
        }
        return day.atTime(QUIET_END / 60, QUIET_END % 60).atZone(zone).toInstant().toEpochMilli()
    }

    fun returnFire(lastStudyMs: Long, nowMs: Long, streak: Int, zone: ZoneId = ZoneId.systemDefault()): Long? =
        if (streak <= 0) null else outOfQuiet(lastStudyMs + RETURN_MS, zone).takeIf { it > nowMs }

    fun riskFire(nowMs: Long, streak: Int, studiedToday: Boolean, zone: ZoneId = ZoneId.systemDefault()): Long? {
        if (streak <= 0) return null
        val m = SAVER_MINUTE
        val now = ZonedDateTime.ofInstant(java.time.Instant.ofEpochMilli(nowMs), zone)
        fun fireOn(day: LocalDate) = day.atTime(m / 60, m % 60).atZone(zone).toInstant().toEpochMilli()
        val tonight = fireOn(now.toLocalDate())
        return if (!studiedToday && tonight > nowMs) tonight else fireOn(now.toLocalDate().plusDays(1))
    }

    fun nextWordOfDay(nowMs: Long, zone: ZoneId = ZoneId.systemDefault()): Long {
        val now = ZonedDateTime.ofInstant(java.time.Instant.ofEpochMilli(nowMs), zone)
        val today = now.toLocalDate().atTime(WORD_HOUR, 0).atZone(zone)
        return (if (today.isAfter(now)) today else today.plusDays(1)).toInstant().toEpochMilli()
    }

    fun usualMinute(minutes: List<Int>): Int = if (minutes.isEmpty()) FALLBACK_MINUTE else minutes.sorted()[minutes.size / 2]

    fun trialFire(trialEndMs: Long, nowMs: Long): Long? = (trialEndMs - DAY_MS).takeIf { it > nowMs }

    fun studied(state: StudyState?, day: LocalDate = LocalDate.now()) = state?.days?.contains(day.toString()) == true

    fun wordOfDay(system: LangSystem, corpus: LangCorpus, state: StudyState, day: String): LangItem? {
        fun covered(i: LangItem) = i.kind == ItemKind.Word && i.form(system.root) != null && system.targets.all { i.form(it) != null }
        val known = corpus.items.filter { i -> covered(i) && system.targets.any { state.started("$it:${i.id}") } }
        val pool = if (known.size >= 7) known else corpus.items.filter { covered(it) && it.tier <= 2 }
        if (pool.isEmpty()) return null
        var h = 1469598103934665603uL
        for (b in (system.id + day).toByteArray()) h = (h xor b.toUByte().toULong()) * 1099511628211uL
        return pool.sortedBy { it.id }[(h % pool.size.toULong()).toInt()]
    }
}

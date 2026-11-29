package foundation.bucket.core.engine

import kotlinx.serialization.Serializable

@Serializable
data class CardState(val reps: Int = 0, val lapses: Int = 0, val intervalDays: Double = 0.0, val due: Long = 0, val last: Long = 0)

@Serializable
data class StudyState(
    val cards: Map<String, CardState> = emptyMap(),
    val days: List<String> = emptyList(),
    val newToday: Map<String, Int> = emptyMap(),
    val newDay: String = "",
) {
    fun started(id: String) = cards[id]?.let { it.reps > 0 || it.lapses > 0 } ?: false

    val streak: Int get() = Streak.count(days)
}

object Streak {
    fun count(days: List<String>, today: String? = null): Int {
        if (days.isEmpty()) return 0
        val set = days.toSet()
        var d = java.time.LocalDate.parse(today ?: days.max())
        if (d.toString() !in set) d = d.minusDays(1)
        var n = 0
        while (d.toString() in set) { n += 1; d = d.minusDays(1) }
        return n
    }

    const val FREE_FREEZES = 2
    const val FREEZE_MILESTONE = 7

    data class Frozen(val streak: Int, val studiedToday: Boolean, val freezes: Int)

    fun withFreezes(days: List<String>, today: String): Frozen {
        val t = java.time.LocalDate.parse(today).toEpochDay()
        val sorted = days.mapNotNull { runCatching { java.time.LocalDate.parse(it).toEpochDay() }.getOrNull() }.filter { it <= t }.distinct().sorted()
        var streak = 0
        var freezes = FREE_FREEZES
        var prev = 0L
        for (d in sorted) {
            val missed = (d - prev - 1).toInt()
            if (streak > 0 && missed <= freezes) {
                freezes -= missed
                streak += 1
                if (streak % FREEZE_MILESTONE == 0) freezes = FREE_FREEZES
            } else {
                streak = 1
                freezes = FREE_FREEZES
            }
            prev = d
        }
        if (streak == 0) return Frozen(0, false, FREE_FREEZES)
        val studiedToday = prev == t
        val missedNow = if (studiedToday) 0 else (t - prev - 1).toInt()
        if (missedNow > freezes) return Frozen(0, false, FREE_FREEZES)
        return Frozen(streak, studiedToday, freezes - missedNow)
    }
}

enum class ExerciseKind(val needsSound: Boolean) { Recognize(false), Produce(false), Listen(true), TypeHeard(true), SpellHeard(true) }

data class Exercise(val word: GameWord, val kind: ExerciseKind, val prompt: String, val answer: String, val options: List<String>, val isNew: Boolean)

object Scheduler {
    const val DAY_MS = 86_400_000L
    const val RELEARN_MS = 10 * 60_000L

    fun grade(state: CardState, correct: Boolean, now: Long): CardState = if (correct) {
        val interval = if (state.reps == 0) 1.0 else maxOf(1.0, state.intervalDays * (if (state.lapses > 2) 1.8 else 2.5))
        state.copy(reps = state.reps + 1, intervalDays = interval, due = now + (interval * DAY_MS).toLong(), last = now)
    } else {
        state.copy(lapses = state.lapses + 1, intervalDays = 0.0, due = now + RELEARN_MS, last = now)
    }
}

object ExercisePicker {
    fun kind(isNew: Boolean, reps: Int, lapsed: Boolean, latin: Boolean, roll: Double, heritage: Boolean = false, sound: Boolean = true): ExerciseKind = when {
        isNew -> ExerciseKind.Recognize
        heritage && !latin && sound -> ExerciseKind.SpellHeard
        reps <= 1 || lapsed -> ExerciseKind.Produce
        reps == 2 -> if (roll < 0.5 && sound) ExerciseKind.Listen else ExerciseKind.Recognize
        !latin -> if (roll < 0.8 && sound) ExerciseKind.Listen else ExerciseKind.Produce
        roll < 0.85 || !sound -> ExerciseKind.Produce
        else -> ExerciseKind.TypeHeard
    }
}

class StudySession(
    corpus: LangCorpus,
    private val root: String,
    private val targets: List<String>,
    state: StudyState,
    private val day: String,
    private val now: Long,
    private val rng: SeededRandom,
    newPerLang: Int = 5,
    private val heritage: Set<String> = emptySet(),
    maxReviews: Int = 30,
    freq: FrequencyRank? = null,
    private val roll: (() -> Double)? = null,
    private val device: String = ReviewLog.deviceHash("", "android"),
    limit: Int? = null,
) {
    val tally = SoundTally()
    private var planned = 0
    private val deck = GameDeck(corpus, root, targets)
    var state: StudyState = if (state.newDay == day) state else state.copy(newDay = day, newToday = emptyMap())
        private set
    private val queue = ArrayDeque<Exercise>()
    var answered = 0
        private set
    var correct = 0
        private set
    val log = mutableListOf<LogRow>()
    val total: Int

    init {
        val due = this.state.cards.filter { (id, c) -> c.due <= now && id.substringBefore(':') in targets }
            .entries.sortedBy { it.value.due }.take(maxReviews)
            .mapNotNull { (id, _) -> deck.word(id.substringAfter(':'), id.substringBefore(':')) }
        val fresh = targets.flatMap { l ->
            val left = newPerLang - (this.state.newToday[l] ?: 0)
            val pool = deck.pool(l)
            val ordered = if (freq == null) pool else pool.sortedBy { e -> corpus.byId[e.itemId]?.let { freq.rank(it, l) } ?: FrequencyRank.UNRANKED }
            ordered.asSequence().filter { "$l:${it.itemId}" !in this.state.cards }.take(maxOf(0, left))
                .map { GameWord(it.itemId, l, it.form, it.gloss, root, GameWords.STARTER_RANK) }.toList()
        }
        val ordered = SessionMix.alternate(GameWords.balanced(due) + GameWords.balanced(fresh), { it.lang })
        (if (limit != null && limit > 0) ordered.take(limit) else ordered).forEach { queue.addLast(exercise(it, isNew = it.rank == GameWords.STARTER_RANK)) }
        total = queue.size
    }

    private fun roll(): Double = roll?.invoke() ?: ((rng.next() shr 11).toDouble() / 9007199254740992.0)

    private fun exercise(w: GameWord, isNew: Boolean): Exercise {
        val reps = state.cards[w.id]?.reps ?: 0
        val lapsed = (state.cards[w.id]?.lapses ?: 0) > 0
        val sound = SessionMix.soundAllowed(tally, SessionMix.startedCount(state, targets))
        val kind = ExercisePicker.kind(isNew, reps, lapsed, foundation.bucket.core.model.Lang.info[w.lang]?.latin != false, roll(), heritage = w.lang in heritage, sound = sound)
        if (!isNew) tally.record(kind, (planned++).toString())
        return when (kind) {
            ExerciseKind.Produce -> Exercise(w, ExerciseKind.Produce, w.gloss, w.form, mixed(listOf(w.form) + deck.foils(w, rng = rng), rng), false)
            ExerciseKind.TypeHeard, ExerciseKind.SpellHeard -> Exercise(w, kind, w.form, w.form, emptyList(), false)
            else -> {
                val wrong = mixed(deck.pool(w.lang).filter { it.gloss != w.gloss }, rng).map { it.gloss }.distinct().take(3)
                Exercise(w, kind, w.form, w.gloss, mixed(listOf(w.gloss) + wrong, rng), isNew)
            }
        }
    }

    private val deferred = ArrayDeque<Exercise>()
    val deferredCount: Int get() = deferred.size

    fun deferSoundCards(): Int {
        val sound = queue.filter { it.kind.needsSound }
        queue.removeAll(sound)
        deferred.addAll(sound)
        return sound.size
    }

    fun resumeDeferred() {
        while (deferred.isNotEmpty()) queue.addLast(deferred.removeFirst())
    }

    internal fun enqueue(ex: Exercise) { queue.addLast(ex) }

    val current: Exercise? get() = queue.firstOrNull()
    val finished: Boolean get() = queue.isEmpty()
    val remaining: Int get() = queue.size

    fun answerTyped(text: String): Verdict {
        val ex = current ?: return Verdict.Wrong
        val v = if (ex.kind == ExerciseKind.SpellHeard) Spelled.judge(text, listOf(ex.answer), ex.word.lang) else Typed.judge(text, listOf(ex.answer), ex.word.lang)
        grade(v != Verdict.Wrong)
        return v
    }

    fun answer(choice: String): Boolean = grade(choice == current?.answer)

    private fun grade(ok: Boolean): Boolean {
        val ex = queue.removeFirst()
        answered += 1
        if (ok) correct += 1
        val id = ex.word.id
        val prev = state.cards[id] ?: CardState()
        val graded = Scheduler.grade(prev, ok, now)
        log += LogRow.Review("$now-${log.size}", now, device, "UTC", root, id, if (ok) 3 else 1, if (prev.last > 0) (now - prev.last) / 86_400_000.0 else 0.0, prev.intervalDays, graded.intervalDays, null)
        val newCount = if (ex.isNew && id !in state.cards) mapOf(ex.word.lang to (state.newToday[ex.word.lang] ?: 0) + 1) else emptyMap()
        state = state.copy(
            cards = state.cards + (id to graded),
            newToday = state.newToday + newCount,
            days = if (day in state.days) state.days else (state.days + day).takeLast(400),
        )
        if (!ok) queue.addLast(exercise(ex.word.copy(rank = GameWords.MISSED_RANK), isNew = false))
        return ok
    }

    fun learnedWords(): List<GameWord> = state.cards.keys.mapNotNull { deck.word(it.substringAfter(':'), it.substringBefore(':')) }
}

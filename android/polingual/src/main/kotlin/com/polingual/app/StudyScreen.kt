package com.polingual.app

import foundation.bucket.core.ui.pl.*
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import foundation.bucket.core.engine.ExerciseKind
import foundation.bucket.core.engine.SeededRandom
import foundation.bucket.core.engine.StudySession
import foundation.bucket.core.engine.StudyState
import foundation.bucket.core.model.Lang
import foundation.bucket.core.ui.pl.Card
import foundation.bucket.core.ui.pl.ChoiceButton
import foundation.bucket.core.ui.pl.ChoiceState
import foundation.bucket.core.ui.pl.PL
import foundation.bucket.core.ui.pl.Pill
import foundation.bucket.core.ui.pl.PrimaryButton
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
fun StudyScreen(graph: Graph, done: () -> Unit) {
    var session by remember { mutableStateOf<StudySession?>(null) }
    var tick by remember { mutableIntStateOf(0) }
    var picked by remember { mutableStateOf<String?>(null) }
    var typed by remember { mutableStateOf("") }
    var typedVerdict by remember { mutableStateOf<foundation.bucket.core.engine.Verdict?>(null) }
    val scope = rememberCoroutineScope()
    var ready by remember { mutableStateOf<Boolean?>(null) }
    LaunchedEffect(Unit) {
        graph.probeUploadGate()
        ready = Ci14.step(graph.ci14Consent(), graph.ci14, System.currentTimeMillis()) == null
    }
    LaunchedEffect(ready) {
        if (ready != true) return@LaunchedEffect
        val app = graph.store.current()
        val system = app.system ?: return@LaunchedEffect
        val corpus = foundation.bucket.core.engine.InputExperiment.withoutHeldOut(graph.corpus.load(), graph.heldOut(system.targets))
        val heritage = StudyHeritage.of(system.targets, com.polingual.app.play.PlayAssets.alphabets(graph.context).first)
        session = StudySession(corpus, system.root, system.targets, app.study[system.id] ?: StudyState(), today(), System.currentTimeMillis(), SeededRandom(System.nanoTime().toULong()), heritage = heritage, freq = graph.corpus.frequency(system.targets), limit = Quiz.lessonLimit(Quiz.read(graph.kv)))
    }
    val s = session
    val input = rememberInputPlan(graph, s)
    var corpus by remember { mutableStateOf<foundation.bucket.core.engine.LangCorpus?>(null) }
    LaunchedEffect(Unit) { corpus = graph.corpus.load() }
    Page("Study", back = done, stickers = listOf(Sticker("torn-label", Alignment.CenterStart, 100.dp, -7f), Sticker("seal", Alignment.TopEnd, 52.dp, 9f), Sticker("pebble", Alignment.BottomEnd, 40.dp, -6f, dx = (-12).dp))) {
        if (ready == null) { EmptyState("ink-dot", "Loading your session."); return@Page }
        if (ready == false) { Ci14Panel(graph) { ready = true }; return@Page }
        if (s == null) { EmptyState("ink-dot", "Loading your session."); return@Page }
        Ci14Leave(graph)
        tick.let { }
        val silentNow by graph.silent.collectAsState()
        LaunchedEffect(silentNow, s) { if (silentNow) s.deferSoundCards() else s.resumeDeferred(); tick += 1 }
        if (SoundRules.onlySoundLeft(silentNow, s.remaining, s.deferredCount)) {
            NeedsSound(graph, "The rest of this session")
            return@Page
        }
        if (input != null && InputStep(graph, input, s) { tick += 1 }) return@Page
        val ex = s.current
        if (ex == null) { input?.end(s.view()); LaunchedEffect(s) { graph.recordStudy(s.log.toList()) }; SessionDone(graph, s, { if (FirstLesson.counts(s.answered)) { graph.kv.set(FirstLesson.KEY, "1"); graph.track("first_lesson") } }, done); return@Page }
        SilentSwitch(graph, compact = true)
        LinearProgressIndicator(progress = { s.answered.toFloat() / maxOf(1, s.answered + s.remaining) }, modifier = Modifier.fillMaxWidth(), color = PL.Malachite)
        ExerciseHeader(ex)
        Text(StudyCopy.instruction(ex.kind, Lang.name(ex.word.lang)), color = PL.InkDim)
        ExercisePrompt(graph, ex, corpus, revealed = picked != null || typedVerdict != null)
        if (ex.kind == ExerciseKind.TypeHeard || ex.kind == ExerciseKind.SpellHeard) TypedAnswer(ex, typed, typedVerdict, { typed = it }, { typedVerdict = it })
        ex.options.forEach { o ->
            val state = when {
                picked == null -> ChoiceState.Idle
                o == ex.answer -> ChoiceState.Right
                o == picked -> ChoiceState.Wrong
                else -> ChoiceState.Dim
            }
            ChoiceButton(o, state) { if (picked == null) { picked = o; graph.voice.speak(ex.word.form, ex.word.lang, auto = true) } }
        }
        val save: (() -> Unit) -> Unit = { reset -> scope.launch { saveStudy(graph, s); reset(); tick += 1 } }
        if (typedVerdict != null) AnsweredNext(ex, corpus, graph) { s.answerTyped(typed); save { typed = ""; typedVerdict = null } }
        picked?.let { chosen -> AnsweredNext(ex, corpus, graph) { s.answer(chosen); save { picked = null } } }
    }
}

@Composable
private fun ExercisePrompt(graph: Graph, ex: foundation.bucket.core.engine.Exercise, corpus: foundation.bucket.core.engine.LangCorpus?, revealed: Boolean) {
    if (ex.kind.needsSound) {
        val seen = revealed || StudyCopy.showsScriptWithSound(ex.kind, ex.word.lang)
        val reading = corpus?.byId?.get(ex.word.itemId)?.readings?.get(ex.word.lang)?.let { it.roman ?: it.kana ?: it.ipa }
        WordCard(ex.word.lang, if (seen) ex.word.form else "· · ·", ipa = if (seen) reading else null, onSpeak = { graph.voice.speak(ex.word.form, ex.word.lang) })
        LaunchedEffect(ex) { graph.voice.speak(ex.word.form, ex.word.lang, auto = true) }
    } else {
        WordCard(ex.word.lang, ex.prompt, onSpeak = if (ex.kind == ExerciseKind.Recognize) ({ graph.voice.speak(ex.word.form, ex.word.lang) }) else null)
        LaunchedEffect(ex) { if (ex.kind == ExerciseKind.Recognize) graph.voice.speak(ex.word.form, ex.word.lang, auto = true) }
    }
}

@Composable
private fun TypedAnswer(ex: foundation.bucket.core.engine.Exercise, typed: String, verdict: foundation.bucket.core.engine.Verdict?, onType: (String) -> Unit, onCheck: (foundation.bucket.core.engine.Verdict) -> Unit) {
    if (verdict == null) {
        androidx.compose.material3.OutlinedTextField(typed, onType, singleLine = true, label = { Text(if (ex.kind == ExerciseKind.SpellHeard) "Spell it in its own script" else "Type what you hear") }, modifier = Modifier.fillMaxWidth())
        PrimaryButton("Check", enabled = typed.isNotBlank()) { onCheck(foundation.bucket.core.engine.Typed.judge(typed, listOf(ex.answer), ex.word.lang)) }
    } else {
        Text(StudyCopy.verdict(verdict, ex.answer), style = Type.title, color = if (verdict == foundation.bucket.core.engine.Verdict.Wrong) PL.Vermilion else PL.Malachite)
    }
}

private suspend fun saveStudy(graph: Graph, s: StudySession) {
    val sys = graph.store.current().system ?: return
    graph.store.update { it.copy(study = it.study + (sys.id to s.state)) }
    graph.syncStudySoon()
    graph.reminders.noteStudy(syncedStreak(s.state))
}

@Composable
private fun AnsweredNext(ex: foundation.bucket.core.engine.Exercise, corpus: foundation.bucket.core.engine.LangCorpus?, graph: Graph, next: () -> Unit) {
    WordReveal(ex.word.lang, ex.word.form, ex.word.gloss, ex.word.itemId, corpus) { graph.voice.speak(ex.word.form, ex.word.lang) }
    PrimaryButton("Next", onClick = next)
}

@Composable
private fun SessionDone(graph: Graph, s: StudySession, mark: () -> Unit, done: () -> Unit) {
    LaunchedEffect(Unit) { mark() }
    EnjoyPrompt(graph, s.answered, s.correct, s.state.streak)
    EmptyState(if (s.total == 0) "pebble" else "streak-flame", if (s.total == 0) "Nothing due" else "Session done")
    Text(if (s.total == 0) "Come back tomorrow for new words, or play a game." else "${s.correct} of ${s.answered} right. Misses come back in your next session.", color = PL.InkDim)
    PrimaryButton("Back to Today", onClick = done)
}

@Composable
private fun ExerciseHeader(ex: foundation.bucket.core.engine.Exercise) {
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(Lang.flag(ex.word.lang))
        Text(Lang.name(ex.word.lang), style = Type.caps, color = PL.InkDim)
        if (ex.isNew) Pill("New", PL.Lapis)
    }
}

@Composable
private fun rememberInputPlan(graph: Graph, s: StudySession?): InputPlanState? {
    var input by remember { mutableStateOf<InputPlanState?>(null) }
    LaunchedEffect(s) {
        val st = s ?: return@LaunchedEffect
        val system = graph.store.current().system ?: return@LaunchedEffect
        input = InputPlanState.load(graph, st, system.targets, system.placement, system.id)
    }
    return input
}

@Composable
private fun InputStep(graph: Graph, input: InputPlanState, s: StudySession, changed: () -> Unit): Boolean {
    input.prepare(s.view())
    val stage = input.due(s.answered) ?: return false
    InputStageScreen(stage, input.lang, input.gloss) { rows, seconds -> input.finish(s.view(), rows, seconds); graph.recordStudy(s.log.toList()); changed() }
    return true
}

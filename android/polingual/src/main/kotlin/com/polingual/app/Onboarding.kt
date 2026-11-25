package com.polingual.app

import foundation.bucket.core.ui.pl.*
import androidx.compose.animation.AnimatedContent
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import foundation.bucket.core.model.Lang
import foundation.bucket.core.ui.pl.PL
import foundation.bucket.core.ui.pl.FlagTile
import foundation.bucket.core.ui.LocalPalette
import foundation.bucket.core.ui.pl.PlainLink
import foundation.bucket.core.ui.pl.PrimaryButton
import kotlinx.coroutines.launch
import java.util.Locale

object Interface {
    val deviceRoot: String get() = Locale.getDefault().language.takeIf { it in Lang.info } ?: "en"
}

private const val QUIZ_FIRST = 2
private val LANGUAGES_STEP = QUIZ_FIRST + Quiz.QUESTIONS.size
private val PLAN_STEP = LANGUAGES_STEP + 1
private val LESSON_STEP = PLAN_STEP + 1

private fun isQuizStep(step: Int, pause: Boolean) = step in QUIZ_FIRST until LANGUAGES_STEP && !pause

private fun buttonText(step: Int, pause: Boolean, busy: Boolean) = when { step == 0 -> "Get started"; step == 1 -> "Skip"; pause -> "Keep going"; step == PLAN_STEP -> "Commit to my goal"; busy -> "Setting up"; else -> "Continue" }

private fun screenFor(step: Int, pause: Boolean): String = when {
    step == 0 -> "welcome"
    step == 1 -> "heard_about"
    pause -> "motivation"
    step < LANGUAGES_STEP -> Quiz.screen(Quiz.QUESTIONS[step - QUIZ_FIRST].id)
    step == LANGUAGES_STEP -> "languages"
    step == PLAN_STEP -> "plan"
    else -> "micro_lesson"
}

@Composable
fun Onboarding(graph: Graph) {
    var step by remember { mutableStateOf(0) }
    var pause by remember { mutableStateOf(false) }
    var answers by remember { mutableStateOf(Quiz.read(graph.kv)) }
    val root = remember { Interface.deviceRoot }
    var targets by remember { mutableStateOf(listOf("fr", "es", "it", "de").filter { it != root }.take(3)) }
    var busy by remember { mutableStateOf(false) }
    var word by remember { mutableStateOf<Pair<String, String>?>(null) }
    val scope = rememberCoroutineScope()
    val p = LocalPalette.current
    LaunchedEffect(step, pause) { graph.track("onboarding_view", screenFor(step, pause)) }
    fun next() { step += 1 }
    fun finish(lessonDone: Boolean) = scope.launch {
        if (lessonDone) { graph.kv.set(FirstLesson.KEY, "1"); graph.track("first_lesson") }
        graph.store.update { it.copy(onboarded = true) }
    }
    val quizStep = isQuizStep(step, pause)
    GroundBox(Ground.Diagonal, Modifier.fillMaxSize()) { Column(Modifier.fillMaxSize()) { Box(Modifier.weight(1f).fillMaxWidth().safeDrawingPadding(), contentAlignment = Alignment.TopCenter) {
        Column(Modifier.widthIn(max = 560.dp).fillMaxSize().padding(PLSpace.s4)) {
            AnimatedContent(step to pause, modifier = Modifier.weight(1f), label = "step") { (s, paused) ->
                Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(18.dp)) {
                    when {
                        s == 0 -> Welcome()
                        s == 1 -> HeardAbout { key -> graph.track("heard_about", key); next() }
                        paused -> Motivation(answers["minutes"] ?: "10")
                        s < LANGUAGES_STEP -> QuizStep(s - QUIZ_FIRST, answers[Quiz.QUESTIONS[s - QUIZ_FIRST].id]) { id, v ->
                            Quiz.save(graph.kv, id, v)
                            answers = answers + (id to v)
                            if (s - QUIZ_FIRST + 1 == Quiz.MOTIVATION_AFTER) pause = true
                            next()
                        }
                        s == LANGUAGES_STEP -> Languages(root, targets) { targets = it }
                        s == PLAN_STEP -> PlanScreen(Quiz.plan(answers, targets.map { Lang.name(it) }))
                        else -> word?.let { (w, m) -> MicroLesson(graph, w, m, targets.first()) { finish(true) } }
                    }
                }
            }
            if (!quizStep && step != LESSON_STEP) PrimaryButton(
                text = buttonText(step, pause, busy),
                enabled = !(step == LANGUAGES_STEP && targets.isEmpty()) && !busy,
            ) {
                when {
                    pause -> pause = false
                    step < LANGUAGES_STEP -> next()
                    step == LANGUAGES_STEP -> scope.launch {
                        busy = true
                        graph.createSystem(root, targets)
                        val corpus = graph.corpus.load()
                        word = Quiz.firstWord(corpus.items.map { Triple(it.tier, it.form(targets.first()), it.form(root)) })
                        busy = false
                        next()
                    }
                    else -> if (word != null) next() else finish(false)
                }
            }
            if (step == LANGUAGES_STEP || step == LESSON_STEP) PlainLink("Skip for now", Modifier.align(Alignment.CenterHorizontally), onDark = true) { finish(step == LESSON_STEP) }
        }
    }
    FlagBand() } }
}

@Composable
private fun QuizStep(index: Int, picked: String?, pick: (String, String) -> Unit) {
    val q = Quiz.QUESTIONS[index]
    Text("Question ${index + 1} of ${Quiz.QUESTIONS.size}", style = Type.caps, color = PL.Paper)
    Text(q.title, style = Type.display, color = PL.Paper)
    q.options.forEach { (v, label) -> PrimaryButton(label, color = if (picked == v) PL.Vermilion else PL.Lapis) { pick(q.id, v) } }
}

@Composable
private fun Motivation(minutes: String) {
    Text("Halfway", style = Type.caps, color = PL.Paper)
    Text("$minutes minutes a day adds up", style = Type.display, color = PL.Paper)
    Text("Learners who say words out loud from day one remember more of them. Four more questions and your plan is ready.", color = PL.Paper)
}

@Composable
private fun PlanScreen(plan: QuizPlan) {
    Text("Your plan", style = Type.caps, color = PL.Paper)
    Text(plan.goal, style = Type.display, color = PL.Paper)
    PLCard {
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Why: ${plan.reason}")
            Text("Daily: ${plan.schedule}")
            Text("First focus: ${plan.focus}")
            Text(if (plan.weeks != null) "About ${plan.words} words by your date" else "About ${plan.words} words in 12 weeks")
        }
    }
}

@Composable
private fun MicroLesson(graph: Graph, word: String, meaning: String, lang: String, done: () -> Unit) {
    var typed by remember { mutableStateOf("") }
    var verdict by remember { mutableStateOf<foundation.bucket.core.engine.Verdict?>(null) }
    LaunchedEffect(word) { graph.voice.speak(word, lang) }
    Text("Your first word · ${Lang.name(lang)}", style = Type.caps, color = PL.Paper)
    Text(word, style = Type.display, color = PL.Paper)
    Text("It means $meaning. Listen, then type it.", color = PL.Paper)
    PrimaryButton("Hear it", color = PL.Lapis) { graph.voice.speak(word, lang) }
    androidx.compose.material3.OutlinedTextField(typed, { typed = it }, Modifier.fillMaxWidth(), singleLine = true)
    if (verdict == null || verdict == foundation.bucket.core.engine.Verdict.Wrong) {
        PrimaryButton("Check", enabled = typed.isNotBlank()) { verdict = foundation.bucket.core.engine.Typed.judge(typed, listOf(word), lang) }
        if (verdict == foundation.bucket.core.engine.Verdict.Wrong) Text("Close. Hear it once more and try again.", color = PL.Paper)
    } else {
        Text("You got it. That is word one of your plan.", color = PL.Paper)
        PrimaryButton("Continue") { done() }
    }
}

@Composable
private fun HeardAbout(answer: (String) -> Unit) {
    Text("How did you hear about Polingual?", style = Type.display, color = PL.Paper)
    Funnel.HEARD.forEach { (key, label) -> PrimaryButton(label, color = PL.Lapis) { answer(key) } }
}

@Composable
private fun Welcome() {
    val p = LocalPalette.current
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Art("seal", Modifier.size(44.dp), description = "Polingual")
        Text("polingual", style = Type.title, color = p.ink)
    }
    Text(
        buildAnnotatedString {
            append("Language learning for ")
            withStyle(SpanStyle(color = PL.Vermilion)) { append("multilingual") }
            append(" learners.")
        },
        style = Type.display, color = p.ink,
    )
    Stage(
        listOf(
            Sticker("ticket", Alignment.TopStart, 170.dp, -8f),
            Sticker("seal", Alignment.TopEnd, 92.dp, 10f, dy = 8.dp),
            Sticker("torn-label", Alignment.BottomStart, 140.dp, 6f, dx = 12.dp),
            Sticker("kente", Alignment.BottomEnd, 120.dp, -5f, dy = (-8).dp),
            Sticker("pebble", Alignment.Center, 54.dp, -12f, dx = 30.dp),
        ),
        height = 230.dp,
        outline = true,
    )
    PLCard { StreakFlame(100) }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun Languages(root: String, targets: List<String>, onChange: (List<String>) -> Unit) {
    val p = LocalPalette.current
    Text("Which languages?", style = Type.display, color = p.ink)
    Text("Each word comes back in every language you pick.", color = p.muted)
    Row(Modifier.fillMaxWidth().plSurface(PL.Card, PLRadius.lg).border(2.dp, PL.Hairline, RoundedCornerShape(PLRadius.lg)).padding(PLSpace.s3), horizontalArrangement = Arrangement.spacedBy(PLSpace.s3)) {
        if (targets.isEmpty()) Text("Pick at least one.", color = p.muted, modifier = Modifier.height(76.dp))
        targets.forEach { l ->
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                FlagTile(l)
                Text(Lang.name(l), style = Type.caps, color = p.ink)
            }
        }
    }
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        Lang.presets.forEach { preset ->
            val set = preset.targets.filter { it != root }
            PLPill("${preset.name} ${preset.targets.joinToString("") { Lang.flag(it) }}", active = set.toSet() == targets.toSet()) { onChange(set) }
        }
    }
    Spacer(Modifier.height(4.dp))
    Text("Or pick your own, up to ${Lang.MAX_TARGETS}", style = Type.caps, color = p.muted)
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Lang.codes.filter { it != root && it in setOf("es", "fr", "it", "pt", "de", "nl", "sv", "ru", "ja", "ar", "el", "fi", "hi", "ko", "pl") }.forEach { l ->
            val on = l in targets
            PLPill("${Lang.flag(l)} ${Lang.name(l)}", active = on) { onChange(if (on) targets - l else if (targets.size < Lang.MAX_TARGETS) targets + l else targets) }
        }
    }
}

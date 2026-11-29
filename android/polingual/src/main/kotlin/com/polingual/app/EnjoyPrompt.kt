package com.polingual.app

import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import android.content.Intent
import android.net.Uri
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import com.google.android.play.core.review.ReviewManagerFactory
import foundation.bucket.core.auth.KeyValue
import foundation.bucket.core.ui.pl.PlainLink
import kotlinx.coroutines.delay

object EnjoyAsk {
    const val LAST_KEY = "polingual.enjoy.lastAsk"
    const val DAY_MS = 86_400_000L
    const val FEEDBACK = "support@polingual.com"

    fun due(streak: Int, answered: Int, correct: Int, firstOpenMs: Long, lastMs: Long?, nowMs: Long): Boolean {
        if (answered < 5 || correct * 5 < answered * 4 || firstOpenMs <= 0) return false
        val quiet = lastMs == null || nowMs - lastMs >= 120 * DAY_MS
        return quiet && (nowMs - firstOpenMs >= 2 * DAY_MS || streak >= 7)
    }

    fun claim(kv: KeyValue, streak: Int, answered: Int, correct: Int, firstOpenMs: Long, nowMs: Long): Boolean {
        if (!due(streak, answered, correct, firstOpenMs, kv.get(LAST_KEY)?.toLongOrNull(), nowMs)) return false
        kv.set(LAST_KEY, nowMs.toString())
        return true
    }

    fun firstOpen(context: Context): Long =
        runCatching { context.packageManager.getPackageInfo(context.packageName, 0).firstInstallTime }.getOrDefault(0L)
}

private tailrec fun Context.activity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.activity()
    else -> null
}

@Composable
fun EnjoyPrompt(graph: Graph, answered: Int, correct: Int, streak: Int) {
    val context = LocalContext.current
    var asking by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) {
        if (EnjoyAsk.claim(graph.kv, streak, answered, correct, EnjoyAsk.firstOpen(context), System.currentTimeMillis())) {
            delay(1200)
            asking = true
        }
    }
    if (!asking) return
    AlertDialog(
        onDismissRequest = { asking = false },
        title = { Text("Enjoying Polingual?") },
        text = { Text("Your answer helps us decide what to build next.") },
        confirmButton = {
            PlainLink("Yes") {
                asking = false
                val activity = context.activity() ?: return@PlainLink
                val manager = ReviewManagerFactory.create(activity)
                manager.requestReviewFlow().addOnCompleteListener { t -> if (t.isSuccessful) manager.launchReviewFlow(activity, t.result) }
            }
        },
        dismissButton = {
            PlainLink("No") {
                asking = false
                val mail = Intent(Intent.ACTION_SENDTO, Uri.parse("mailto:${EnjoyAsk.FEEDBACK}?subject=" + Uri.encode("Polingual feedback")))
                runCatching { context.startActivity(mail) }
            }
        },
    )
}

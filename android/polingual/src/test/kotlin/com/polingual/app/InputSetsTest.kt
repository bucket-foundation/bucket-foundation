package com.polingual.app

import kotlinx.coroutines.runBlocking
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.int
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import org.junit.Assume.assumeTrue
import java.io.File
import java.nio.file.Files
import java.security.MessageDigest
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotNull

class InputSetsTest {
    @Test
    fun everyLanguageInBothInputSetsLoadsThroughTheRepo() = runBlocking {
        val root = System.getenv("POLINGUAL_INPUT_SETS")
        assumeTrue(root != null)
        val sets = listOf("clean", "rollback").map { set ->
            val source = File(root!!, set)
            val raw = File(source, "manifest.json").readBytes()
            val cache = Files.createTempDirectory("sets").toFile()
            val repo = InputRepo(cache, "https://x.test/input") { url -> File(source, url.substringAfterLast('/')).takeIf { it.isFile }?.readText() }
            val counts = Json.parseToJsonElement(raw.decodeToString()).jsonObject["langs"]!!.jsonObject.map { (lang, value) ->
                val b = assertNotNull(repo.bundle(lang), "$set $lang")
                assertEquals(lang, b.lang)
                assertEquals(value.jsonObject["items"]!!.jsonPrimitive.int, b.items.size, "$set $lang")
                assertEquals(value.jsonObject["units"]!!.jsonPrimitive.int, b.units.size, "$set $lang")
                "\"$lang\":[${b.items.size},${b.units.size}]"
            }
            cache.deleteRecursively()
            val sha = MessageDigest.getInstance("SHA-256").digest(raw).joinToString("") { "%02x".format(it) }
            "\"$set\":{\"manifestSha256\":\"$sha\",\"counts\":{${counts.joinToString(",")}}}"
        }.joinToString(",")
        File(root!!, "parsers").mkdirs()
        File(root, "parsers/kotlin.json").writeText("{$sets}")
    }
}

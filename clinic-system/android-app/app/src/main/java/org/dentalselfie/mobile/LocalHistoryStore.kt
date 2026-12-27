package org.dentalselfie.mobile

import android.content.Context
import android.graphics.Bitmap
import android.graphics.RectF
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.UUID

internal object HistoryIndex {
    fun withoutEntry(raw: String, id: String): String {
        val entries = JSONArray(raw)
        val kept = JSONArray()
        for (index in 0 until entries.length()) {
            val item = entries.optJSONObject(index) ?: continue
            if (item.optString("id") != id) kept.put(item)
        }
        return kept.toString()
    }
}

internal class LocalHistoryStore(context: Context) {
    private val app = context.applicationContext
    private val prefs = app.getSharedPreferences("dentalselfie_history", Context.MODE_PRIVATE)
    private val folder = File(app.filesDir, "cases").apply { mkdirs() }
    private val chats = app.getSharedPreferences("scan_chats_v1", Context.MODE_PRIVATE)

    private fun valid(scope: String): Boolean {
        val id = scope.substringAfter(':')
        return scope.substringBefore(':') in setOf("patient", "dentist") &&
            UUID.fromString(id).toString() == id && File(folder, "$id.jpg").isFile
    }

    fun chat(scope: String): String? = if (valid(scope)) chats.getString(scope, null) else null

    fun writeChat(scope: String, ciphertext: String?): Boolean = synchronized(HistoryIndex) {
        valid(scope) && chats.edit().putString(scope, ciphertext).commit()
    }

    private fun forgetChats(id: String) = synchronized(HistoryIndex) {
        chats.edit().remove("patient:$id").remove("dentist:$id").apply()
    }

    data class Entry(val id: String, val group: String, val createdAt: Long, val image: String, val findings: JSONArray)

    fun save(group: String, image: Bitmap, findings: List<DentalFinding>): Entry {
        val id = UUID.randomUUID().toString()
        val imageName = "$id.jpg"
        File(folder, imageName).outputStream().use { image.compress(Bitmap.CompressFormat.JPEG, 92, it) }
        val boxes = JSONArray()
        findings.forEach { finding ->
            boxes.put(JSONObject().apply {
                put("model", finding.model.id)
                put("score", finding.score.toDouble())
                put("x1", finding.bounds.left / image.width)
                put("y1", finding.bounds.top / image.height)
                put("x2", finding.bounds.right / image.width)
                put("y2", finding.bounds.bottom / image.height)
            })
        }
        val entry = JSONObject().apply {
            put("id", id); put("group", group); put("createdAt", System.currentTimeMillis())
            put("image", imageName); put("findings", boxes)
        }
        val all = JSONArray(prefs.getString("entries", "[]"))
        val next = JSONArray().put(entry)
        for (index in 0 until minOf(all.length(), 19)) next.put(all.getJSONObject(index))
        for (index in 19 until all.length()) {
            val oldName = all.optJSONObject(index)?.optString("image") ?: continue
            File(folder, oldName).delete()
            forgetChats(all.getJSONObject(index).getString("id"))
        }
        prefs.edit().putString("entries", next.toString()).apply()
        return read(entry)
    }

    fun list(): List<Entry> {
        val all = JSONArray(prefs.getString("entries", "[]"))
        return (0 until all.length()).mapNotNull { index -> runCatching { read(all.getJSONObject(index)) }.getOrNull() }
    }

    fun delete(entry: Entry): Boolean {
        if (list().none { it.id == entry.id }) return false
        val remaining = HistoryIndex.withoutEntry(prefs.getString("entries", "[]") ?: "[]", entry.id)
        val image = File(folder, entry.image)
        if (image.exists() && !image.delete()) return false
        forgetChats(entry.id)
        return prefs.edit().putString("entries", remaining).commit()
    }

    fun open(entry: Entry): Pair<Bitmap, List<DentalFinding>> {
        val bitmap = android.graphics.BitmapFactory.decodeFile(File(folder, entry.image).absolutePath)
            ?: error("Saved image is unavailable")
        val findings = (0 until entry.findings.length()).mapNotNull { index ->
            val item = entry.findings.optJSONObject(index) ?: return@mapNotNull null
            val model = DentalModels.all.firstOrNull { it.id == item.optString("model") } ?: return@mapNotNull null
            DentalFinding(model, RectF(
                item.optDouble("x1").toFloat() * bitmap.width,
                item.optDouble("y1").toFloat() * bitmap.height,
                item.optDouble("x2").toFloat() * bitmap.width,
                item.optDouble("y2").toFloat() * bitmap.height,
            ), item.optDouble("score").toFloat())
        }
        return bitmap to findings
    }

    private fun read(item: JSONObject) = Entry(
        id = item.getString("id"), group = item.getString("group"), createdAt = item.getLong("createdAt"),
        image = item.getString("image"), findings = item.optJSONArray("findings") ?: JSONArray()
    )
}

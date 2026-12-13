package org.dentalselfie.mobile

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

internal class RemoteCaseStore(context: Context) {
    private val preferences = context.applicationContext.getSharedPreferences("dentalselfie_remote_cases", Context.MODE_PRIVATE)

    data class Entry(val id: String, val apiBase: String, val alias: String, val sentAt: Long)

    fun add(id: String, apiBase: String, alias: String) {
        if (id.isBlank()) return
        val existing = JSONArray(preferences.getString("cases", "[]"))
        val next = JSONArray().put(JSONObject().apply {
            put("id", id); put("apiBase", apiBase); put("alias", alias); put("sentAt", System.currentTimeMillis())
        })
        var retained = 0
        for (index in 0 until existing.length()) {
            val row = existing.optJSONObject(index) ?: continue
            if (row.optString("id") == id || retained >= 19) continue
            next.put(row); retained++
        }
        preferences.edit().putString("cases", next.toString()).apply()
    }

    fun list(): List<Entry> {
        val rows = JSONArray(preferences.getString("cases", "[]"))
        return (0 until rows.length()).mapNotNull { index ->
            val row = rows.optJSONObject(index) ?: return@mapNotNull null
            val id = row.optString("id")
            val base = row.optString("apiBase")
            if (id.isBlank() || base.isBlank()) null else Entry(id, base, row.optString("alias", "Bệnh nhân"), row.optLong("sentAt"))
        }
    }
}

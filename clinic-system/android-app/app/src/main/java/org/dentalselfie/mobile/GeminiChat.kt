package org.dentalselfie.mobile

import android.app.Activity
import android.app.AlertDialog
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.text.InputType
import android.util.Base64
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.WebView
import android.widget.EditText
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONObject
import java.net.URL
import java.security.KeyStore
import java.util.concurrent.atomic.AtomicBoolean
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec
import javax.net.ssl.HttpsURLConnection
import kotlin.concurrent.thread

class GeminiChat(private val activity: Activity, private val web: WebView) {
    private val prefs = activity.getSharedPreferences("chat_credentials", 0)
    private val alias = "DentalSelfie.Gemini"
    private val busy = AtomicBoolean()
    private val prompt by lazy { activity.assets.open("dental-chat.txt").bufferedReader().use { it.readText() } }

    private fun store() = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
    private fun encrypt(value: String, alias: String, scope: String? = null): String {
        val secret = store().getKey(alias, null) as? SecretKey ?: KeyGenerator
            .getInstance("AES", "AndroidKeyStore").apply {
                init(KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                    .setBlockModes("GCM").setEncryptionPaddings("NoPadding").build())
            }.generateKey()
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, secret)
        if (scope != null) cipher.updateAAD(scope.toByteArray())
        val encrypted = cipher.iv + cipher.doFinal(value.toByteArray())
        return Base64.encodeToString(encrypted, Base64.NO_WRAP)
    }

    private fun save(value: String) {
        check(prefs.edit().putString("key", encrypt(value, alias)).commit())
    }

    private fun readKey() = decrypt(requireNotNull(prefs.getString("key", null)), alias)

    private fun decrypt(value: String, alias: String, scope: String? = null): String {
        val bytes = Base64.decode(value, Base64.NO_WRAP)
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE, store().getKey(alias, null), GCMParameterSpec(128, bytes, 0, 12))
        if (scope != null) cipher.updateAAD(scope.toByteArray())
        return String(cipher.doFinal(bytes, 12, bytes.size - 12), Charsets.UTF_8)
    }

    private val history = LocalHistoryStore(activity)
    private val chatAlias = "DentalSelfie.ScanChat.v1"

    @JavascriptInterface fun loadChat(scope: String): String = runCatching {
        val data = history.chat(scope) ?: return ""
        decrypt(data, chatAlias, scope)
    }.getOrDefault("error")

    @JavascriptInterface fun saveChat(scope: String, json: String): Boolean = runCatching {
        require(json.length <= 240000)
        history.writeChat(scope, if (json.isEmpty()) null else encrypt(json, chatAlias, scope))
    }.getOrDefault(false)

    @JavascriptInterface fun configured() = prefs.contains("key")
    @JavascriptInterface fun settings() = activity.runOnUiThread {
        fun dp(value: Int) = (value * activity.resources.displayMetrics.density).toInt()
        val teal = android.graphics.Color.rgb(17, 97, 84)
        val input = EditText(activity).apply {
            hint = "Paste API key"
            setTextColor(android.graphics.Color.rgb(25, 53, 47))
            setHintTextColor(android.graphics.Color.rgb(92, 115, 106))
            background = android.graphics.drawable.GradientDrawable().apply {
                cornerRadius = dp(13).toFloat()
                setColor(android.graphics.Color.rgb(248, 251, 249))
                setStroke(dp(1), teal)
            }
            setPadding(dp(14), dp(12), dp(14), dp(12))
            isSingleLine = true
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
            isSaveEnabled = false
            if (android.os.Build.VERSION.SDK_INT >= 26) importantForAutofill = android.view.View.IMPORTANT_FOR_AUTOFILL_NO
        }
        val status = if (configured()) "Key saved. Paste a new key to replace it." else "No key saved."
        val dialog = AlertDialog.Builder(activity).setTitle("AI chat settings")
            .setMessage("$status\nEncrypted on this device. Anyone using this app can spend your API quota.")
            .setView(android.widget.FrameLayout(activity).apply {
                setPadding(dp(22), dp(12), dp(22), dp(6))
                addView(input)
            }).setPositiveButton("Save", null).setNegativeButton("Cancel", null)
            .setNeutralButton("Remove key") { _, _ ->
                prefs.edit().clear().apply()
                runCatching { store().deleteEntry(alias) }
            }.create()
        dialog.window?.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        dialog.setOnDismissListener { input.text.clear() }
        dialog.show()
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
            val key = input.text.toString().trim().removePrefix("GEMINI_API_KEY=").trim()
            if (!key.matches(Regex("[A-Za-z0-9._-]{20,256}"))) input.error = "Enter a single API key."
            else runCatching { save(key) }.onSuccess {
                dialog.dismiss()
                Toast.makeText(activity, "Key saved on this device", Toast.LENGTH_SHORT).show()
            }.onFailure { input.error = "Could not save securely." }
        }
    }

    @JavascriptInterface fun ask(id: String, text: String, jpeg: String): Boolean {
        if (!id.matches(Regex("[0-9]{1,16}")) || text.length !in 1..120000 || jpeg.length > 4000000 || !configured() || !busy.compareAndSet(false,true)) return false
        thread {
            val answer = runCatching { generate(text, jpeg) }.getOrDefault("Chat unavailable. Check your connection and saved key, then try again.")
            busy.set(false)
            web.post {
                if (!activity.isDestroyed) web.evaluateJavascript("window.onDentalChat?.('$id', ${JSONObject.quote(answer)})", null)
            }
        }
        return true
    }

    private fun generate(text: String, jpeg: String): String {
        fun parts(value: String) = JSONObject().put("parts", JSONArray().put(JSONObject().put("text", value)))
        val content = parts(text).put("role","user")
        if (jpeg.isNotEmpty()) content.getJSONArray("parts").put(JSONObject().put("inlineData",
            JSONObject().put("mimeType", "image/jpeg").put("data", jpeg)))
        val schema = JSONObject("""{
          "type":"OBJECT","required":["answer","language","evidenceIds","context"],"properties":{
            "answer":{"type":"STRING"},
            "language":{"type":"STRING","enum":["vi","en","other"]},
            "evidenceIds":{"type":"ARRAY","items":{"type":"STRING"}},
            "context":{"type":"OBJECT","required":["imageAnalysis","modelAnalysis","conversation","requestedLanguage","regions"],
              "properties":{"imageAnalysis":{"type":"STRING"},"modelAnalysis":{"type":"STRING"},"conversation":{"type":"STRING"},
                "regions":{"type":"ARRAY","items":{"type":"OBJECT","required":["area","arch","toothGroup","observation"],
                  "properties":{"area":{"type":"INTEGER"},"arch":{"type":"STRING","enum":["upper","lower","unknown"]},
                  "toothGroup":{"type":"STRING","enum":["incisor","canine","premolar","molar","multiple","unknown"]},
                  "observation":{"type":"STRING"}}}},
                "requestedLanguage":{"type":"STRING"}}}
          }}""")
        val request = JSONObject().put("systemInstruction", parts(prompt))
            .put("contents", JSONArray().put(content))
            .put("generationConfig", JSONObject().put("maxOutputTokens", 6144)
                .put("responseMimeType","application/json").put("responseSchema",schema))
        val conn = URL("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent").openConnection() as HttpsURLConnection
        try {
            conn.instanceFollowRedirects = false
            conn.connectTimeout = 10000
            conn.readTimeout = 30000
            conn.requestMethod = "POST"
            conn.doOutput = true
            conn.setRequestProperty("Content-Type", "application/json")
            conn.setRequestProperty("x-goog-api-key", readKey())
            conn.outputStream.use { it.write(request.toString().toByteArray()) }
            when (conn.responseCode) {
                400, 401, 403 -> return "Check the API key and model access in AI chat settings."
                429 -> return "AI chat quota or rate limit reached. Try again later."
                503 -> return "AI chat is temporarily busy. Try again in a moment."
                200 -> Unit
                else -> return "AI chat is unavailable. Try again later."
            }
            val result = JSONObject(conn.inputStream.bufferedReader().use { it.readText() })
            val candidate = result.optJSONArray("candidates")?.optJSONObject(0)
            if (candidate?.optString("finishReason") != "STOP") return "No complete reply. Please rephrase your question."
            val output = candidate.getJSONObject("content").getJSONArray("parts")
            return (0 until output.length()).map { output.getJSONObject(it) }.filterNot { it.optBoolean("thought") }
                .joinToString("") { it.optString("text") }.trim().ifEmpty { "Please rephrase your question." }
        } finally { conn.disconnect() }
    }
}

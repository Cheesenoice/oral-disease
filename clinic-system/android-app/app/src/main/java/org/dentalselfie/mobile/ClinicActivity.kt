package org.dentalselfie.mobile

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.graphics.BitmapFactory
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.View
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.WebChromeClient
import android.webkit.ValueCallback
import android.net.Uri
import android.webkit.JavascriptInterface
import android.webkit.PermissionRequest
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.Executors
import java.io.ByteArrayInputStream
import java.io.File
import java.io.IOException
import android.content.pm.PackageManager

class ClinicActivity : Activity() {
    private lateinit var clinic: WebView
    private val origin = "https://clinic.dentalselfie.invalid"
    private var fileCallback: ValueCallback<Array<Uri>>? = null
    private var cameraPermissionRequest: PermissionRequest? = null
    private val cameraPermissionRequestCode = 4203

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(248, 247, 241)
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR
        clinic = WebView(this)
        clinic.webChromeClient = object : WebChromeClient() {
            override fun onPermissionRequest(request: PermissionRequest) {
                runOnUiThread {
                    if (request.resources.any { it != PermissionRequest.RESOURCE_VIDEO_CAPTURE }) {
                        request.deny()
                        return@runOnUiThread
                    }
                    if (checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
                        request.grant(arrayOf(PermissionRequest.RESOURCE_VIDEO_CAPTURE))
                    } else {
                        cameraPermissionRequest = request
                        requestPermissions(arrayOf(Manifest.permission.CAMERA), cameraPermissionRequestCode)
                    }
                }
            }

            override fun onShowFileChooser(webView: WebView, callback: ValueCallback<Array<Uri>>, params: FileChooserParams): Boolean {
                fileCallback?.onReceiveValue(null)
                fileCallback = callback
                return try { startActivityForResult(params.createIntent(), 4102); true }
                catch (_: Exception) { fileCallback = null; false }
            }
        }
        clinic.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            mediaPlaybackRequiresUserGesture = false
            allowFileAccess = false
            allowContentAccess = false
        }
        clinic.addJavascriptInterface(inference, "DentalSelfieNative")
        clinic.addJavascriptInterface(GeminiChat(this, clinic), "DentalChat")
        clinic.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val uri = request.url
                if (request.isForMainFrame && request.hasGesture() && uri.scheme == "https" &&
                    uri.authority in setOf("pubmed.ncbi.nlm.nih.gov", "pmc.ncbi.nlm.nih.gov", "www.nidcr.nih.gov",
                        "my.clevelandclinic.org", "www.nhs.uk", "www.aapd.org", "www.efp.org", "pure.rug.nl")) {
                    runCatching { startActivity(Intent(Intent.ACTION_VIEW, uri).addCategory(Intent.CATEGORY_BROWSABLE)) }
                        .onFailure { android.widget.Toast.makeText(this@ClinicActivity, "No browser available", android.widget.Toast.LENGTH_SHORT).show() }
                    return true
                }
                return request.url.toString().substringBefore('#') != "$origin/"
            }

            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse {
                val uri = request.url
                val path = uri.path.orEmpty().removePrefix("/").ifEmpty { "index.html" }
                if (uri.scheme == "https" && uri.authority == "clinic.dentalselfie.invalid" &&
                    path.split('/').all { it.matches(Regex("[a-zA-Z0-9_.-]+")) && it != ".." }) {
                    val mime = when (path.substringAfterLast('.')) {
                        "html" -> "text/html"
                        "js", "mjs" -> "application/javascript"
                        "pdf" -> "application/pdf"
                        "css" -> "text/css"
                        "svg" -> "image/svg+xml"
                        "png" -> "image/png"
                        "jpg", "jpeg" -> "image/jpeg"
                        "gif" -> "image/gif"
                        "avif" -> "image/avif"
                        "webp" -> "image/webp"
                        "woff2" -> "font/woff2"
                        "woff" -> "font/woff"
                        "json" -> "application/json"
                        else -> "application/octet-stream"
                    }
                    try {
                        return WebResourceResponse(mime, null, assets.open("clinic/$path"))
                    } catch (_: IOException) { /* Return a local 404 for missing resources. */ }
                }
                return WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", emptyMap(), ByteArrayInputStream(byteArrayOf()))
            }
        }
        setContentView(clinic)
        if (savedInstanceState == null || clinic.restoreState(savedInstanceState) == null) clinic.loadUrl("$origin/")
    }

    @Deprecated("Android runtime permission callback")
    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode != cameraPermissionRequestCode) return
        val request = cameraPermissionRequest ?: return
        cameraPermissionRequest = null
        if (grantResults.firstOrNull() == PackageManager.PERMISSION_GRANTED) {
            request.grant(arrayOf(PermissionRequest.RESOURCE_VIDEO_CAPTURE))
        } else request.deny()
    }

    @Deprecated("Android file chooser callback")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == 4102) {
            val callback = fileCallback ?: return
            fileCallback = null
            callback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(resultCode, data))
        }
    }

    private val inference by lazy { LocalInferenceBridge() }

    override fun onDestroy() {
        inference.close()
        super.onDestroy()
    }

    private inner class LocalInferenceBridge {
        private val worker = Executors.newSingleThreadExecutor()
        private val main = Handler(Looper.getMainLooper())
        private val detector by lazy { DentalDetector(applicationContext) }
        private val history by lazy { LocalHistoryStore(applicationContext) }

        fun close() {
            worker.execute { detector.close() }
            worker.shutdown()
        }

        @JavascriptInterface
        fun reviewScan(id: String, modelId: String, token: String) {
            if (!token.matches(Regex("[0-9]{1,16}"))) return
            worker.execute {
                val result = runCatching {
                    val entry = history.list().first { it.id == id }
                    val group = if (entry.group == "disease") DentalModels.all.take(3) else DentalModels.all.drop(3)
                    val model = group.first { it.id == modelId }
                    val image = BitmapFactory.decodeFile(File(filesDir, "cases/${entry.image}").absolutePath)
                        ?: error("Saved photo unavailable")
                    try {
                        val boxes = JSONArray()
                        detector.predict(model, image, review = true).sortedByDescending { it.score }.forEach { f ->
                            boxes.put(JSONObject().apply {
                                put("model", model.id); put("label", model.title); put("score", f.score.toDouble())
                                put("x", f.bounds.left / image.width); put("y", f.bounds.top / image.height)
                                put("w", f.bounds.width() / image.width); put("h", f.bounds.height() / image.height)
                            })
                        }
                        JSONObject().put("boxes", boxes).put("threshold", (model.displayThreshold * 100).toInt())
                    } finally { image.recycle() }
                }.getOrElse { JSONObject().put("error", true) }
                main.post {
                    if (!isDestroyed) clinic.evaluateJavascript("window.onScanReview?.('$token',$result)", null)
                }
            }
        }

        @JavascriptInterface
        fun analyzeImage(dataUrl: String, group: String, callback: String) {
            if (!callback.matches(Regex("[0-9]{1,9}")) || (group != "health" && group != "alignment") || dataUrl.length > 12_000_000) return
            worker.execute {
                val result = runCatching {
                    val encoded = dataUrl.substringAfter(",", "")
                    val bytes = Base64.decode(encoded, Base64.DEFAULT)
                    val image = BitmapFactory.decodeByteArray(bytes, 0, bytes.size) ?: error("Invalid image")
                    val models = if (group == "health") DentalModels.all.take(3) else DentalModels.all.drop(3)
                    val findings = models.flatMap { detector.predict(it, image) }
                    val entry = history.save(if (group == "health") "disease" else "aesthetics", image, findings)
                    val boxes = JSONArray()
                    findings.forEach { f -> boxes.put(JSONObject().apply {
                        put("model", f.model.id); put("label", f.model.title); put("score", f.score.toDouble())
                        put("x", f.bounds.left / image.width); put("y", f.bounds.top / image.height)
                        put("w", f.bounds.width() / image.width); put("h", f.bounds.height() / image.height)
                    }) }
                    image.recycle()
                    JSONObject().put("ok", true).put("id", entry.id).put("boxes", boxes)
                        .put("message", "On-device inference saved locally")
                }.getOrElse { JSONObject().put("ok", false).put("error", it.message ?: "Inference failed") }
                main.post { clinic.evaluateJavascript("window.__dentalResult($callback,${JSONObject.quote(result.toString())})", null) }
            }
        }

        @JavascriptInterface
        fun listLocalScans(): String {
            val rows = JSONArray()
            history.list().forEach { entry -> runCatching {
                val image = File(applicationContext.filesDir, "cases/${entry.image}")
                val findings = JSONArray()
                for (i in 0 until entry.findings.length()) {
                    val box = entry.findings.optJSONObject(i) ?: continue
                    val model = DentalModels.all.firstOrNull { it.id == box.optString("model") } ?: continue
                    findings.put(JSONObject().apply {
                        put("model", model.id); put("label", model.title); put("score", box.optDouble("score"))
                        put("x", box.optDouble("x1")); put("y", box.optDouble("y1"))
                        put("w", box.optDouble("x2") - box.optDouble("x1")); put("h", box.optDouble("y2") - box.optDouble("y1"))
                    })
                }
                rows.put(JSONObject().put("id", entry.id).put("group", entry.group).put("createdAt", entry.createdAt)
                    .put("image", "data:image/jpeg;base64," + Base64.encodeToString(image.readBytes(), Base64.NO_WRAP))
                    .put("boxes", findings))
            } }
            return rows.toString()
        }

        @JavascriptInterface
        fun deleteLocalScan(id: String): Boolean {
            if (!id.matches(Regex("[0-9a-fA-F-]{36}"))) return false
            val entry = history.list().firstOrNull { it.id == id } ?: return false
            return history.delete(entry)
        }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        clinic.saveState(outState)
        super.onSaveInstanceState(outState)
    }

    @Deprecated("Uses WebView history on Android back")
    override fun onBackPressed() {
        clinic.evaluateJavascript("""(function(){const sheet=document.querySelector('dialog.photo-chat[open]');if(!sheet)return false;const back=sheet.querySelector('.ev-reader header button');if(back)back.click();else sheet.close();return true})()""") { handled ->
            if (handled != "true") navigateBack()
        }
    }

    private fun navigateBack() {
        clinic.evaluateJavascript("""(function(){var close=document.querySelector('[role="dialog"] [aria-label="Close"]');if(close){close.click();return true}return false})()""") { closed ->
            if (closed != "true") {
                if (clinic.canGoBack()) clinic.goBack() else finish()
            }
        }
    }
}

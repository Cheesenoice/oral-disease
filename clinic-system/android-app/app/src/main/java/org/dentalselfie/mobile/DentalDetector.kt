package org.dentalselfie.mobile

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import android.content.Context
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.RectF
import java.nio.FloatBuffer
import kotlin.math.roundToInt

internal data class DentalModel(
    val id: String,
    val title: String,
    val detail: String,
    val guide: String,
    val inputSize: Int,
    val color: Int,
    val limit: String,
    val displayThreshold: Float = 0.25f
)

internal data class DentalFinding(
    val model: DentalModel,
    val bounds: RectF,
    val score: Float
)

internal object DentalModels {
    val caries = DentalModel("caries", "Sâu răng", "Bề mặt răng", "Chụp gần vùng răng cần xem, giữ thêm các răng bên cạnh.", 640, 0xFFEE6F61.toInt(), "Gợi ý vùng nghi ngờ; không xác định độ sâu hay loại sâu răng.")
    val calculus = DentalModel("calculus", "Possible calculus", "Vôi răng nhìn thấy", "Đưa máy gần viền nướu và vài mặt răng; ảnh cần đủ sáng, không rung.", 640, 0xFFFFB547.toInt(), "Model ưu tiên ảnh cận cảnh; ảnh toàn miệng có thể bỏ sót vùng nhỏ.", displayThreshold = 0.60f)
    val gingiva = DentalModel("gingiva", "Gum area to review", "Dấu hiệu viêm nướu nhìn thấy", "Chụp rõ viền nướu cùng chân răng, tránh ánh đèn phản chiếu trực tiếp.", 640, 0xFFB889E8.toInt(), "Đây là gợi ý từ ảnh, model có thể báo nhầm; cần nha sĩ đánh giá.", displayThreshold = 0.30f)
    val crowding = DentalModel("crowding", "Chen chúc", "Răng chen chúc", "Chụp chính diện, thấy trọn nhóm răng trước và ranh giới từng răng.", 576, 0xFF52B8A8.toInt(), "Chỉ đánh dấu biểu hiện thấy được trong góc chụp; không đánh giá khớp cắn.")
    val spacing = DentalModel("spacing", "Khe thưa", "Khe hở giữa răng", "Chụp chính diện gần, lấy nét vào khe giữa các răng.", 640, 0xFF5E9CE6.toInt(), "Chỉ gợi ý khe nhìn thấy; không chẩn đoán nguyên nhân.")
    val all = listOf(caries, calculus, gingiva, crowding, spacing)
}

/** Loads one specialist at a time; the fixed FP32 graphs include their own NMS. */
internal class DentalDetector(context: Context) : AutoCloseable {
    private val appContext = context.applicationContext
    private val environment = OrtEnvironment.getEnvironment()
    private var activeId: String? = null
    private var activeSession: OrtSession? = null

    @Synchronized
    fun predict(model: DentalModel, photo: Bitmap): List<DentalFinding> {
        ensureSession(model)
        val size = model.inputSize
        val scale = minOf(size.toFloat() / photo.width, size.toFloat() / photo.height)
        val width = (photo.width * scale).roundToInt().coerceAtLeast(1)
        val height = (photo.height * scale).roundToInt().coerceAtLeast(1)
        val left = (size - width) / 2
        val top = (size - height) / 2
        val small = Bitmap.createScaledBitmap(photo, width, height, true)
        val pixels = IntArray(width * height)
        small.getPixels(pixels, 0, width, 0, 0, width, height)
        if (small !== photo) small.recycle()
        val plane = size * size
        val input = FloatArray(3 * plane) { 114f / 255f }
        for (y in 0 until height) for (x in 0 until width) {
            val pixel = pixels[y * width + x]
            val index = (y + top) * size + x + left
            input[index] = ((pixel shr 16) and 255) / 255f
            input[plane + index] = ((pixel shr 8) and 255) / 255f
            input[2 * plane + index] = (pixel and 255) / 255f
        }
        val sx = width.toFloat() / photo.width
        val sy = height.toFloat() / photo.height
        OnnxTensor.createTensor(environment, FloatBuffer.wrap(input), longArrayOf(1, 3, size.toLong(), size.toLong())).use { tensor ->
            activeSession!!.run(mapOf(activeSession!!.inputNames.single() to tensor)).use { result ->
                val rows = (result[0].value as Array<*>).single() as Array<*>
                return rows.mapNotNull { value ->
                    val row = value as FloatArray
                    if (row.size != 6 || !row.all { it.isFinite() } || row[4] < model.displayThreshold || row[5] != 0f) return@mapNotNull null
                    val box = RectF(
                        ((row[0] - left) / sx).coerceIn(0f, photo.width.toFloat()),
                        ((row[1] - top) / sy).coerceIn(0f, photo.height.toFloat()),
                        ((row[2] - left) / sx).coerceIn(0f, photo.width.toFloat()),
                        ((row[3] - top) / sy).coerceIn(0f, photo.height.toFloat())
                    )
                    if (box.width() > 0 && box.height() > 0) DentalFinding(model, box, row[4]) else null
                }
            }
        }
    }

    @Synchronized
    private fun ensureSession(model: DentalModel) {
        if (activeId == model.id && activeSession != null) return
        activeSession?.close()
        activeSession = null
        activeId = null
        val options = OrtSession.SessionOptions().apply { setIntraOpNumThreads(2) }
        activeSession = options.use {
            appContext.assets.open("${model.id}.onnx").use { bytes -> environment.createSession(bytes.readBytes(), it) }
        }
        activeId = model.id
    }

    @Synchronized
    override fun close() {
        activeSession?.close()
        activeSession = null
        activeId = null
    }
}

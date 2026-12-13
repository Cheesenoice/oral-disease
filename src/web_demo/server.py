"""Local-only DentalSelfie model demonstration server."""

from __future__ import annotations

import base64
import io
import json
import logging
import mimetypes
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[2]
WEB_ROOT = Path(__file__).resolve().parent
MODEL_FILE = WEB_ROOT / "models.json"
MAX_BODY_BYTES = 24 * 1024 * 1024
MAX_IMAGE_PIXELS = 30_000_000
MODEL_LOCK = threading.Lock()
MODEL_CACHE: dict[str, object] = {}
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def load_registry() -> list[dict]:
    entries = json.loads(MODEL_FILE.read_text(encoding="utf-8"))
    for entry in entries:
        weight = (ROOT / entry["weights"]).resolve()
        if ROOT not in weight.parents or not weight.is_file():
            entry["available"] = False
            entry["unavailable_reason"] = "Checkpoint không có trong bản checkout này."
        else:
            entry["available"] = True
    return entries


REGISTRY = load_registry()
REGISTRY_BY_ID = {item["id"]: item for item in REGISTRY}


def get_model(model_id: str):
    if model_id not in REGISTRY_BY_ID:
        raise ValueError("Model không nằm trong danh sách cho phép.")
    entry = REGISTRY_BY_ID[model_id]
    if not entry["available"]:
        raise FileNotFoundError(entry.get("unavailable_reason", "Checkpoint không khả dụng."))

    with MODEL_LOCK:
        if model_id not in MODEL_CACHE:
            try:
                from ultralytics import YOLO
            except ImportError as exc:
                raise RuntimeError(
                    "Thiếu Ultralytics. Cài môi trường theo src/web_demo/README.md."
                ) from exc
            MODEL_CACHE[model_id] = YOLO(str(ROOT / entry["weights"]))
        return MODEL_CACHE[model_id]


def draw_localized_boxes(image: Image.Image, result, entry: dict) -> Image.Image:
    """Draw localized class names so the live overlay stays Vietnamese."""
    from PIL import ImageDraw, ImageFont

    rendered = image.copy()
    draw = ImageDraw.Draw(rendered)
    font = ImageFont.load_default(size=max(14, min(24, rendered.width // 42)))
    palette = [(26, 128, 91), (206, 133, 49), (164, 86, 71), (90, 111, 177)]
    boxes = result.boxes
    if boxes is None:
        return rendered
    for coordinates, score, class_value in zip(
        boxes.xyxy.cpu().tolist(), boxes.conf.cpu().tolist(), boxes.cls.cpu().tolist()
    ):
        class_id = int(class_value)
        x1, y1, x2, y2 = [int(round(value)) for value in coordinates]
        color = palette[class_id % len(palette)]
        label = entry.get("class_names_vi", {}).get(
            str(class_id), str(result.names.get(class_id, class_id))
        )
        caption = f"{label}  {score * 100:.0f}%"
        thickness = max(3, rendered.width // 320)
        draw.rectangle((x1, y1, x2, y2), outline=color, width=thickness)
        left, top, right, bottom = draw.textbbox((0, 0), caption, font=font)
        text_width, text_height = right - left, bottom - top
        text_y = max(0, y1 - text_height - 8)
        draw.rounded_rectangle(
            (x1, text_y, min(rendered.width, x1 + text_width + 12), text_y + text_height + 7),
            radius=4,
            fill=color,
        )
        draw.text((x1 + 6, text_y + 3), caption, font=font, fill=(255, 255, 255))
    return rendered


class DemoHandler(BaseHTTPRequestHandler):
    server_version = "DentalSelfieDemo/1.0"

    def _send(self, status: int, payload: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

    def _json(self, status: int, value: object) -> None:
        raw = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self._send(status, raw, "application/json; charset=utf-8")

    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler interface
        route = urlparse(self.path).path
        if route == "/api/models":
            public_entries = [
                {key: value for key, value in item.items() if key != "weights"}
                for item in REGISTRY
            ]
            self._json(200, {"models": public_entries})
            return

        if route in ("/", "/index.html"):
            path = WEB_ROOT / "index.html"
        elif route == "/app.css":
            path = WEB_ROOT / "app.css"
        elif route == "/app.js":
            path = WEB_ROOT / "app.js"
        else:
            self._json(404, {"error": "Không tìm thấy trang."})
            return

        if not path.is_file():
            self._json(500, {"error": "Thiếu tệp giao diện web."})
            return
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self._send(200, path.read_bytes(), f"{mime}; charset=utf-8")

    def do_POST(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler interface
        if urlparse(self.path).path != "/api/infer":
            self._json(404, {"error": "Không tìm thấy API."})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY_BYTES:
                raise ValueError("Ảnh tải lên quá lớn (giới hạn 16 MB).")
            request = json.loads(self.rfile.read(length))
            image_data = request.get("image", "")
            if not isinstance(image_data, str) or "," not in image_data:
                raise ValueError("Không đọc được ảnh tải lên.")
            encoded = image_data.split(",", 1)[1]
            raw = base64.b64decode(encoded, validate=True)
            if len(raw) > 16 * 1024 * 1024:
                raise ValueError("Ảnh tải lên quá lớn (giới hạn 16 MB).")
            image = Image.open(io.BytesIO(raw))
            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise ValueError("Ảnh vượt giới hạn 30 megapixel.")
            image = ImageOps.exif_transpose(image).convert("RGB")
            image.load()

            model_ids = request.get("model_ids")
            confidence = float(request.get("confidence", 0.25))
            if not isinstance(model_ids, list) or not model_ids:
                raise ValueError("Chọn ít nhất một model.")
            if len(model_ids) > len(REGISTRY):
                raise ValueError("Số model được chọn không hợp lệ.")
            if not 0.05 <= confidence <= 0.95:
                raise ValueError("Ngưỡng confidence phải nằm trong khoảng 0.05-0.95.")

            outputs = []
            for model_id in model_ids:
                entry = REGISTRY_BY_ID.get(model_id)
                if not entry:
                    raise ValueError("Có model không hợp lệ trong yêu cầu.")
                if entry["branch"] != request.get("branch"):
                    raise ValueError("Model được chọn không thuộc nhánh hiện tại.")

                started = time.perf_counter()
                model = get_model(model_id)
                result = model.predict(
                    source=image,
                    imgsz=int(entry["imgsz"]),
                    conf=confidence,
                    classes=entry["classes"],
                    device="cpu",
                    verbose=False,
                )[0]
                elapsed_ms = (time.perf_counter() - started) * 1000

                detections = []
                boxes = result.boxes
                if boxes is not None:
                    xyxy = boxes.xyxy.cpu().tolist()
                    scores = boxes.conf.cpu().tolist()
                    class_ids = boxes.cls.cpu().tolist()
                    class_names = entry.get("class_names_vi", {})
                    for box, score, raw_class_id in zip(xyxy, scores, class_ids):
                        class_id = int(raw_class_id)
                        detections.append(
                            {
                                "class_id": class_id,
                                "label": class_names.get(
                                    str(class_id), str(model.names.get(class_id, class_id))
                                ),
                                "confidence": float(score),
                                "box_xyxy": [round(float(value), 1) for value in box],
                            }
                        )

                preview = draw_localized_boxes(image, result, entry)
                buffer = io.BytesIO()
                preview.save(buffer, format="JPEG", quality=88, optimize=True)
                outputs.append(
                    {
                        "id": model_id,
                        "label": entry["label"],
                        "model": entry["model"],
                        "metric": entry["metric"],
                        "metric_note": entry["metric_note"],
                        "source": entry["source"],
                        "elapsed_ms": round(elapsed_ms),
                        "detections": detections,
                        "annotated_image": "data:image/jpeg;base64,"
                        + base64.b64encode(buffer.getvalue()).decode("ascii"),
                    }
                )

            self._json(
                200,
                {
                    "image_width": image.width,
                    "image_height": image.height,
                    "results": outputs,
                    "stored_on_server": False,
                    "sent_to_external_service": False,
                },
            )
        except (ValueError, TypeError, json.JSONDecodeError, base64.binascii.Error) as exc:
            self._json(400, {"error": str(exc)})
        except Exception as exc:  # return actionable runtime/model errors to the local user
            logging.exception("Inference request failed")
            self._json(500, {"error": f"Inference thất bại: {type(exc).__name__}: {exc}"})

    def log_message(self, fmt: str, *args) -> None:
        logging.info("%s - %s", self.address_string(), fmt % args)


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8765), DemoHandler)
    print("DentalSelfie demo is available at http://127.0.0.1:8765")
    print("Inference runs locally on CPU. Uploaded images are not saved or sent elsewhere.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping DentalSelfie demo.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

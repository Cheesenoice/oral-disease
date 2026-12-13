"""Local-network demonstration API for consented DentalSelfie clinic cases.

This is a graduation prototype, not a production patient-data service.
"""
from __future__ import annotations

import base64
import binascii
import json
import os
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[2]
VAR = Path(os.environ.get("DENTALSELFIE_CLINIC_DATA", Path(__file__).parent / "var"))
DB = VAR / "clinic.sqlite3"
UPLOADS = VAR / "uploads"
DEMO_IMAGES = ROOT / "data/demo_images/images"
MAX_IMAGE_BYTES = 8 * 1024 * 1024
MAX_EDGE = 2200

app = FastAPI(title="DentalSelfie Clinic Demo API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "Idempotency-Key"],
)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect() -> sqlite3.Connection:
    VAR.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def init_db() -> None:
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS cases (
            id TEXT PRIMARY KEY, idempotency_key TEXT NOT NULL UNIQUE,
            patient_alias TEXT NOT NULL, concern TEXT NOT NULL,
            consent_scope TEXT NOT NULL, consent_at TEXT NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
            photos_json TEXT NOT NULL, findings_json TEXT NOT NULL,
            clinician_name TEXT, clinician_note TEXT, review_action TEXT
        );
        CREATE TABLE IF NOT EXISTS appointments (
            id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases(id),
            requested_window TEXT NOT NULL, proposed_slot TEXT,
            status TEXT NOT NULL, note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_cases_status ON cases(status, created_at DESC);
        CREATE INDEX IF NOT EXISTS idx_appointments_case ON appointments(case_id);
        """)
    seed_demo()


def seed_demo() -> None:
    samples = [
        ("DEMO-2601", "Người dùng demo 01", "Muốn kiểm tra vùng răng hàm", "01_visible_caries.jpg", "Chờ nha sĩ xem"),
        ("DEMO-2602", "Người dùng demo 02", "Nướu dễ chảy máu khi đánh răng", "02_gum_inflammation.jpg", "Đang xem"),
        ("DEMO-2603", "Người dùng demo 03", "Muốn tư vấn khe hở răng cửa", "07_midline_diastema.jpg", "Đã phản hồi"),
    ]
    with connect() as db:
        if db.execute("SELECT 1 FROM cases LIMIT 1").fetchone():
            return
        stamp = now()
        for case_id, alias, concern, image, status in samples:
            if not (DEMO_IMAGES / image).is_file():
                image = "05_gap_or_spacing.jpg"
            photos, findings = [], []
            if (DEMO_IMAGES / image).is_file():
                photos.append({"id": "photo-1", "view": "Ảnh tham khảo", "path": f"demo/{image}"})
                findings.append({"label": "Gợi ý xem ảnh", "model": "DentalSelfie demo", "score": None,
                                 "note": "Dữ liệu minh họa; nha sĩ cần tự đánh giá ảnh gốc."})
            db.execute(
                "INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (case_id, f"seed:{case_id}", alias, concern, "Chăm sóc ca demo", stamp,
                 status, stamp, stamp, json.dumps(photos, ensure_ascii=False),
                 json.dumps(findings, ensure_ascii=False), "BS. Minh Anh" if status == "Đã phản hồi" else None,
                 "Ảnh đủ sáng. Nên đặt lịch khám để kiểm tra trực tiếp." if status == "Đã phản hồi" else None,
                 "Đã gửi hướng dẫn" if status == "Đã phản hồi" else None),
            )
        db.execute("INSERT INTO appointments VALUES(?,?,?,?,?,?,?,?)",
                   ("DEMO-APT-01", "DEMO-2603", "Trong tuần này", "Thứ Sáu · 09:30", "proposed", "Chờ bệnh nhân xác nhận", stamp, stamp))


def case_dict(row: sqlite3.Row) -> dict:
    result = dict(row)
    result["photos"] = json.loads(result.pop("photos_json"))
    result["ai_findings"] = json.loads(result.pop("findings_json"))
    return result


class PhotoIn(BaseModel):
    filename: str = Field(min_length=1, max_length=120)
    view: str = Field(min_length=1, max_length=80)
    image_base64: str = Field(min_length=32)
    findings: list[dict] = Field(default_factory=list, max_length=100)


class CaseIn(BaseModel):
    idempotency_key: str = Field(min_length=8, max_length=100)
    patient_alias: str = Field(min_length=1, max_length=100)
    concern: str = Field(default="", max_length=1000)
    consent: bool
    consent_scope: str = Field(min_length=1, max_length=200)
    consent_at: str = Field(min_length=10, max_length=50)
    photos: list[PhotoIn] = Field(min_length=1, max_length=5)


class ReviewIn(BaseModel):
    clinician_name: str = Field(min_length=2, max_length=100)
    action: Literal["reviewed", "needs_photo", "recommend_visit"]
    note: str = Field(min_length=1, max_length=1500)


class AppointmentIn(BaseModel):
    requested_window: str = Field(min_length=1, max_length=120)
    proposed_slot: str | None = Field(default=None, max_length=120)
    status: Literal["requested", "proposed", "confirmed", "declined", "cancelled"]
    note: str = Field(default="", max_length=1000)


class PatientAppointmentResponse(BaseModel):
    status: Literal["confirmed", "declined"]


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "mode": "local demo", "ai_inference": "on-device"}


@app.get("/api/cases")
def list_cases(status: str | None = None) -> list[dict]:
    with connect() as db:
        rows = db.execute("SELECT * FROM cases ORDER BY created_at DESC").fetchall()
    cases = [case_dict(row) for row in rows]
    return [case for case in cases if not status or case["status"] == status]


@app.get("/api/cases/{case_id}")
def get_case(case_id: str) -> dict:
    with connect() as db:
        row = db.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Case not found")
    return case_dict(row)


@app.get("/api/cases/{case_id}/follow-up")
def patient_follow_up(case_id: str) -> dict:
    """Return only the reply and latest appointment needed by the patient app."""
    with connect() as db:
        row = db.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Case not found")
        appointment = db.execute(
            "SELECT id, requested_window, proposed_slot, status, note, updated_at "
            "FROM appointments WHERE case_id=? ORDER BY created_at DESC LIMIT 1",
            (case_id,),
        ).fetchone()
    case = case_dict(row)
    return {
        "id": case["id"], "status": case["status"], "updated_at": case["updated_at"],
        "clinician_name": case["clinician_name"], "clinician_note": case["clinician_note"],
        "review_action": case["review_action"], "appointment": dict(appointment) if appointment else None,
    }


def clean_image(encoded: str) -> bytes:
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(400, "Invalid image encoding") from exc
    if len(raw) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "Each shared image must be 8 MB or smaller")
    try:
        with Image.open(BytesIO(raw)) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
    except Exception as exc:
        raise HTTPException(415, "Unsupported image") from exc
    image.thumbnail((MAX_EDGE, MAX_EDGE), Image.Resampling.LANCZOS)
    output = BytesIO()
    image.save(output, format="JPEG", quality=90, optimize=True)
    return output.getvalue()  # re-encoding intentionally strips EXIF/GPS metadata


@app.post("/api/cases")
def create_case(payload: CaseIn) -> dict:
    if not payload.consent:
        raise HTTPException(400, "Explicit consent is required before sharing")
    with connect() as db:
        existing = db.execute("SELECT * FROM cases WHERE idempotency_key=?", (payload.idempotency_key,)).fetchone()
        if existing:
            return case_dict(existing)
        case_id, stamp = f"DS-{uuid.uuid4().hex[:10].upper()}", now()
        folder = UPLOADS / case_id
        folder.mkdir(parents=True, exist_ok=False)
        photos, all_findings = [], []
        for index, photo in enumerate(payload.photos, start=1):
            content = clean_image(photo.image_base64)
            filename = f"photo-{index}.jpg"
            (folder / filename).write_bytes(content)
            photos.append({"id": f"{case_id}-P{index}", "view": photo.view, "filename": filename,
                           "url": f"/api/cases/{case_id}/photos/{filename}"})
            all_findings.extend([{**finding, "photo_id": photos[-1]["id"]} for finding in photo.findings])
        db.execute("INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   (case_id, payload.idempotency_key, payload.patient_alias, payload.concern,
                    payload.consent_scope, payload.consent_at, "Chờ nha sĩ xem", stamp, stamp,
                    json.dumps(photos, ensure_ascii=False), json.dumps(all_findings, ensure_ascii=False),
                    None, None, None))
        row = db.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
    return case_dict(row)


@app.get("/api/cases/{case_id}/photos/{filename}")
def photo(case_id: str, filename: str):
    if not re.fullmatch(r"photo-[1-5]\.jpg", filename):
        raise HTTPException(404, "Photo not found")
    path = UPLOADS / case_id / filename
    if not path.is_file():
        raise HTTPException(404, "Photo not found")
    return FileResponse(path, media_type="image/jpeg")


@app.get("/api/demo-images/{filename}")
def demo_image(filename: str):
    if not re.fullmatch(r"[A-Za-z0-9_-]+\.jpg", filename):
        raise HTTPException(404, "Image not found")
    path = DEMO_IMAGES / filename
    if not path.is_file():
        raise HTTPException(404, "Image not found")
    return FileResponse(path, media_type="image/jpeg")


@app.post("/api/cases/{case_id}/review")
def review_case(case_id: str, payload: ReviewIn) -> dict:
    with connect() as db:
        row = db.execute("SELECT id FROM cases WHERE id=?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Case not found")
        state = {"reviewed": "Đã phản hồi", "needs_photo": "Cần ảnh bổ sung", "recommend_visit": "Đề xuất đặt lịch"}[payload.action]
        db.execute("UPDATE cases SET status=?, updated_at=?, clinician_name=?, clinician_note=?, review_action=? WHERE id=?",
                   (state, now(), payload.clinician_name, payload.note, payload.action, case_id))
        return case_dict(db.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone())


@app.get("/api/appointments")
def list_appointments() -> list[dict]:
    with connect() as db:
        rows = db.execute("SELECT a.*, c.patient_alias, c.concern FROM appointments a JOIN cases c ON c.id=a.case_id ORDER BY a.created_at DESC").fetchall()
    return [dict(row) for row in rows]


@app.post("/api/cases/{case_id}/appointments")
def upsert_appointment(case_id: str, payload: AppointmentIn) -> dict:
    with connect() as db:
        if not db.execute("SELECT 1 FROM cases WHERE id=?", (case_id,)).fetchone():
            raise HTTPException(404, "Case not found")
        row = db.execute("SELECT id FROM appointments WHERE case_id=? AND status NOT IN ('declined','cancelled') ORDER BY created_at DESC LIMIT 1", (case_id,)).fetchone()
        stamp = now()
        if row:
            db.execute("UPDATE appointments SET requested_window=?, proposed_slot=?, status=?, note=?, updated_at=? WHERE id=?",
                       (payload.requested_window, payload.proposed_slot, payload.status, payload.note, stamp, row["id"]))
            appointment_id = row["id"]
        else:
            appointment_id = f"APT-{uuid.uuid4().hex[:10].upper()}"
            db.execute("INSERT INTO appointments VALUES(?,?,?,?,?,?,?,?)",
                       (appointment_id, case_id, payload.requested_window, payload.proposed_slot, payload.status,
                        payload.note, stamp, stamp))
        return dict(db.execute("SELECT * FROM appointments WHERE id=?", (appointment_id,)).fetchone())


@app.patch("/api/appointments/{appointment_id}")
def update_appointment(appointment_id: str, payload: AppointmentIn) -> dict:
    with connect() as db:
        if not db.execute("SELECT 1 FROM appointments WHERE id=?", (appointment_id,)).fetchone():
            raise HTTPException(404, "Appointment not found")
        db.execute("UPDATE appointments SET requested_window=?, proposed_slot=?, status=?, note=?, updated_at=? WHERE id=?",
                   (payload.requested_window, payload.proposed_slot, payload.status, payload.note, now(), appointment_id))
        return dict(db.execute("SELECT * FROM appointments WHERE id=?", (appointment_id,)).fetchone())


@app.post("/api/appointments/{appointment_id}/patient-response")
def patient_respond_to_appointment(appointment_id: str, payload: PatientAppointmentResponse) -> dict:
    with connect() as db:
        row = db.execute("SELECT status FROM appointments WHERE id=?", (appointment_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Appointment not found")
        if row["status"] != "proposed":
            raise HTTPException(409, "Only a proposed appointment can be accepted or declined")
        db.execute("UPDATE appointments SET status=?, updated_at=? WHERE id=?",
                   (payload.status, now(), appointment_id))
        return dict(db.execute("SELECT * FROM appointments WHERE id=?", (appointment_id,)).fetchone())


# Serve the built portal and its assets from the same origin as the local demo API.
PORTAL_DIST = ROOT / "clinic-system/clinic-portal/dist"
if (PORTAL_DIST / "index.html").is_file():
    app.mount("/", StaticFiles(directory=PORTAL_DIST, html=True), name="clinic-portal")

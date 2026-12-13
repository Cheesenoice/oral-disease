import importlib
import base64
import sys
from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image


def load_isolated_app(tmp_path, monkeypatch):
    monkeypatch.setenv("DENTALSELFIE_CLINIC_DATA", str(tmp_path / "clinic-data"))
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import main

    return importlib.reload(main)


def test_patient_followup_returns_reply_and_latest_appointment(tmp_path, monkeypatch):
    module = load_isolated_app(tmp_path, monkeypatch)
    monkeypatch.setattr(module, "DEMO_IMAGES", tmp_path / "no-demo-images")
    with TestClient(module.app) as client:
        case = client.get("/api/cases/DEMO-2603").json()
        assert case["photos"] == []
        followup = client.get(f"/api/cases/{case['id']}/follow-up")

        assert followup.status_code == 200
        payload = followup.json()
        assert payload["status"] == "Đã phản hồi"
        assert payload["clinician_note"]
        assert payload["appointment"]["id"] == "DEMO-APT-01"
        assert "photos" not in payload


def test_patient_can_confirm_proposed_appointment(tmp_path, monkeypatch):
    module = load_isolated_app(tmp_path, monkeypatch)
    with TestClient(module.app) as client:
        response = client.post("/api/appointments/DEMO-APT-01/patient-response", json={"status": "confirmed"})

        assert response.status_code == 200
        assert response.json()["status"] == "confirmed"


def test_patient_cannot_set_arbitrary_appointment_state(tmp_path, monkeypatch):
    module = load_isolated_app(tmp_path, monkeypatch)
    with TestClient(module.app) as client:
        response = client.post("/api/appointments/DEMO-APT-01/patient-response", json={"status": "proposed"})

        assert response.status_code == 422


def test_patient_clinic_round_trip_from_consent_to_appointment_confirmation(tmp_path, monkeypatch):
    module = load_isolated_app(tmp_path, monkeypatch)
    sample = BytesIO()
    Image.new("RGB", (96, 64), "white").save(sample, format="JPEG")
    with TestClient(module.app) as client:
        submitted = client.post("/api/cases", json={
            "idempotency_key": "test-round-trip-0001", "patient_alias": "Demo kiểm thử", "concern": "Kiểm tra luồng",
            "consent": True, "consent_scope": "Kiểm thử dữ liệu demo", "consent_at": "2026-11-25T00:00:00Z",
            "photos": [{"filename": "sample.jpg", "view": "Bệnh răng", "image_base64": base64.b64encode(sample.getvalue()).decode(),
                        "findings": [{"model": "caries", "label": "Sâu răng", "score": 0.8, "x1": 0.1, "y1": 0.2, "x2": 0.3, "y2": 0.4}]}],
        })
        assert submitted.status_code == 200
        case_id = submitted.json()["id"]

        reviewed = client.post(f"/api/cases/{case_id}/review", json={
            "clinician_name": "Nha sĩ demo", "action": "recommend_visit", "note": "Vui lòng đặt lịch khám trực tiếp.",
        })
        assert reviewed.status_code == 200
        appointment = client.post(f"/api/cases/{case_id}/appointments", json={
            "requested_window": "Trong tuần này", "proposed_slot": "Thứ Sáu · 09:30", "status": "proposed", "note": "Demo",
        }).json()
        followup = client.get(f"/api/cases/{case_id}/follow-up").json()
        assert followup["clinician_note"] == "Vui lòng đặt lịch khám trực tiếp."
        assert followup["appointment"]["id"] == appointment["id"]

        accepted = client.post(f"/api/appointments/{appointment['id']}/patient-response", json={"status": "confirmed"})
        assert accepted.status_code == 200
        assert client.get(f"/api/cases/{case_id}/follow-up").json()["appointment"]["status"] == "confirmed"

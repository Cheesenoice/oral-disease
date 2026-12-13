# DentalSelfie clinic demo

Local-network demonstration service for consented patient cases, dentist review and appointment coordination. Model inference stays in the Android app.

## Run on the project laptop

```powershell
.
clinic-demo.ps1
```

The launcher starts the API on port `8765`, serves the built clinic portal and prints LAN addresses for an Android device on the same Wi-Fi. The first run seeds three clearly labeled synthetic cases using the repository's approved local demo images. Uploaded files and the SQLite database are stored under `clinic-system/clinic-api/var/` and are ignored by Git.

If Python dependencies need installation:

```powershell
& .\.venv\Scripts\python.exe -m pip install -r clinic-system\clinic-api\requirements.txt
```

Build the responsive portal:

```powershell
Set-Location clinic-system/clinic-portal
npm.cmd install
npm.cmd run build
Set-Location ..
```

## API

- `GET /api/health` — local service and inference placement.
- `GET /api/cases` / `GET /api/cases/{id}` — clinic inbox and detail.
- `POST /api/cases` — consented image upload with idempotency key.
- `POST /api/cases/{id}/review` — dentist reply, request another view or recommend a visit.
- `GET /api/cases/{id}/follow-up` — patient-safe status, clinician reply and latest appointment; does not return photos or the full case record.
- `GET /api/appointments` — receptionist queue.
- `POST /api/cases/{id}/appointments` and `PATCH /api/appointments/{id}` — propose/update a slot.
- `POST /api/appointments/{id}/patient-response` — patient accepts or declines a proposed appointment; only proposed slots can be changed through this route.

Shared images are decoded, orientation-corrected and re-encoded as JPEG to remove EXIF/GPS. Each upload is capped at 8 MB and resized to at most 2200 pixels on its longest side. The API is demo-grade, unauthenticated and intended for a trusted LAN only; do not expose it to the public internet or use it as a real patient-record system. Tests use an isolated temporary database and approved repository demo imagery: `..\\.venv\\Scripts\\python.exe -m pytest clinic-api\\tests -q`.

# DentalSelfie Android and Clinic Ecosystem Design

## Intent

Build a polished Android prototype for patients and a practical clinic workflow for dentists and reception staff. Patients capture or select oral photos, run the five pinned specialist detectors locally, inspect overlays, and choose what to share. Clinic staff receive a consented case, review the original and AI suggestions separately, send a response or request another view, and manage an appointment request.

## Goals

- Android patient app: camera/gallery, two simple modes, automatic specialist routing, combined image overlay, result/history, explicit consent and case sharing.
- Clinic staff mode: web portal for dentist/reception case review, response, photo requests and appointment queue.
- Clinic web portal: responsive dentist and receptionist workspace using the supplied FE skill.
- Local API and database for a reproducible single-clinic demo; AI inference remains offline on Android.
- Produce a signed-debuggable, installable arm64 APK and instructions for running the clinic demo locally.

## Labels and models

Use the five SHA-verified checkpoints already listed in `clinic-system/android-app/models/manifest.json`: caries, calculus, gingival appearance, crowding and spacing. Keep each model a separate specialist with its own preprocessing, display threshold and limitation. The patient chooses only between **Bệnh răng** (automatically run caries, calculus and gingiva on the same accepted photo) and **Thẩm mỹ răng** (automatically run crowding and spacing on the same photo). No per-label selection. No new task labels, model training, test-split access, or claims of clinical diagnosis.

## Approaches considered

1. **Android-only patient and clinic modes with local storage.** Fastest and fully offline, but cannot convincingly demonstrate a clinic workstation or multi-device handoff.
2. **Android patient app + responsive clinic portal + local API/database. Selected.** Preserves offline inference, demonstrates consented case handoff and distinct clinic roles, and remains runnable on one laptop and one Android device without cloud accounts.
3. **Production cloud platform with hosted authentication, object storage and notifications.** Better for real clinics, but adds deployment, privacy, operating and security work outside a graduation prototype.

## Architecture

```mermaid
flowchart LR
  subgraph Android[Android patient app]
    P[Choose Bệnh răng or Thẩm mỹ răng] --> C[Capture and photo review]
    C --> R[Automatic group of offline specialists]
    R --> H[Local cases and explicit share]
  end
  H -->|consented case only| API[Local clinic API]
  API --> DB[(SQLite demo store)]
  W[Clinic web portal] --> API
  API --> W
```

The first demo deployment uses a local network API. The app remains useful for capture and inference without network access; sharing actions explain when the clinic connection is unavailable and can retry safely.

## UX and visual system

- Audience: patients using a phone/tablet and clinic staff at a laptop. Primary job: make a clear photo, understand the suggested region, and complete a human-reviewed handoff.
- Mobile screens: patient home, two capture modes (disease or aesthetics), camera/gallery, review, grouped inference/result, local history, consent/share.
- Web screens: clinic overview, inbox with status filters, case review with synchronized original/overlay, response composer, appointment queue and demo settings.
- Visual direction: **clinical field guide**, specific to oral photography. Deep ink `#15343A`, enamel `#F5F8F5`, surgical teal `#087E80`, coral `#C95643` for attention, muted blue `#DCE9E8`. Use readable sans-serif (Android system sans; web `DM Sans` with system fallback), generous image workspace, compact high-contrast controls, and real sample oral photos only from approved local validation/demo assets.
- Layout: mobile uses a single-column action flow with a persistent bottom navigation; clinic portal uses a left navigation rail and a wide central photo-review workspace with a right findings panel. Avoid generic dashboard cards as the main content.
- Interaction: patient selects only **Bệnh răng** (automatically runs caries, calculus and gingiva) or **Thẩm mỹ răng** (automatically runs crowding and spacing). Show one combined overlay and label legend, then per-specialist findings and best-view limitations. Never ask the patient to select an individual label. Distinguish no detections from healthy; show confidence as a model score, not probability of disease; save locally by explicit action; ask consent immediately before sharing.

## Data and privacy boundaries

- Images stay on-device until a patient selects a case and confirms sharing.
- Strip EXIF/GPS from transmitted copies; never upload pilot/personal images to training or public datasets.
- Persist model version, preprocessing version, photo view, AI findings and clinician edits as separate records.
- Clinic API is demo-grade and local-network only; use seeded synthetic records, no real patient accounts. Document that production deployment requires stronger identity, encryption, backups and legal/privacy review.
- Missing detector boxes do not mean healthy. Gingival and calculus detectors have dataset/domain limitations; state image framing guidance and source-validation evidence in help text.

## Non-goals

No cloud hosting, payment, insurance, patient-numbering system, chat/LLM, automated prescription, autonomous diagnosis, appointment marketplace, new model training or public release of personal images.

## Acceptance

1. All five pinned models load offline on Android and return boxes in upright source-photo coordinates; each output identifies its specialist.
2. Patient can capture/import, review, rerun, save/delete locally and share an explicitly selected case.
3. Dentist can open a submitted case in the clinic portal, inspect the original/overlay, preserve model output while adding a human disposition, and send a reply/request.
4. Reception can update an appointment request through proposed, confirmed, declined and cancelled states; patient can see the same state.
5. Network loss does not break offline inference or create duplicate submissions on retry.
6. APK and local portal can be built/run from documented commands. Phone/model parity and measured device speed are reported separately from source validation metrics.

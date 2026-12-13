# DentalSelfie Clinic App Implementation Plan

> **For agentic workers:** execute tasks in order and keep completed steps checked. Use `superpowers:executing-plans` for implementation.

**Goal:** Deliver an installable Android patient app with five offline specialist models, plus a local clinic web portal/API supporting consented case review and appointment handoff.

**Architecture:** Kotlin Android app owns patient capture, inference and local history. Patients choose only `Bệnh răng` or `Thẩm mỹ răng`; each choice automatically runs all models in its group. Dentist and reception staff use the responsive clinic portal. A local FastAPI service and SQLite store consented demo cases, reviews and appointments. Inference never leaves the phone.

**Tech Stack:** Android/Kotlin, ONNX Runtime Android, CameraX, Room or SQLite; FastAPI, SQLModel/SQLAlchemy, SQLite; React/Vite clinic portal; Python model export using the pinned Ultralytics/ONNX environments.

**Spec:** `docs/superpowers/specs/2026-11-25-dentalselfie-clinic-app-design.md`

## Global Constraints

- Five checkpoint hashes and source paths are pinned by `clinic-system/android-app/models/manifest.json`.
- Keep caries, calculus, gingiva, crowding and spacing as separate specialist outputs.
- Android inference is offline; source-validation metrics are not phone-domain accuracy.
- Do not access test data, train new models, upload personal/pilot photos, or infer healthy status from empty detections.
- Only share selected images after explicit consent; strip EXIF/GPS from shared copies.
- Keep prior unrelated workspace edits intact; never stage or delete the whole worktree.

## Review Focus

- Wrong export decoder/NMS or letterbox inverse causes displaced boxes — compare each exported graph to its source model on identical tensors.
- Model initialization exhausts RAM or blocks UI — load one active specialist at a time, run inference on worker threads, close switched sessions.
- EXIF rotation/crop causes coordinate mismatch — check portrait, mirrored, landscape and crop round trips on device.
- Retry duplicates a clinic case — enforce idempotency keys and test timeout/retry behavior.
- AI output appears to be a diagnosis or is overwritten by edits — label candidate findings and keep immutable AI vs clinician records.

---

### Task 1: Validate and export five ONNX specialists

**Files:** Modify `clinic-system/android-app/export_caries.py` into a manifest-driven exporter; create `clinic-system/android-app/export_models.py` and per-model receipts under `clinic-system/android-app/models/exports/`; add one ONNX asset for each label.

- [x] Verify source hashes, class maps, graph head types, fixed export sizes and spacing architecture.
- [x] Export FP32 fixed-size batch-one graphs with graph-native NMS and save APK assets.
- [x] Compare each graph with its source PyTorch checkpoint on five approved demo images; save receipts and hashes. This proves output equivalence only, not detector accuracy.
- [x] All five pinned checkpoints exported and matched against their PyTorch sources on the approved parity set; no unresolved architecture/decoder or substituted model remains.

### Task 2: Build a shared Android inference router

**Files:** Create focused detector/preprocessor/overlay/label registry classes under `clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/`; modify `MainActivity.kt` and Gradle config.

- [x] Add model registry with intended view, size, label names, threshold and metric limitation.
- [x] Route the patient’s one group choice automatically to all three disease specialists or both aesthetics specialists; never show label-by-label selection.
- [x] Preserve upright-photo coordinates and class-specific colors; queue models sequentially and release sessions on mode changes.
- [x] Keep inference off the UI thread and show per-model summaries, empty states and failures.

### Task 3: Implement patient mode and local history

**Files:** Refactor Android UI into screens/components; add local case/repository layer and demo-friendly image handling.

- [x] Expose only two patient capture goals: disease and aesthetics; the complete group runs for the selected goal.
- [x] Camera/gallery, EXIF orientation, group capture guide, image display, retake and offline inference.
- [x] Show finding boxes, model scores, limitations, explicit local save, history and confirmed local deletion.
- [x] Add clinic URL, patient alias/concern, consent and explicit submit; no automatic upload.

### Task 4: Implement local clinic API and database

**Files:** Create `clinic-system/clinic-api/` FastAPI package, schemas, storage models, migrations/initialization, demo seed and run instructions.

- [x] Define case/photo/finding/review/appointment state models and synthetic clinic roles.
- [x] Add idempotent submit, list/detail, review reply/request-photo, appointment proposal/update and patient confirm/decline endpoints.
- [x] Strip metadata from accepted images, bound upload size/type and keep AI findings separate from clinician notes.
- [x] Seed synthetic demo cases. Demo service is unauthenticated; keep it on a trusted local network only.

### Task 5: Build the clinic web portal using skill-fe

**Files:** Create `clinic-system/clinic-portal/` React/Vite app, design tokens, responsive case inbox/review/schedule screens, API client and run/build instructions.

- [x] Apply the clinical field-guide design tokens and responsive clinic workstation layout.
- [x] Build filtered inbox, image review, clinician response/request-photo and appointment queue.
- [x] Show original/AI overlay separately, findings, consent and case state.
- [x] Add loading, empty, offline and seeded-demo states; production build and headless-browser review pass.

### Task 6: Integrate patient handoff

**Files:** Modify Android patient flow and add staff inbox/review screens and API sync configuration.

- [x] Add patient-side clinic URL, API send, local remote-case list and patient follow-up; dentist/reception use the portal.
- [x] Retry with the same idempotency key; keep failed payload pending and store successful case IDs.
- [x] Verify emulator workflow: both grouped inference modes work offline; a consented demo case uploads to an isolated clinic API, receives a staff review/appointment proposal, and is confirmed from patient follow-up. See `docs/reports/android/ANDROID_EMULATOR_E2E_2026-11-25.md`. The staff mutation for this pass used the API; portal UI has separate browser smoke evidence.
- [ ] Complete a physical tablet-to-laptop send/reply/appointment round trip. API end-to-end tests and portal browser actions pass.

### Task 7: Build, install, verify and document

**Files:** Update `clinic-system/android-app/README.md`, top-level README links and `docs/STATUS.md`; produce APK and local run bundle instructions.

- [x] Build and install the earlier grouped debug APK on Galaxy Tab A9 (SM-X110, Android 16, arm64); grouped inference, photo import and offline checks are recorded in `docs/STATUS.md`.
- [x] Rebuild final arm64 APK after the compact-header fix; verify v2 signature and all five model hashes. A headless Android 15 emulator verifies the updated UI and both inference groups.
- [x] Build the portal and verify clinic inbox/review/appointments in headless Edge; API tests cover the complete demo workflow.
- [x] Record 25 ONNX parity cases and current APK hash.
- [ ] Complete physical tablet clinic round trip when ADB is connected.
- [x] Add local-history deletion and JVM tests for index removal.
- [ ] Install the final APK on physical hardware and verify history deletion, camera capture, pending-send retry and patient reply. The headless AVD has no available CameraX device. The INT8 screen is complete but no candidate passed promotion; OnePlus Ace 5 measurement remains later deployment work.

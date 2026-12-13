# Android and Clinic Emulator Verification - 25 November 2026

## Environment and scope

- Android 15 / API 35, x86_64 Pixel 6 emulator, run headless on the development workstation.
- The emulator APK was built with `-PdentalselfieTestAbi=x86_64`. This is a test-only ABI; the deliverable APK remains arm64.
- Only repository demo images were used. No owner or pilot photos were used.
- This verifies workflow and packaging. Emulator timings are not OnePlus Ace 5 or tablet performance evidence, and predictions are not clinical accuracy evidence.

## Two patient choices run their complete groups

The patient screen exposes two choices only. Selecting one changes the photo guide and runs every specialist in that group without asking the patient to pick disease labels.

| Patient choice | Models executed | Demo result | Local elapsed time shown by emulator |
|---|---|---|---:|
| `Bệnh răng` | Caries, calculus, gingival appearance | 1 caries box (score 0.87), 1 calculus box (0.30), no gingival suggestion; all three model summaries were visible | 935 ms |
| `Thẩm mỹ răng` | Crowding, spacing | No crowding suggestion, 1 spacing box (score 0.337); both model summaries were visible | 1,178 ms |

For this offline pass, Android Wi-Fi was disabled, the clinic API process was stopped, and `adb reverse` had been removed. Both groups still loaded the bundled ONNX models and returned boxes from the Android process. The visible scores are model scores, not probabilities or diagnoses.

Screenshots are retained in the local ignored folder `.venv/work/android-emulator-tests/`: `home-polished.png`, `disease-offline-final.png`, and `aesthetics-final.png`.

## Patient-to-clinic handoff

For a separate connected pass, a local FastAPI service used an isolated SQLite folder under `.venv/work/android-emulator-tests/clinic-data`. The emulator reached it through an ADB reverse port. The patient explicitly accepted consent and submitted the `07_midline_diastema.jpg` repository demo photo with its spacing suggestion.

- Created case: `DS-244FD45150`, status `Chờ nha sĩ xem`.
- Finding received: spacing / `Khe thưa`, score 0.3368, normalized box coordinates.
- The service re-encoded the image as JPEG and removed EXIF; the stored file has no EXIF entries.
- The staff workflow then posted a dentist review and proposed appointment `APT-205636A772` for `Thứ Sáu · 09:30` through the same API routes used by the portal.
- Android opened the patient-safe follow-up, displayed the clinician note and slot, and confirmed the appointment. The final follow-up status was `confirmed`; its response contains no photos.

This run exercises the Android-to-API upload and API-to-Android reply. The staff mutations in this specific run used API requests; the portal UI has a separate recorded headless Edge smoke in `docs/STATUS.md`.

## Camera and physical-device limits

The headless AVD did not expose an available CameraX camera. Photo selection and inference worked; camera capture on physical hardware remains unverified in this pass. ADB currently lists no physical tablet, so the final arm64 APK has not been installed after the compact header fix and the tablet-to-laptop workflow is still pending. Do not substitute emulator results for a physical camera or OnePlus Ace 5 performance check.

## Reproduction

The default artifact is still arm64:

```powershell
./clinic-system/android-app/build-local.ps1
```

For emulator-only testing, use the same Gradle environment set by `build-local.ps1` and add:

```powershell
-PdentalselfieTestAbi=x86_64
```

The Gradle property accepts only `arm64-v8a` and `x86_64`; omitting it keeps the phone/tablet build arm64. The current final arm64 APK at report time is 147,976,754 bytes, SHA-256 `22a56d0207b07602f92cd45b1f1bad1bfa4d6ce5579e4b13a49a67a8d4594231`; APK v2 signature verification passes and all five ONNX assets match their export hashes.

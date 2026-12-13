# DentalSelfie Android patient app

Installable arm64 debug prototype. The patient sees two choices only: **Bệnh răng** or **Thẩm mỹ răng**. Each choice routes one photo through every specialist in that group and combines the findings and bounding boxes. Patients never select individual labels.

| Patient choice | Models run automatically |
|---|---|
| Bệnh răng | Caries, calculus, gingival appearance |
| Thẩm mỹ răng | Crowding, spacing |

Inference runs locally with ONNX Runtime. The new React interface is the Android launcher. Its **Take or choose a photo** control opens Android's file/camera picker; the chosen image is passed to the ONNX bridge without sending it to a server. Patients can reopen and delete analyzed images from **My cases → Photo history**. The current clinic roles and appointment records are an on-device prototype; the React clinic case flow is not yet connected to the companion API.

## Clinic interface

The launcher opens the English patient and clinic interface from `../web-demo` in Android WebView. Gradle bundles its scripts, styles, fonts and images in the APK. The four roles share local case and calendar state on this device. In **Start photo check**, the user can switch between the rear and front camera, capture a frame, or choose a gallery image; all models for the selected group run locally through the ONNX bridge. Camera access is requested by Android only when the user opens the preview. The legacy native scanner Activity and its image-share route have been removed from the APK; Kotlin provides the model runtime, file chooser, camera permission bridge and local scan store.

## Build and install

The current debug APK is `app/build/outputs/apk/debug/app-debug.apk`. It bundles five FP32 ONNX graphs; the latest build is about 148 MB. No quantized graph is included yet. Do not describe this build as a release-signed or quantized app.

From the repository root in PowerShell:

```powershell
./clinic-system/android-app/build-local.ps1
./.venv/work/android-tools/sdk/platform-tools/adb.exe install -r clinic-system/android-app/app/build/outputs/apk/debug/app-debug.apk
```

The default build targets arm64 Android phones and tablets. For a local x86_64 emulator smoke build only, pass `-PdentalselfieTestAbi=x86_64` to Gradle. That creates an emulator-only APK and leaves the default phone ABI unchanged. Emulator checks do not establish phone performance. The Android-to-clinic emulator results and camera limitation are documented in [the E2E report](../../docs/reports/android/ANDROID_EMULATOR_E2E_2026-11-25.md).

The local build uses the Android SDK, JDK and Gradle installed under `.venv/work/android-tools/`. To recreate the model assets, run [`export_models.py`](export_models.py); source checkpoint hashes are pinned in [`models/manifest.json`](models/manifest.json), and each ONNX parity/export receipt is in [`models/exports.json`](models/exports.json). The current receipt compares each model on five approved demo photos (25 model-photo pairs total); this checks runtime output equivalence, not model accuracy. The exported graphs are fixed-size batch-one deployment copies with embedded NMS; they do not replace the research checkpoints.

An INT8 QDQ screen was completed on 25 November. The graphs became 68.8-73.1% smaller, but desktop CPU latency did not improve consistently and the calculus, crowding and spacing candidates changed detection counts on the five-photo smoke set. None was promoted; the APK still bundles FP32. See the [full quantization report](../../docs/reports/android/INT8_QDQ_SCREEN_2026-11-25.md). Do not claim Android speed or accuracy gains from this workstation-only screen.

## Patient flow

1. Open **Start photo check**, then choose the dental-health or smile-alignment group.
2. Open the rear camera, switch to the front camera if needed, or choose an image in Android's picker.
3. All specialist models for that group run locally. The result preserves the photo's aspect ratio, lets the patient tap a marked box or area chip, and shows its model label and score.
4. In **My cases → Photo history**, reopen the original and its findings or delete it from this device.
5. To ask the dentist about a real scan, enter a question and explicitly consent. The photo then appears to the dentist role on this device; the dentist can save a reply and the patient can reopen it in **My cases → Shared with clinic**. This local review does not send data to another device or service.

An empty model result means only that no region was marked in that image. Display scores are model scores, not calibrated disease probabilities. The app describes detections as visual suggestions, not a diagnosis.

## Offline and clinic boundaries

Inference, patient photo history and consented photo review do not require a server. The React patient/dentist photo review, reception and appointment workflows store their state on this device. They are not connected to the companion clinic API and do not sync to other devices.

The demo API and portal are unauthenticated and are for synthetic or explicitly consented demonstration data on a trusted LAN only. Do not expose port 8765 to the internet or use it as a production patient-record service. See [`Clinic system README`](../README.md) and [`PRODUCT_PLAN.md`](PRODUCT_PLAN.md).

## Verified device and remaining deployment work

The current arm64 APK was built and installed on the API 35 emulator. The launcher opens `ClinicActivity` with the new React interface; the legacy native scanner Activity and share alias have been removed. Emulator checks verified the patient home, persistent photo history, reopening a saved image with two ONNX boxes, and deleting one history item. Prior offline inference checks are in [the E2E report](../../docs/reports/android/ANDROID_EMULATOR_E2E_2026-11-25.md). Physical-camera behavior, OnePlus Ace 5 performance and a React-to-clinic API handoff remain unverified.

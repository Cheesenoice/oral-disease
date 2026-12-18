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

For a fresh clone, install JDK 17, Gradle 8.9 and Android SDK Platform 35. Set `JAVA_HOME` and `ANDROID_HOME` (or `ANDROID_SDK_ROOT`) and add Gradle's `bin` directory to `PATH`. The script also recognizes the project's optional local tool installation under `.venv/work/android-tools/`. From the repository root in PowerShell:

```powershell
npm ci --prefix web-demo
./clinic-system/android-app/build-local.ps1
adb install -r clinic-system/android-app/app/build/outputs/apk/debug/app-debug.apk
```

The default build targets arm64 Android phones and tablets. For a local x86_64 emulator smoke build only, pass `-PdentalselfieTestAbi=x86_64` to Gradle. That creates an emulator-only APK and leaves the default phone ABI unchanged. Emulator checks do not establish phone performance. The Android-to-clinic emulator results and camera limitation are documented in [the E2E report](../../docs/reports/android/ANDROID_EMULATOR_E2E_2026-11-25.md).

The five ONNX assets are tracked in Git and can be used for the Android build immediately after cloning. Re-exporting with [`export_models.py`](export_models.py) is a separate workflow. It requires the LFS source checkpoints and the approved source-validation parity images documented in [`data/demo_images/README.md`](../../data/demo_images/README.md). Source checkpoint hashes are pinned in [`models/manifest.json`](models/manifest.json), and the 25 saved model/photo parity checks are in [`models/exports.json`](models/exports.json). The exported graphs use fixed-size, batch-one input and embedded NMS.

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
## Optional AI chat

Open the role menu, choose **AI chat settings**, paste your API key and tap **Save**. Replace or remove it in the same dialog. Clearing demo cases leaves this setting intact. All roles on the device share API usage.

Open a result and tap **Ask AI**. Sending the first question or tapping a suggested question sends a JPEG (up to 1280 pixels on its longest side), detector results and question to Google Gemini over HTTPS. Opening the sheet alone sends nothing. A failed first analysis requires a manual retry that sends the image again.

After a successful reply, the app keeps the original image and detector analyses in memory. Follow-ups send text only, including current focus, detector data, the latest ten exchanges and a rolling conversation summary. Closing and reopening the dialog on the same scan preserves the session. Leaving the result screen, restarting the app or opening another scan starts a fresh session. Keep identifiers out of free text. Browser previews use the offline guide.

Ask for a reply in a specific language to set the preference for that conversation. The assistant otherwise follows the language of the latest question. The settings and status labels remain in English.

The native dialog encrypts the key with AES-GCM using an Android Keystore key. The APK contains only the English prompt and model name. The desktop development environment is separate. No proxy or running PC is required. Device owners and compromised runtimes can still use the credential. For a shared service credential use server-side authorization.

See [Gemini API keys](https://ai.google.dev/gemini-api/docs/api-key) and [generateContent](https://ai.google.dev/api/generate-content).


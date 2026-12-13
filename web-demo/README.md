# DentalSelfie mobile web demo

An English, phone-first demo for a fictional dental clinic. The patient, dentist, reception and manager views work with synthetic cases stored in the browser.

## Run

Use Node.js 24. From this folder, run `npm ci` and `npm run dev`. Open the local address Vite prints. A phone connected to the same network can use the network address. For a static release, run `npm run build` and serve the `dist` directory.

## Walkthrough

1. Choose **Start photo check**, then **Smile alignment**. Use a sample photo and tap **Area 2**. Select **Ask a dentist**, review the attached area, enter a question and give consent before sending.

   Choose **Ask AI** for an instant private explanation. **Take a question to a dentist** copies just your question into an editable draft for the clinic. The patient home also offers **Ask a dentist** without a photo.
2. Use **Switch role** to open the dentist's queue. The selected box opens with its model score. Explore **Model details**, the illustrative **Attribution** layer and **Assistant** citations.

   In **Findings**, choose **Ask AI about this finding** to ask about the selected box, detector score or available attribution. The demo distinguishes the original model box from clinician edits.
3. Choose **Request another photo** and send a capture instruction. As the patient, add a supplemental sample crop.
4. Return to the dentist. Keep, adjust or dismiss a box. Draft a reply, preview it and sign. The patient sees the signed reply and its published revisions.
5. Request an appointment, offer a time as **Reception** and confirm as the patient. Try **How should I prepare?** on the confirmed appointment.
6. Use **Reset sample data** to clear the walkthrough. **Clinic guide** lists hours, fees and visit preparation and provides a route to the clinical team.

In a regular browser this walkthrough uses simulated camera photos and sample detections. In the Android APK, the same React screens use the phone's front or rear camera, run the ONNX detectors locally, and save consented photo questions and dentist replies to this device. Attribution in the sample dentist review is illustrative, and its assistant uses scripted responses. A clinic across multiple devices still requires the authenticated API handoff described in the product plan.

Run `npm test` for state-transition checks. See the [AI review plan](AI_REVIEW_PLAN.md).

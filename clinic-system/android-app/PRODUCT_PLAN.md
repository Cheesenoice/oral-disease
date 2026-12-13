# DentalSelfie patient app and clinic workflow

Graduation prototype, 25 November 2026. A patient chooses one of two goals, captures a usable view, sees candidate regions offline and chooses whether to share a case. **The patient never chooses individual model labels:** the selected goal automatically runs its complete model group. A dentist can inspect the original pixels and return an actionable response; reception coordinates an appointment in the clinic web portal.

```mermaid
flowchart LR
  Mode[Choose Bệnh răng or Thẩm mỹ răng] --> Guide[Frame and focus]
  Guide --> Review[Inspect captured photo]
  Review -->|Retake| Guide
  Review --> AI[Run all models in selected group]
  AI --> Result[Original photo and overlay]
  Result --> Local[Local history]
  Local --> Consent[Select photos and clinic]
  Consent --> Queue[Clinic inbox]
  Queue --> Dentist[Review or request another view]
  Dentist --> Reply[Patient receives reply]
  Reply --> Slot[Request and confirm appointment]
```

## Capture contract

| Goal in the app | Capture guide | Inference input |
|---|---|---|
| **Bệnh răng** | Show tooth surfaces and the gum margin. Include a close view with enough light and avoid glare. | Automatically runs caries, calculus and gingival appearance on the same accepted photo. Each model applies its own fixed-size preprocessing and outputs its own boxes. |
| **Thẩm mỹ răng** | Show the front teeth and their neighbors straight-on; keep the spaces and tooth edges in frame. | Automatically runs crowding at 576 and spacing at 640 on the same accepted photo. Findings are shown together with model-specific colors and summaries. |

**Before the shutter.** Use a lightweight preview analyzer on downsampled frames, initially 4 frames/s. Measure edge sharpness inside the guide, fractions of dark and saturated pixels, and movement between recent frames. Smooth readings over several frames and display one specific prompt such as “Hold still” or “Move the light to the side”. A still background can look sharp even when the teeth are blurred: the user always sees the captured image and can retake. Tune prompt thresholds on development captures across lighting conditions. Enable tap focus/exposure and optional pinch zoom; preserve capture resolution and record the camera zoom ratio. Preview magnification after capture only changes the display.

**After the shutter.** Decode the actual photo, apply EXIF orientation including mirroring once, allow a manual quarter turn, then review any proposed crop. Preserve the oriented original and crop rectangle. Letterbox the accepted region for each model using its recorded padding, channel order and scaling. The detector locates findings inside that view. Avoid automatic tooth-axis alignment, strong contrast enhancement or arbitrary zoom until a paired evaluation demonstrates benefit. Cropping a whole arch into isolated teeth would remove the context needed for the alignment task.

**Coordinate contract.** Store boxes normalized to the upright original. For a crop starting at (x0,y0), letterbox scale s and padding (px,py), convert each model corner (u,v) back with x=(u-px)/s+x0 and y=(v-py)/s+y0. Apply the display transform only when drawing. Save the transform and model version with each finding. The portal and phone can then render the same box even when zoom levels differ.

**Optional automatic mouth framing.** First ship the adjustable guide. Compare three variants on the same labeled photos: full-frame, user-confirmed crop and an automatically proposed ROI. If automatic framing is needed, use a separate lightweight localizer trained on mouth/arch regions. A lesion detector's empty output is ambiguous as a mouth-location signal. Preview the proposal, expand its margins and fall back to full-frame or retake when the proposal is uncertain. Measure missed ground-truth boxes outside the crop, end-to-end AP/recall in original coordinates, user overrides and added latency. Include tilted photos, open jaws, retractors, glare and partial mouths. Select a default per capture mode only after comparison.

## Screens and ownership

| Screen | Minimum behavior | Done when |
|---|---|---|
| Android capture and review | Choose one of the two patient goals, camera/gallery, group guidance, retake and cancel | New capture clears old predictions; the full selected model group runs automatically; portrait and mirrored images overlay correctly |
| Android result and history | Toggle boxes, tap a finding, inspect original, save/delete a dated session locally | Airplane-mode demo works; empty results say “Chưa đánh dấu vùng nào trong ảnh này” |
| Share with clinic | Pick clinic and photos, enter concern and contact method, preview payload and consent | Transmission requires an explicit send; failed sends can be retried without creating duplicate cases |
| Dentist inbox and viewer | Open assigned case, compare original and annotated views, confirm, dismiss, adjust or add a box; request another photo or recommend a visit | Original AI output survives every edit; patient receives the signed review with date and clinician |
| Reception and patient follow-up | Patient requests a visit; receptionist offers a slot; patient confirms or declines | Both sides see the same status; scheduling is available even when no AI box was found |

## Clinic implementation boundary

Use an Android local database for sessions, a small web portal, one API service, a relational database for cases/reviews/appointments and private object storage for consented images. Model inference runs on the phone. Cache reviewed replies for offline reading. The backend authenticates case access, limits staff to their clinic and restricts reception to scheduling fields. Strip location metadata on shared copies. Use a per-case access credential for patients and authenticated staff roles.

Store case ID, clinic, consent scope/time, patient concern, photo ID/view/dimensions, quality flags, model and preprocessing versions, AI boxes, dentist edits with author/time, reply and appointment state. Keep AI output and clinician revisions as separate records. Provide a deletion request for shared copies alongside local deletion. Use consented demo cases. Explicit permission for care and permission for future model training are separate choices.

Suggested API operations: create case with idempotency key, upload selected photos, submit case, list clinic inbox, submit versioned review, retrieve patient reply, propose and confirm slot. Validate ownership at each operation. A draft is local until sent. Distinguish queued/retry from received. A received case moves to under review, then needs photo or reviewed. A replacement photo appends a new view. Track appointment status separately and confirm slots transactionally to avoid double booking.

## Build order and defense demo

1. Deliver the offline grouped patient app: capture, orientation, group inference, box overlay and retake. Check photo-picker and camera paths and run both groups offline.
2. Deliver one clinic round trip: send one consented demo case, inspect it on a laptop, return a review, propose a slot and confirm or decline it on the patient device. Exercise a network failure and retry.
4. Rehearse a short defense: airplane mode for capture, deliberately blur a frame to show guidance, show a result and the original, reconnect, send with consent, then display the clinician reply on the same phone. Keep labeled sample photos for a repeatable second demonstration.

Acceptance focuses on three outcomes: correct overlay in original-photo coordinates, understandable retake guidance and a completed patient-to-clinic handoff. Track retake rate, time to accepted photo, warm end-to-end latency, duplicate submissions and clinician corrections. Use source-validation AP only for its recorded cohort. Phone-domain performance requires separately labeled phone photos.

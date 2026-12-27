# DentalSelfie · Role and demonstration guide

[Illustrated Vietnamese edition](08_TINH_NANG_DENTALSELFIE_VI.md) · [Retrieval details](07_RAG_EN.md) · [Android build](../clinic-system/android-app/README.md)

## Two record types

A **local scan** stores a photograph and the on-device findings. A **clinic case** carries a workflow such as review, appointment or follow-up. The Android prototype demonstrates multiple roles on one installation. The separate [LAN portal](../clinic-system/README.md) has its own API and database. Changing roles does not establish a secure multi-user deployment or synchronize these stores.

## Patient

Select **Start photo check**, choose the dental health or alignment track and use the rear camera, front camera or gallery. Capture freezes the preview. The selected group runs automatically. Tap a region to inspect the highlighted finding, then review the saved scan in photo history. A result without a box means the detector did not mark the submitted image at the configured threshold.

| Mode | Finding | Input edge | Default display threshold |
|---|---|---:|---:|
| Dental health | Visible caries | 640 px | 25% |
| Dental health | Calculus | 640 px | 60% |
| Dental health | Gingival appearance | 640 px | 30% |
| Smile alignment | Crowding | 576 px | 25% |
| Smile alignment | Spacing | 640 px | 25% |

Use an approved image to demonstrate consent, request review and choose an appointment. Booking without a photograph is a separate path. A demo case may expose controls that are unavailable for a local scan.

## Ask AI and Evidence

A scan works offline. Submitting the first question to the optional online service can transmit a photograph. Configure a personal key in **AI chat settings** only if needed. Use a numbered area to focus the question. Inspect an underlined citation, the evidence ranking and the PDF summary. The local library remains available without requesting a new answer.

## Dentist

Open a saved local scan and compare **Saved** with **AI review**. The review reruns one specialist and filters cached candidates. Lowering the threshold reveals additional low-score candidates for inspection. Raising it reduces clutter and can hide real findings. Preserve the original result and explain the trade-off. Confidence is a detector score. Area numbers identify boxes on this image. A same-mode comparison counts prior photographs and cannot measure disease progression.

For a clinic case, follow the review queue, inspect the relevant regions, add a note and review the weekly calendar. Use the role-specific review actions available for that record type.

## Reception and manager

Reception checks the visit queue, confirms available times and updates appointment or follow-up status. The manager view summarizes the demonstration records. Values reflect the current local state. Use synthetic data when testing the separate LAN portal. Its demonstration service is intended for a trusted network.

## Three acceptance walkthroughs

1. **Local detection.** With connectivity disabled, capture an approved photograph. Check orientation and overlay alignment, switch modes on a second scan, then reopen both records.
2. **Review and scheduling.** Choose an approved case, request review with consent, switch to dentist, change the review threshold and confirm that the saved result is unchanged. Book a time through reception and verify that the same slot cannot be confirmed twice.
3. **Evidence.** With online access explicitly enabled, submit a question, inspect the source summary, restart the app and reopen the conversation. Verify that another role does not inherit its history.

Run `npm test --prefix web-demo` for the [workflow tests](../web-demo/tests/demo.test.ts) and [retrieval tests](../web-demo/tests/chat.test.ts). Device checks still require an Android installation.

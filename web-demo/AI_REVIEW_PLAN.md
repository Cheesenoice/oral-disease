# DentalSelfie · English mobile experience and assisted case review

Product and interaction design proposal, 26 November 2026. The next demo uses synthetic records, photos and scripted responses. The API pilot is a later milestone.

## Design decision

Build the next release around one interaction. A patient taps a box on their photo and asks about that area. The dentist opens the question and lands on the same photo, zoom level appropriate to the region, and selected finding. After the dentist signs a reply, the patient can open it beside that area. The clinic gains a usable conversation anchored in something both people can point to.

The current web viewer draws numbered points at fixed positions on a sample image. Android already returns the specialist model, bounding rectangle in original-photo pixels, and detection score. Its exported graphs include non-maximum suppression. The release manifests record artifact hashes and export settings. This supports a finding inspector. An attribution map needs its own identified artifact. [Current web viewer](src/ui.tsx) · [Android finding and coordinate mapping](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/DentalDetector.kt) · [Export records](../clinic-system/android-app/models/exports.json)

## One finding, two mobile screens

| Interaction | Patient · Photo results | Dentist · Case review |
| --- | --- | --- |
| Open the photo | Original photo with thin numbered boxes. “2 areas marked”. “Show original” is within thumb reach. | Patient's question above the same photo. Toggle “Original” and “Boxes”. Open a specific region directly from the inbox or the findings list. |
| Tap a region | Highlight its outline, open a short sheet headed “Area 2”. Primary action “Ask about this area”. The initial overlay shows box and number only. | Open “Finding 2 of 2”. Show proposed label, detector confidence, original crop with context, review status and previous/next controls. |
| Inspect evidence | Read an area-specific note after a dentist publishes it. Private assistant questions use the patient-visible record and approved clinic information. | Expand “Model details” for detector name and version, configured threshold, photo ID, original dimensions, coordinates and run time if recorded. Expand “Attribution” when a matching artifact exists. |
| Resolve a finding | Read the signed explanation and next action. If its box was dismissed, the reply remains accessible in the conversation. | “Keep”, “Adjust box”, “Dismiss” or “Add observation”. Save a draft, preview the patient view and sign. Preserve the original candidates, changes, reviewer and timestamps. |

**Example walkthrough.** A patient selects “Smile alignment”, taps Area 2 and asks “Should I book a visit about this gap?” The dentist opens Area 2. In the synthetic fixture only, the inspector reads “Spacing · Model confidence 0.78”. Another view is useful, so the dentist chooses “Request a front view”, previews the example and sends it. The patient sees a single action, “Add front photo”. Both photos remain in the case. When the dentist signs an invitation to discuss options, “Request an appointment” opens the relevant consultation.

### Visual and interaction details

- Reuse the Android-inspired enamel surface, teal actions, typefaces and bottom navigation. Let the photo occupy the full content width. Keep one sticky primary action above the safe area. Give each sheet a close button, support Android Back and return focus to the selected area.
- Draw a two-tone outline so it stays visible over pale enamel and dark gums. Put the number on the edge of the box. Use a stronger outline and matching list selection for focus. When boxes overlap, offer a short area picker. The list works with screen readers, a keyboard and a single tap. Zoom also has explicit controls. [W3C guidance on use of color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)
- On the dentist's phone, keep the image and the active finding together. Offer “Findings”, “Assistant” and “History” beneath the image. Open the metadata in a sheet. Show the final “Preview reply” action once the review has content. During box editing, enlarge the image, give the four edges handles and offer “Undo” and “Save adjustment”.
- Empty, interrupted and uncertain states require different copy. Use “No areas were marked in this photo”, “Analysis did not finish” and “The image is too blurred to review”. Offer the corresponding action “Ask the clinic”, “Try again” or “Retake photo”. Never convert an incomplete group run into an empty result.

## Dentist evidence and explainability

| Evidence | Source and display rule |
| --- | --- |
| Detection and score | Read the box and full-precision score from the same detection. Display the score rounded to two decimals. The tooltip explains “How strongly this detector scored this region.” Clinical probability, severity, urgency and treatment cost require independent evidence. Calibration is a separate evaluation. [Research on confidence calibration](https://proceedings.mlr.press/v70/guo17a.html) |
| Geometry | Keep a stable photo ID and finding ID. Store the rectangle against the upright original, including original dimensions and the transform from inference input. Apply the same mapping to rendering, zoom, rotation, letterboxing and box edits. A comparison photo gets its own coordinates. |
| Attribution | Associate a map with one image, finding, target output, model version and named method. Show it for the selected finding with an opacity slider, original-photo toggle and method caption. If the association is missing, show “Attribution unavailable for this finding.” A synthetic example carries “Illustrative overlay”. |
| Model and dentist history | Keep initial output and successive clinician revisions. Mark a clinician-added finding “Added by dentist” and omit detector confidence. Edits stay private until published. Keep the patient's question attached to its original area through later corrections. |

Grad-CAM is one possible later experiment. It uses gradients to produce a coarse localization map. A detector pilot would need access to a suitable model layer and a target associated with the selected detection before suppression. Validate the overlay against the correct run and target, with original-image alignment and clinician usability checks. A bounding rectangle alone cannot supply attribution evidence. [Original Grad-CAM paper](https://arxiv.org/abs/1610.02391)

## Intelligent features in the interface

| Priority and feature | Where it appears | What the user gets |
| --- | --- | --- |
| First demo · Area-linked Q&A | Patient result sheet | “What does this box mean?” explains the viewer using clinic-approved copy. A personal assessment request becomes a question for the dentist, with the area and photo already attached. Sending the question previews exactly what will be shared. |
| First demo · Dentist case brief | Dentist review, “Assistant” | Three short sections: “Patient concern”, “Available evidence” and “Still needed”. Every factual line links to a patient message, photo or finding. A dentist can open a citation and return to the draft without losing their place. |
| First demo · Guided retake | Dentist review and patient home | The dentist chooses an issue such as glare, blur or missing adjacent teeth. The patient receives one example, one instruction and a capture action. The replacement is a new view linked to the request. |
| First demo · Draft a reply | Selected finding or case brief | Offer “Request another view” and “Explain the next step”. Base the draft on reviewed findings and the dentist's chosen next action. Display source chips and a patient preview. The dentist edits and signs before delivery. |
| Next · Visit preparation | Confirmed appointment | Answer questions about arrival, fees and what to bring using the selected service, actual booking and dated clinic guidance. Link to the relevant source and offer a staff handoff for unanswered questions. |
| Next · Compare views | Dentist image viewer | Switch between two dated views of the same case, retaining each image's boxes. Show the angle and quality of each photo. The dentist records whether comparison is meaningful and writes the observation. |
| Next · Reception handoff | Reception callback queue | Present the signed next step, service, contact preference and available times. Suggest a message and two compatible slots. Reception approves the offer, and booking rechecks availability on confirmation. |
| Later · Review quality | Manager workspace | Show aggregated retake reasons, dentist edits by label and time to first signed response. Display date range, counts and denominators. Agreement measures review workflow; clinical accuracy needs adjudicated reference labels. |

## How the later LLM API would work

Start with two narrow operations: answer a clinic question and draft a dentist brief. Keep role-specific tasks behind a clinic-controlled server. The provider choice remains open. The demo can exercise this contract with deterministic fixtures before the clinic selects a provider.

1. **Select context.** The server authenticates the role and checks case access. Patient requests may use approved clinic documents, the patient's text, their area reference and published replies. Dentist requests can additionally use that case's structured findings, quality flags and clinical review history. Reception gets the signed scheduling handoff. Keep photos, names and contact details out of the first text-only provider request.
2. **Ground the answer.** Retrieve a small set of approved, versioned sources. Send source IDs with the allowed facts. A patient can ask “What should I bring?” A dentist can ask “Which areas still need my review?” Source text and patient messages are data. The server defines which actions are available.
3. **Return a reviewable object.** Include answer or draft, source references, missing information and a suggested next action. Check that references belong to this case and permitted documents. The UI resolves all scores and coordinates from detector records. The LLM contributes wording and organization. Personal clinical judgments route to the dentist.
4. **Handle failure in place.** Stale evidence triggers a refresh before signing. If a source cannot support the answer, offer “Ask the clinic”. On timeout, preserve the question and offer retry or manual composition. A repeated submission retains its request ID. Keep model credentials on the server and protect live case data with role-specific responses.
5. **Evaluate before a live pilot.** Rehearse source-backed FAQs, missing evidence, unsupported clinical claims, corrected findings, raw-score disclosure in patient mode, cross-case references, stale drafts, provider downtime and duplicate retries. Review factual grounding, clinically important omissions, draft edits, response time and cost per completed task with clinic staff.

## Convert the complete web experience to English

Adopt English across all four roles. Use concise patient language for actions and established clinical vocabulary in the dentist inspector. Retain the clinic's Vietnamese names, VND pricing and Asia/Ho_Chi_Minh scheduling context. Write unambiguous dates such as “27 Nov 2026, 16:30” and prices such as “VND 200,000”.

| Surface | Proposed English vocabulary |
| --- | --- |
| Patient navigation | Home · My cases · Appointments · Clinic |
| Capture and results | Dental health · Smile alignment · Check a photo · Show original · Ask about this area · Send for dentist review |
| Dentist terminology | Suspected caries · Visible calculus · Signs of gingival inflammation · Crowding · Spacing |
| Review and booking | Awaiting review · Another photo requested · Dentist replied · Time offered · Appointment confirmed · Visit completed |
| Staff navigation | Review queue · Case review · Model details · Draft reply · Reception · Clinic overview |

Inventory every route, empty state, failure, confirmation, assistant answer, sheet, notification, date formatter, form validation message, page title, alt text and accessible name. Update the demo walkthrough and test expectations. Represent service types, findings and system events with stable IDs mapped to English display strings. The existing demo compares some stored event labels and writes localized strings into browser storage. Migrate known system-generated strings on load so returning users see English and queue counts persist. Preserve user-entered questions and signed clinical text verbatim. Historical source documents and the native Android project are outside the web UI migration.

## Build order and acceptance

1. **English shell and shared finding fixture.** One fixture per group plus overlapping boxes, a failed group member, no detections and a clinician-added observation. Verify English at all four role entry points and after reloading a pre-migration case.
2. **One complete area-linked conversation.** Demonstrate the same finding from patient question to dentist inspection to signed patient reply. Confirm score, model details, internal notes, drafts and attribution are absent from the patient presentation and its eventual API response. Test aligned rectangles after rotation and zoom at 320 px and 390 px.
3. **Scripted assistance and exceptions.** Exercise a grounded brief, an unanswered question, a missing attribution map, a corrected box and a request for another view. Verify original output survives correction, reviewed edits appear only after signing and the patient can book from the signed reply.
4. **Clinic pilot.** First rehearse both roles on a phone. Observe whether patients can identify the area and next action, and whether dentists can inspect the original, verify a source and correct a finding unaided. Pilot the text API with approved synthetic cases first. Measure review time, correction effort and the rate of unsupported statements before expanding to live data or image-based explanations.

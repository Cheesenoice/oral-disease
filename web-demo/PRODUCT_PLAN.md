# DentalSelfie for a single dental clinic

Product proposal · 26 November 2026 · Planning only

## Product and audience

Give a prospective patient a private way to show what concerns them, a named clinician who can review it, and a bookable first visit. Give that clinic an owner and next action for every submitted case through attendance, treatment discussion and follow-up. People should also be able to book directly or ask reception for help.

The proposed first release is a Vietnamese, mobile-first patient web experience and a desktop-first staff workspace for one clinic at one location. Someone following a clinic link or scanning its QR code can start immediately. Use the clinic's own name, team, services and availability when supplied. Use clearly identified fictional content for the walkthrough.

The existing [patient and clinic workflow](../clinic-system/android-app/PRODUCT_PLAN.md) supplies the two capture goals, consent boundary, clinician review and appointment handshake. The new web demo extends this into acquisition, service consultation and follow-up. The [current project status](../docs/STATUS.md) records which earlier prototype flows were actually verified.

## A patient's route through the product

| Surface | Interaction | What carries forward |
| --- | --- | --- |
| Clinic entry | Open via QR, campaign link or referral. See the team, location, opening hours and available services. Choose a photo check or a direct booking. | Anonymous entry source and chosen action. |
| Photo check | Choose dental health or smile alignment. Follow a goal-specific framing guide, use an example, review, retake or cancel. | Dental health covers caries, calculus and gingivitis. Alignment covers crowding and spacing. Each goal includes its full label group. |
| Photo result | Tap a marked region to see the corresponding finding, toggle the original, and read what the example can show. An unclear view offers a retake. An unmarked view still offers a review or booking. | Private session, original view, illustrative marks, image quality and the patient's own concern. |
| Request review | Preview selected views, recipient, concern, preferred contact channel and callback window. Give explicit permission and send. | One case reference, acknowledgement and a dated status timeline. Declining leaves the session private. |
| Clinic reply | Read the signed response, supply an additional view if requested, ask a question or request a visit with the suggested team. | Reviewer, timestamp, reason for visit, service and next action. |
| Appointment | Compare offered times, confirm one, view location and preparation, reschedule or cancel. | Confirmed appointment visible to the patient and reception. Conflicting slots return available alternatives. |
| After the visit | Read the dentist's options, rationale, estimated fees and next step. Choose to proceed, ask a question, decide later or decline. View clinic-authored care instructions and arrange follow-up. | Versioned proposal, patient decision and separately agreed follow-up. |

The patient home changes with their situation. A new visitor sees “Kiểm tra qua ảnh”. A returning patient sees the most actionable item first, such as “Bác sĩ cần thêm một ảnh” or “Xác nhận giờ khám”. Proposed bottom navigation is Home, My cases, Appointments and Clinic, localized into Vietnamese. The assistant opens inside the relevant task.

## The staff's working day

| Role | First screen | Decisions and output |
| --- | --- | --- |
| Dentist | Assigned review queue ordered by clinic-defined priority and waiting time | Compare original and marked views, retain or dismiss observations, request a new photo, hand off to a colleague, sign a reply or recommend an examination. After an attended visit, author options and an estimate. |
| Reception | Today's appointment list and callbacks due | Accept ownership, record contact preference, propose a compatible time, handle an unanswered callback, record arrival or a missed visit and agree a new follow-up. Show scheduling context and contact details only as needed. |
| Manager | Unassigned cases, overdue responses, available appointments and attendance by referral source | Reassign ownership, adjust available slots, maintain verified service details and inspect aggregate funnel counts. Each queue count opens the matching list. |

Route on separate fields for patient goal, service interest, requested contact, visit stage and clinician-set review priority. A person can have multiple interests and a single contact owner. An interested patient receives the explanation, clinician profile, appointment length and indicative fee for the next relevant consultation. For example, a patient asking about spacing can request an orthodontic assessment. The procedure and personalized price follow the examination. Reception can filter due callbacks by agreed date. A declined offer closes the sales follow-up unless the patient reopens it.

## AI that supports the workflow

| Capability | Demonstrate with fixtures | Intended live behavior |
| --- | --- | --- |
| Capture coach | Good, blurred and poorly framed examples, each with one actionable prompt | Validate quality checks on target devices before enabling automated feedback. |
| Patient assistant | Scripted conversations about hours, sample fees, appointment preparation and a signed dentist reply. “Ask the clinic” hands off the question with permission. | Retrieve clinic-approved content with source and review date. Route personal clinical decisions, uncertain answers and clinic-defined urgent scenarios to a human or approved urgent-care instructions. |
| Dentist drafting assistant | Summarize the stated concern and draft a response with links back to the source photo and patient wording | Keep drafts editable, preserve their provenance and send only after the clinician signs. |
| Reception assistant | Suggest a callback from the recorded preference and available slots | Staff approve the recipient, wording and time before any outbound contact. |

## Visual system and first build

Use the requested frontend-design, design-taste-frontend and hallmark skills. Put one recognizable interaction at the center of the product: the same dental photograph, selected region and clinician note remain visually traceable from the patient's result to the dentist's review. On mobile the explanation opens below the image, above a reachable primary action. On desktop the inbox, image viewer and response editor sit side by side. Use authentic clinic or licensed illustrative photography with documented permission.

Proposed tokens are porcelain #FAF8F3, ink #19352F, clinical green #176454, muted line #D5DFD8 and amber #925412. Use Be Vietnam Pro with Vietnamese glyph coverage. Pair status colors with text and icons. Provide large touch targets, keyboard focus, zoomable findings, legible fees and dates, and reduced-motion behavior. Keep the marketing entry spacious and the work queues compact.

Build later inside this folder using React, TypeScript and Vite. Serve one static bundle and supply separate patient and staff routes. Put synthetic fixtures, state transitions and replaceable data access behind a small interface shared by both role views. Model capture, consent, review, booking, proposals and messages as distinct records linked by case ID. Persist only synthetic scenario choices and transitions in the browser; support refresh, role switching, and a reset to the starting fixtures. A same-browser walkthrough is the scope of synchronization. Display a demo indicator throughout.

Use a simulated camera and approved sample images. Findings belong to the corresponding fixture image. All assistant prompts, availability, fees and delivery receipts are scripted. The simulator contains no real accounts, uploads, inference, messaging or payment. In production, browser camera access requires permission and a secure context. [Browser camera documentation](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)

## Delivery sequence and acceptance

1. Define the synthetic caseload, service catalog, roles, vocabulary, event transitions and visual tokens. Include one multi-finding health case, one alignment case, one poor view, one unmarked view and one returning patient.
2. Build the health case from patient entry through consent, dentist review, reception handoff and confirmed appointment. Verify that the three roles see the same case and the right fields after refresh.
3. Add alignment, direct booking, another-photo requests, slot conflict, cancellation, rescheduling, missed visit and failed-send retry. Repeated submissions produce a single case.
4. Add the attended visit, alternative proposals, acceptance/deferral, due callbacks, care instructions and recall. Add scripted assistants inside those flows. Each action updates the relevant queue or timeline.
5. Review responsive layouts at phone, tablet and desktop sizes, keyboard navigation, text scaling, long Vietnamese names and empty/error states. Rehearse a single walkthrough from QR entry to recall, and a second in which the patient declines sharing and the clinic receives nothing.

Demo acceptance includes a pending estimate remaining a draft until signed, a declined proposal generating no sales reminder, and an appointment booked directly appearing in reception without requiring photos. Manager counts must derive from the same fixture events as the queues. Use the number of unique attended first visits from submitted cases as the primary business measure. Show the submitted-to-attended ratio with a stated cohort and observation window; track time to first human response, no-show rate and overdue cases alongside it. Treat sample counts as demonstration data.

## Transition to a live clinic

First pilot scheduling, consented intake and human review with named clinic owners. Agree service names, prices, clinical escalation language, coverage hours and follow-up commitments. Validate them with an actual dentist and receptionist. Map existing practice software and choose a single authoritative appointment calendar. Before using real records, deliver identity and role-based authorization, private image storage, consent and retention controls, access auditing, deletion handling, backup recovery, monitoring and a tested staff fallback for downtime. Review the intended use, privacy obligations and clinical responsibilities for the deployment jurisdiction with qualified local reviewers.

Next, enable transactional appointment booking, opt-in notifications, and reconciliation with the clinic's practice system. Check concurrent booking, retry, delivery failure and revocation end to end. Introduce live AI only after clinician review of each intended use, representative phone-image and language evaluation, human escalation tests, monitoring and a rollback path. The current local prototype's unauthenticated API is unsuitable for exposure to patients. For governance background see [WHO guidance on multimodal models in health](https://www.who.int/publications/i/item/9789240084759).

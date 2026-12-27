# Project status · E11 handoff

Original archive recovery is documented in [Restore the originals](handoff/RESTORE_ORIGINALS.md). OMNI and both PKNU downloads matched the SHA-256 ledger. D1, D2 and both MIO files matched the publisher checksums and sampled byte ranges. Keep the nine Roboflow exports until replacements pass a content check. For a new audit, restore only the required archives and verify them against the ledger before extraction.

[English handoff](handoff/README.md) · [Dataset versions](handoff/DATASETS.md) · [Kaggle notebooks](handoff/KAGGLE.md) · [Final models](handoff/MODELS.md) · [Held-out comparison](reports/heldout/README.md)

The five Android specialists, training evidence, held-out evaluation, clinic prototype, bilingual thesis and both 92-slide defense editions are archived. The source tests have been used. No new training or model selection is active. Earlier plans and pending actions below are a dated work log.

- Recovered the exact 16.62 segmentation teacher from Kaggle. A fresh GitHub checkout restored the app source weights and built the ARM64 debug APK and web UI. The Python suite passed 50 checks. The web suite passed 11.
- Restored 2,175 D1 and 1,067 D2 images from extracted original inputs using the committed split assignments. Image, label and manifest checks passed. Versioned manifests alone no longer cause missing image directories to be treated as ready.
- The Kaggle directory distinguishes 97 listed kernels from 37 local staging records. The [public recovery dataset](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-e11-public-handoff) contains no training images. Its 48 contents were downloaded individually and verified against the digest file. The original jobs were preserved.
- [Kaggle access register](handoff/PUBLIC_DATASETS.md) · All 23 team datasets are under trihuynhviprovcl. The 23 public datasets include the [public handoff v2](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-e11-public-handoff/versions/2). Each of its 49 files was verified separately. The combined v2 ZIP returned HTTP 404. Use the [verified downloader](../src/scripts/download_public_handoff.py).
- The [public recovery copy](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-e11-research-handoff) retains v1. The backup is accessible without signing in. Its SHA-256 ledger matches the original release. No project datasets remain under hngphc73. Historical training kernels retain their original owners.
- Next action on a new machine is to follow the [restore checklist](handoff/README.md) and run `python src/scripts/verify_handoff.py --weights`. Retain the original archive backup and private working material separately.

---

## Earlier project log · 29 November 2026

## Application feature guide

The [Vietnamese feature guide](../report/08_TINH_NANG_DENTALSELFIE_VI.md) maps the four roles, offline scans, online chat, evidence and scheduling to the current interface. It distinguishes local photo reviews from clinic records and sample-only controls. Next run its three walkthroughs on the ARM64 demo phone using approved demonstration photos.

## Dentist threshold review

Open Dentist, choose a locally stored scan, then choose **AI review**. The Android app runs one specialist on the saved JPEG and caches the preview in the open case. The slider filters candidates from a verified in-memory ONNX copy with a 0.05 score gate. **Saved** retains the original boxes and chat. Scores can differ after JPEG encoding. After replacing any ONNX asset, run `python clinic-system/android-app/build_review_manifest.py` with ONNX installed and verify the five graphs before rebuilding. A hash mismatch disables the affected preview.

Same-mode counts describe other saved photos only. The second-opinion flag stays local. Neither feature estimates disease frequency. The browser without native inference can only filter existing boxes.

Both debug ABIs built. Android 15 emulator checks covered all five specialists, including empty alignment results. One caries example showed one area at 25% and two at 5% (extra score 11.8%). The stored results were unchanged. TypeScript, 11 web tests and 320/390 px browser checks passed. Next verify latency, contrast and touch targets on an ARM64 phone.

## RAG technical report

The [Vietnamese RAG report](../report/07_RAG_DENTALSELFIE_VI.md) documents the current retriever, worked examples, Android storage and limitations. Five retrieval scenarios were run locally and all five chat tests passed. Next collect independently labeled queries before reporting retrieval quality.

## Clinic forms

Dentist notes and patient replies now have separate editors with save feedback. Shared form controls and the Android key field were restyled. The ARM64 debug build passed. Browser tests at 320 and 390 CSS pixels verified reopening saved notes and replies. Next inspect keyboard behavior and the native settings dialog on a phone.

## Dentist scan details

Open **Switch role → Dentist → Shared for review** or **On-device scans**. Tap a row to open the saved image, area confidence bars and pixel coordinates. The review uses recorded detections without rerunning the models. **Other cases** defaults to all stages. Android 15 emulator checks opened both local routes, selected Area 2 and zoomed. Browser checks at 320 and 390 CSS pixels also covered replies, note persistence, scans without detections and the existing sample workflow. Next verify long lists and portrait photos on the ARM64 demo device.

## Tooth Fairy assistant

The [waving mascot](../clinic-system/android-app/branding/tooth-fairy-wave.png) appears on Ask AI and the clinic guide. Chat headers, replies and AI settings use the original avatar. The ARM64 debug APK contains both images. TypeScript, 11 Node tests and browser checks of the bundled UI at 320, 390 and 478 CSS pixels passed. Citation navigation and PDF reading still worked in the browser. Next check the updated chat with the keyboard open on the demo phone.

## Evidence ranking and PDF reader

The [Evidence tab](../clinic-system/android-app/README.md#local-evidence-and-location-answers) stores per-question retrieval scores and distinguishes cited documents from other matches. All 33 bilingual pages in 14 offline PDF summaries were checked against the card text in the APK. Eleven Node tests passed. Browser checks covered mobile ranking, citation navigation, filters, page changes and zoom. Android 15 emulator checks covered the library, local rendering, page changes and hardware Back. Next verify a fresh online conversation on an ARM64 phone and compare its saved trace after restart. No new patient image was uploaded for these checks.

## Tooth Fairy app icon

The [Tooth Fairy artwork](../clinic-system/android-app/branding/dentalselfie.png) is used for the Android launcher, clinic header and web favicon. ARM64 debug assembly passed. APK inspection confirmed the adaptive launcher, five legacy densities and the bundled header image. Next check the launcher mask on the demo phone.

## Android scan chat and local retrieval

The [Android chat guide](../clinic-system/android-app/README.md#local-evidence-and-location-answers) covers the 33 bilingual cards, 14 sources, citation validation, encrypted per-scan memory and display-relative box map. ARM64 debug assembly succeeded. APK inspection confirmed the cards and five ONNX assets. TypeScript and ten Node tests passed. A direct two-turn API smoke check used a synthetic diagram and recovered Area 1 on a text-only follow-up. No patient image was sent. Next verify touch tooltips, role separation and restart recovery on an Android device.

## E11 five research stories

The [84-slide story edition](../defense_slides/output/DentalSelfie_Defense_VI_E11_Story.pptx) uses three timed 10-slide blocks and a Q&A index on slide 31. PowerPoint rendered the deck, reopened edits to 39 tables in a test copy and verified 97 attached connectors. Rehearse the [15-minute script](../defense_slides/Speaker_notes_VI_E11_Stories.md), including the handoffs after slides 10 and 20 and the 40-second demo on 29. Device accuracy remains unverified.

## E11 multi-stage transfer module

The [78-slide deck](../defense_slides/output/DentalSelfie_Defense_VI_E11_Transfer.pptx) and [script](../defense_slides/Speaker_notes_VI_E11_Transfer.md) cover transfer on slides 71–78. PowerPoint rendered all slides. Rehearse 74–76 for pre-head tensor matching and 77–78 for the calculus checkpoint chain. The two-stage caries example is hypothetical.

## E11 visual feature module

The [70-slide presentation](../defense_slides/output/DentalSelfie_Defense_VI_E11_Features.pptx) adds slides 60–70 on visual cues, training, transfer learning and five illustrated label studies. PowerPoint rendered all 70 slides. Rehearse the optional detour after slide 5 and return to slide 6. Visual cues are hypotheses, not measured feature attributions.

## E11 defense diagrams — 18 December 2026

The [59-slide deck](../defense_slides/output/DentalSelfie_Defense_VI_E11_Flows.pptx) includes 13 editable diagrams adapted from the Vietnamese thesis. PowerPoint reopened the deck and confirmed the 57 connectors are attached and the 28 original tables retain their values. Next, rehearse the two branches on slide 13 and use the [speaker notes](../defense_slides/Speaker_notes_VI_E11_Flows.md) for questions on slides 54–59.

## Team E11 Android defense update — 17 December 2026

The [Vietnamese team deck](../defense_slides/output/DentalSelfie_Defense_VI_E11_Mobile.pptx) and [timed script](../defense_slides/Speaker_notes_VI_E11_Mobile.md) retain three five-minute sections. PowerPoint rendered all 53 slides. The appendix distinguishes desktop INT8 timings and historical Android screenshots from proposed device measurements. Next, rehearse slides 22–24 and open slide 50 to explain why the archived 31% calculus box disappears at the current 0.60 threshold.

## Android gum detection sensitivity

Rebuilt the ARM64 debug APK with the gum display threshold lowered from 0.50 to 0.30. In the archived ONNX development sweep, this change improves D2 box matches at IoU ≥ 0.50 from 1,658 to 1,808 out of 1,870, while MIO healthy source images with at least one alert rise from 23 to 30 out of 47. Next device check is to import the same image again for a fresh scan at the new threshold.

## AI chat labels and reply language

The ARM64 debug APK uses neutral labels in the chat, settings and error messages. The cloud upload notice remains visible. The prompt follows the user's requested reply language, and the conversation context retains explicit preferences for follow-ups. Next device check is to request an English reply in a Vietnamese conversation and verify the preference carries into a later turn.

## Android alert thresholds — 17 December 2026

The ARM64 APK now filters new calculus and gum detections at 0.60 and 0.50 respectively. Other models retain 0.25. Run `.venv/Scripts/python.exe src/scripts/audit_android_alerts.py` for the [development sweep](reports/android/alert_sweep.json). Desktop ONNX CPU used the bundled graphs with OpenCV letterboxing. PKNU normal alerts fell from 11/11 to 9/11 and positive alerts stayed 10/10. OralHygiene close-up matches fell from 81 to 45 of 127. MIO healthy alerts fell from 30/47 to 23/47 and positive alerts from 59/65 to 58/65. D2 matches fell from 1811 to 1658 of 1870 after counting one repeated annotation once. Matches use greedy IoU >= 0.5. Image alerts count any box. These reused development cohorts show substantial residual false alerts and lost sensitivity. Next, compare the same phone captures on device before considering further increases. ADB had no attached device.

## Gemini photo chat — 17 December 2026

The ARM64 debug build and TypeScript check succeeded. The first submitted question now includes a resized JPEG and detector context. Subsequent questions reuse structured analysis and conversation memory. A live desktop API probe with a synthetic six-tooth diagram recovered the second tooth and score 0.82 on a follow-up without an image or detector rows. A previous attempt received HTTP 503. No automatic image retry is performed. Next, verify the complete flow on Android using a demo scan, including switching selected regions and reopening the dialog.

## Optional Gemini chat — 17 December 2026

Built the ARM64 debug APK with native key entry, Android Keystore encryption and opt-in English text chat for patient results and dentist review. The desktop API probe returned five complete replies to synthetic prompts across two prompt revisions and two HTTP 503 responses. The final prompt passed the routine and urgent examples on retry. The APK retries one 503. A scan of decompressed APK entries found no development key or .env file. Next, verify save, restart, online chat and key removal on a connected Android device. No device was attached during this build.

## Three-speaker defense, 17 December 2026

The [Team E11 presentation](../defense_slides/output/DentalSelfie_Defense_VI_E11.pptx) has three consecutive five-minute speaking slots, timed presenter notes and assigned Q&A leads. PowerPoint rendered 45 slides. Next action is a timed rehearsal using the [team script](../defense_slides/Speaker_notes_VI_E11.md), with handoffs after slides 9 and 17 and a 50-second demo on slide 24.

## Vietnamese defense edition, 17 December 2026

The [Vietnamese deck](../defense_slides/output/DentalSelfie_Defense_VI.pptx) follows the English edition's 45-slide order. It includes 13 editable charts and [Vietnamese presenter notes](../defense_slides/Speaker_notes_VI.md). PowerPoint rendered all slides. The source screenshots retain their original labels. Next action is to rehearse slides 1–25 and use slide 26 to navigate committee questions.

## English graduation defense slides, 17 December 2026

The [defense package](../defense_slides/README.md) contains a 25-slide talk and 20 supporting slides with English presenter notes. PowerPoint rendered all 45 slides. The charts use archived CSV histories. Slides 19–20 separate research results from the packaged gingival and crowding variants. Next action is a timed team rehearsal with the offline demonstration at slide 23.

## Report files organized by language — 13 December 2026

Grouped the current English report and its 14 flowcharts under `final_thesis_report/en/`; grouped the Vietnamese report, its flowcharts and separate forms under `final_thesis_report/vie/`. Removed superseded generated DOCX/PDF exports from the old shared `output/` folder and removed its stale Word lock files. Retained Markdown sources, scripts, archived chapters and evidence so both editions remain reproducible. The current 72-page English and 74-page Vietnamese PDFs are linked in `final_thesis_report/README.md`.

## English thesis rebuilt from Vietnamese edition — 13 December 2026

Created a separate English edition from the expanded Vietnamese report source, using the same PTIT cover geometry, outer spine, assignment page, front matter, seven chapters, references and appendices. Generated a matching English flowchart set. The A4 export contains 72 pages. Current files and sources are grouped under `final_thesis_report/en/` and `final_thesis_report/vie/`; rebuild steps are indexed in `final_thesis_report/README.md`.

## English report allocation update — 13 December 2026

Updated the English thesis work-plan table to match the Vietnamese 15-item allocation: three shared tasks and four tasks for each student. Bold emphasis now marks the relevant dental labels in each member's tasks. Rebuilt the 49-page English DOCX/PDF and inspected the allocation page; the existing English flowcharts remain labeled in English. The report sources and rebuild steps are indexed in `final_thesis_report/README.md`.

## GitHub project handoff — 13 December 2026

A fresh GitHub checkout fetched all 281 LFS paths and passed `git lfs fsck`. It contains 161 notebooks, 114 epoch-history CSVs, 131 log files and 121 metric summary files across `data/runs/` and `spacing_nwd/`. Both release APKs downloaded and passed SHA-256 and Android signature verification. The clone built the Android debug APK and clinic portal, and passed six web and four clinic API tests. The handoff fixes make the build use installed Android tools and allow the clinic demo and tests to run without local demo photos. Next action for metric reproduction is to retrieve the pinned input datasets listed in `docs/FINAL_METRIC_SELECTION_2026-11-24.md`.

The handoff includes the Android and clinic sources, Vietnamese thesis, reproducible metrics and training histories, and archived checkpoints. The five FP32 ONNX files used by the app are under `clinic-system/android-app/app/src/main/assets/`. The [Android debug release](https://github.com/Cheesenoice/oral-disease/releases/tag/dentalselfie-android-v0.2) is the distribution point for the APK. To reproduce a reported result, start with `docs/FINAL_METRIC_SELECTION_2026-11-24.md` and fetch the matching checkpoint with Git LFS. Keep local-only notebooks, private captures, and live clinic storage outside the public archive.

## Vietnamese report layout under Decision 449

The updated [74-page Vietnamese report](../final_thesis_report/vie/DentalSelfie_PTIT_Report_VI.pdf) follows the supplied Appendix 3 order and uses “Nhóm E11” in the left footer. The outer cover includes the three student names, program and inferred 2022–2026 cohort on its spine. Both covers use the user-supplied PTIT logo. The report includes the unsigned assignment and student signature fields. Next action is to use the actual approved assignment page and obtain the required signatures before binding.

## Vietnamese submission report update — 11 December 2026

The [71-page Vietnamese submission report](../final_thesis_report/vie/DentalSelfie_PTIT_Report_VI.pdf) includes a 15-item group work plan with three shared items and four per student, consistent with the standalone allocation form. The bibliography contains 32 references across printed pages 59–60. Next action is submission of the updated report and separate paperwork.

## Group work allocation form — 11 December 2026

Updated the separate one-page [group work allocation form](../final_thesis_report/vie/forms/DentalSelfie_Phan_Cong_Nhom_Chia_Deu.docx) using the supplied Word template. Each member has a data and model branch plus an app feature area, with shared data preparation and testing. All three students have 5/5 in each self-assessment criterion. The form records completion on 2 December 2026 and submission on 11 December 2026.

## Expanded Vietnamese graduation project report — 9 December 2026

The current [Vietnamese Word and PDF editions](../final_thesis_report/README.md) contain 70 pages across seven chapters, with the assignment sheet delivered separately. The report documents image processing, feature extraction, detector and ROI model architectures, per-label experiments and Android deployment. Fourteen flowcharts use vertical or stepped layouts with larger Vietnamese labels. Eight added English-language experimental figures document learning curves for five detectors and an ROI classifier, threshold and error analysis, the spacing ablations, and the FP32/INT8 trade-off. Chapter 7 maps likely defense questions to the available evidence and its scope. Appendix B summarizes 12 numbered notebook ranges by function and retains the Kaggle and checkpoint references for reproduction. Nine Android 15 emulator captures show the camera and clinic screens, offline inference for two repository sample photos, and the saved scan history. Airplane mode was active and Wi-Fi disabled for the two scans. The camera preview was synthetic and phone camera behavior remains unverified in this session. Next action is to confirm cover metadata and review Chapters 4–7 with the supervisor before submission.

## Undergraduate graduation project report correction — 9 December 2026

Updated the English and Vietnamese covers, running headers and Word metadata to identify DentalSelfie as an undergraduate graduation project. The cover order follows the published PTIT graduation project example and uses the existing team and Faculty of Information Technology 2 metadata. Replaced the standalone assignment sheet with a Vietnamese graduation project version. Verified the cover renders and confirmed 49 English pages, 37 Vietnamese pages, and one page for the assignment sheet. The report body and its figure layouts were preserved. Next action: confirm the assignment and submission dates and obtain the supervisor's signature on the separate sheet.

## English and Vietnamese PTIT report editions — 9 December 2026

Moved the task assignment sheet outside both reports. Exported the revised English report with 49 pages and the Vietnamese edition with 37 pages. Both include seven chapters and open the table of contents on physical page 3. Enlarged five oral-photo montages by splitting dense grids or rearranging panels. Both editions use the original images. The updated files and separate one-page assignment form are linked in [the thesis report README](../final_thesis_report/README.md). Next action: review the Vietnamese terminology and confirm the dates and responsibilities on the standalone assignment sheet.

## PTIT cover correction — 9 December 2026

Replaced the logo on both report covers with the supplied PTIT PNG. Matched the thin black frame to the original PTIT sample and aligned both frames with fixed page coordinates. Inspected both rendered covers and checked the embedded logo hash. The exported report has 46 pages, with identical extracted text from page 3 onward. Next action: review the covers and sign the task assignment sheet before submission.

## Internship task assignment form — 9 December 2026

Drafted the DentalSelfie assignment form in English using the BRCA example's field order and the thesis metadata. Page 3 of the PTIT report contains the form, with standalone DOCX and PDF copies linked in [the thesis report README](../final_thesis_report/README.md). The tasks are proposed assignments. Next action: confirm the allocation, fill in the actual internship period and approval date, and obtain the supervisor's signature.

## PTIT template report edition — 9 December 2026

Built the English DentalSelfie edition using the original PTIT internship-report sample and the BRCA example's seven-chapter research progression. Microsoft Word refreshed the content, table and figure lists and exported an A4 PDF with 46 physical pages and 36 Arabic-numbered pages. The editable Word file, PDF and rebuild instructions are indexed in [the thesis report README](../final_thesis_report/README.md). The sequence is outer cover, inner cover, outline assignment form, contents, acknowledgements, abbreviations, table and figure lists, team plan, introduction, chapters, conclusion, appendices and references. Next action: insert the approved DentalSelfie assignment form on physical page 3 and refresh the Word fields before submission.

## Report preparation and relocated project paths — 9 December 2026

Confirmed the repository root remains `C:/Users/huynh/Desktop/oral-disease`; the application components now live under `clinic-system/`, while research, report, and figure roots remain unchanged. Updated the report entry point and added `docs/REPORT_HANDOFF.md` with canonical report sources, generated outputs, rebuild steps, known provenance gaps, privacy handling, and the pre-export checklist. Internal links passed for the project README, agent handoff, supervisor report README, final report README, and assembled thesis Markdown. The final thesis PDF is 87 pages and was last exported 29 November; the IC2IT paper PDFs were last regenerated 2 December. The thesis DOCX builder still depends on the machine-local PTIT template at `C:/Users/huynh/Desktop/skillset/gen_report/` and installed Microsoft Word. The archived calculus run still lacks a verified Kaggle kernel/version receipt. Next action: reconcile any post-29-Nov research changes against the thesis chapters, then rebuild and visually inspect the final DOCX/PDF using the institutional template.

## Kaggle agent handoff — 3 December 2026

Created the Vietnamese skill at `C:\Users\huynh\Desktop\kaggle-agent-skill\SKILL.md` for dataset packaging, T4 x2 notebook submission, 12-hour session budgeting, sparse monitoring, and exact-version collection. It records the historical handles `trihuynhviprovcl` and `hngphc73` without storing credentials. Kaggle Terms prohibit one person from controlling multiple active accounts, so it does not document quota rotation; it describes using both T4 GPUs in one session instead. Kaggle CLI 2.2.3 and official docs were checked. No live quota/kernel status, upload, or training run was performed. Next: an agent should read this skill and the current project status before any authorized Kaggle action.

**30 November 2026.** The [IC2IT 2027 supervisor draft](../paper/ic2it2027/README.md) is a nine-page Springer manuscript with Vietnamese-order author names, numbered PTIT affiliation, and supplied emails, following the supervisor's IC2IT chapter conventions. The final reviewer pass expanded the bibliography to 18 sources, identified the precedent for the 50:50 loss and verified the results table and paired examples. The existing spacing checkpoints and validation artifacts support the results. Next action is author and supervisor review before conference submission.


The English final thesis acceptance report is available in [`final_thesis_report/`](../final_thesis_report/README.md). The A4 Word and PDF exports contain 87 pages as of the 29 November rebuild. The package includes source chapters, figure provenance, Mermaid sources, the notebook register and reproduction appendices. The latest report-readiness audit and next action are recorded at the top of this status file and in [`REPORT_HANDOFF.md`](REPORT_HANDOFF.md).

The second English supervisor progress report is available in `progress_report_02/` with editable Markdown, figures, Mermaid sources, build scripts, a 16-page DOCX and Word-exported PDF. Its validation figures retain cohort and model distinctions. The DOCX rendering helper could not run because LibreOffice was unavailable; a rasterized overview of all PDF pages was reviewed instead. Next, confirm cover metadata and review the report with the supervisor.

## Repository layout — 29 November 2026

Grouped the Android app, local clinic API and dentist/reception portal under `clinic-system/`. Each remains a separate component because they have different runtime responsibilities. The shared Android WebView source stays in `web-demo/`. Updated build scripts, launcher paths and documentation links. Research sources, checkpoints, manifests and the current arm64 APK remain in place. Reinstall the removed npm dependencies with `npm ci` before rebuilding either web app or the APK.

Development is paused for supervisor review. The [English research report](../report/README.md) organizes five label histories, 166 notebooks, reproducible figures and Android checkpoint provenance. The next action is supervisor review of the validation cohorts and proposed phone evaluation.

Repository cleanup retained all source and experiment evidence. Removed regenerable web and portal `node_modules`, Android Gradle/Kotlin caches, Python bytecode caches, local YOLO validation output under the root `runs/detect`, and Android intermediate build directories. Kept the installable debug APK, model assets, immutable/raw and processed data, pilot data, split manifests and collected `data/runs` evidence for continued experiments. The three clinic components now live under `clinic-system/`. Rebuild web dependencies with `npm ci` in the relevant project folder. Rebuild the APK with `./clinic-system/android-app/build-local.ps1`. No research dataset or checkpoint was removed.

## Camera capture page revision — 26 November 2026

Redesigned only the shared React `Take a dental photo` screen: removed the sample mouth image, kept the preview and controls as two separate boxes, and made `Start photo check` request the camera directly. Camera switching now keeps the previous stream alive until the replacement is playing and covers the transition with a captured frame to avoid a black flash; the Android WebView permits the muted preview to start without an extra play prompt. Capture freezes the displayed frame immediately, and front-camera pixels are mirrored into the saved photo to match the live selfie preview. The TypeScript/Vite production bundle and arm64 debug APK build completed successfully. APK: `clinic-system/android-app/app/build/outputs/apk/debug/app-debug.apk` (148,755,031 bytes; SHA-256 `f377a382104b994a50b422da6d71bc04d10b6b07160000f0a37c5ebdc4ef6613`). ADB reports no attached devices, so runtime camera switching and capture still need verification on the tablet.

### Result area chips — 26 November 2026

The patient result's area chips now use a two-row grid that scrolls horizontally when there are more findings. This caps vertical growth, preserves the selected-chip styling and keeps swipe scrolling available on mobile; the scroll region is keyboard-focusable. The arm64 debug APK rebuilt successfully at `clinic-system/android-app/app/build/outputs/apk/debug/app-debug.apk` (148,755,031 bytes; SHA-256 `c12c787d749aa0c1f9e6176be1d71086075e3cce84ee2593b5025929f6569a4c`).

## Android clinic UI — 26 November 2026

Built the arm64 debug APK with the shared English web-demo UI as its launcher. Verified installation, patient home and dentist calendar navigation on an API 35 emulator. The previous build exposed the legacy native scanner in the role menu; that route was removed in the correction below. All six web workflow tests passed on the earlier web UI. Next device check: verify physical-camera capture and the new clinic handoff on the target phone.

### Web UI parity and camera controls — 26 November 2026

Kept `web-demo` as the single React UI source bundled by Gradle. Fixed the local dentist-reply form so its label, textarea and save states use responsive form styling; expanded Android WebView asset MIME handling; and made front/rear selection exact. The front-camera preview is mirrored for a natural selfie view. Real result boxes preserve the source photo aspect ratio and are tappable, with matching area chips and model-score text; the selected area follows into the consented dentist question. Mobile styling now keeps box tags on one line, positions them beside the box, gives small boxes a larger invisible tap target, restores spacing below the real photo, and hides the device-status pill on narrow headers to prevent overlap. Tested at 320 CSS px and the default emulator width: imported validation image `014f6255c69d00613d65.jpg`, ran the local ONNX health group, saw two boxes at 31%/87%, selected the caries area, and confirmed its 87% model-score explanation appeared without overlap. This is runtime/UI evidence, not a model accuracy claim. Web TypeScript/Vite builds and all six existing web state tests pass. The latest arm64 APK rebuilt and installed. Manually verified patient consent → dentist reply save → patient reopening the reply. The emulator's virtual camera does not prove separate physical front/rear lenses or a successful camera capture; verify both on OnePlus Ace 5. Continue visual comparison of the remaining patient/staff screens before adding features.

### New-interface routing correction — 26 November 2026

The launcher is the new React/WebView app (`ClinicActivity`). Removed the menu entry and WebView route to the old native scanner, then removed its Activity and image-share alias from the APK manifest. Kotlin in the shipped app now supports the new UI's file chooser, ONNX inference bridge and local scan store. Rebuilt and reinstalled the arm64 debug APK; the emulator opens the new patient home. APK: `clinic-system/android-app/app/build/outputs/apk/debug/app-debug.apk`.

### Patient photo history in the new interface — 26 November 2026

Connected **My cases → Photo history** to app-private ONNX scan records. Patients can reopen the saved image with model boxes/scores and delete the scan; deletion removes the image file and index record. The native bridge validates scan IDs before deletion. TypeScript and Android APK builds succeeded. On the API 35 emulator, verified that persisted scans appeared after APK reinstall/process restart, reopened one image with caries/calculus boxes, deleted it, and confirmed the remaining scan stayed listed. No physical-phone or clinic API handoff is claimed. Next: connect real scan sharing to an explicit consent step and API-backed dentist inbox, while preserving local-only behavior until consent.

## Weekly clinic calendar - 26 November 2026

The English staff demo now includes a Monday-to-Sunday calendar with dated time slots, visit status and links to patient cases. Reception uses the same week and day picker to offer a time. Edge verified week navigation, an empty day, a closed and a booked time, case navigation, and a reception offer confirmed by the patient and reflected in the dentist calendar. Type checking, six tests and the release build passed. The next demo step is to open the staff calendar and walk through an offer from the reception view.

## Patient navigation and contact redesign - 26 November 2026

Whole photo now summarizes the detected areas. Save photo and Book a visit use compact 2:1 buttons with icons beside their labels. Edge checks at 320 and 390 px verified the layout, both actions and summary switching.

The patient result links the selected photo box to an Ask about chip and displays a short English explanation below the chips. Edge verified selection in both directions at 320 and 390 px. Type checking and six tests passed.

The patient result now offers two consistent actions for the whole photo or a selected box. **Ask AI** opens the private sample chat. **Ask a dentist** opens an editable sharing form. An AI question can be copied into that form, and the clinic receives it only after explicit submission. The patient home also accepts a question without a photo. Clinic FAQs and appointment requests have their own entry points.

Edge verified the selected area after refresh, an AI conversation without a clinic case, consent and cancellation, a photo submission, and a text-only question answered through the dentist queue. Patient pages were checked for horizontal overflow at 320 and 390 px. The release build and six tests passed. The next usability check is to have a first-time patient try both contact options on a handset without prompting.

## English mobile review and assistant demo - 26 November 2026

- The dentist finder now includes an English chat for the active box. Scripted answers explain the model score, original and adjusted coordinates, the marked region and illustrative attribution. Build and six tests passed. Edge checked box switching, edited geometry and the patient chat at 320 and 390 px.

- Added an on-result photo assistant using scripted answers from the current sample detection. The demo chat stays local to the photo check. Build and five state-transition tests passed. Edge verified the chat at 320 and 390 px, including a different answer for Area 2 across two sample modes and a cleared conversation after a new capture.

- Implemented English patient, dentist, reception and manager views in `web-demo/`. The shared synthetic finding links a patient's question to the dentist's box inspector, model score, review draft and signed reply. The scripted assistant cites case or clinic content, and the appointment flow includes reception suggestions and patient preparation.
- Build and four state-transition tests passed. Edge verified the Area 2 flow from consent through photo request, signed box revision, reception booking and confirmation after reload. Patient views hide the demo model score. The walkthrough checked responsive overflow at 320, 390 and 768 px. The attribution layer and supplemental crop are illustrative.
- **Next executable action:** Rehearse the [English walkthrough](../web-demo/README.md) with clinic staff on a phone before starting the authenticated, text-only API pilot described in the [review plan](../web-demo/AI_REVIEW_PLAN.md).

## English mobile review and assistant planning - 26 November 2026

The [next web demo plan](../web-demo/AI_REVIEW_PLAN.md) specifies patient bounding boxes, dentist evidence and attribution views, role-specific LLM assistance and a full English UI migration. This is a design milestone. The next implementation unit is the English shell and a shared finding fixture followed through a patient question, dentist review and signed reply.

## Single-clinic mobile web demo - 26 November 2026

- Implemented the mobile-first static demo in `web-demo/`. The patient, dentist, reception and manager views share browser-local synthetic cases, appointment transitions and treatment proposals. The camera, five findings and assistants use illustrative assets and script-driven behavior.
- The TypeScript and Vite release build and two state-transition tests pass. Edge at 390 px verified consent refusal, simulated send failure and retry, dentist review and extra-photo request, reception scheduling, confirmation after reload, draft visibility, signed estimates and recall. Direct booking also passed. Five main screens had no horizontal overflow at 320, 390, 768 and 1280 px.
- **Next executable action:** Open the [web demo walkthrough](../web-demo/README.md) and rehearse it with clinic staff on the target phone. Review mobile copy and workflow fit before replacing synthetic data with any production integrations.

## Single-clinic web demo planning - 26 November 2026

The [product plan](../web-demo/PRODUCT_PLAN.md) defines the proposed static patient and clinic workflows, synthetic scenarios, acceptance criteria and production rollout. This milestone is planning only. The next web-demo action, when implementation is requested, is the shared synthetic case that goes from photo review through consent to a confirmed appointment.

## Android patient app and clinic ecosystem - 25 November 2026

- Patient features include CameraX, system photo picker, local inference/overlays, local history with delete, explicit consent before sharing, retry with the same idempotency payload and a local list of successfully submitted case IDs. Two Android unit tests cover history-index deletion. The earlier grouped build was installed on Galaxy Tab A9 (SM-X110, Android 16, arm64); earlier tablet checks verified grouped inference and offline import. The final arm64 build after the header fix has not been reinstalled on hardware.
- Added headless Android 15/API 35 x86_64 emulator verification. Both groups ran with Wi-Fi disabled, the API stopped and no ADB reverse mapping: disease produced caries + calculus boxes and all 3 summaries; aesthetics produced a spacing box and both summaries. Results and limits: `reports/android/ANDROID_EMULATOR_E2E_2026-11-25.md`. This is functional evidence, not handset performance or clinical accuracy.
- In a separate connected emulator pass, an explicitly consented repository demo image went from Android to an isolated local API; the case was reviewed, a slot proposed, then Android fetched the note and confirmed the appointment. The patient follow-up response omits photos. The staff mutations for this specific pass used the API endpoints; the separate headless Edge portal smoke is recorded below. CameraX could not find an available camera in the headless AVD.
- The latest final arm64 APK is 147,976,754 bytes, SHA-256 `22a56d0207b07602f92cd45b1f1bad1bfa4d6ce5579e4b13a49a67a8d4594231`; v2 signature verification passes and the five embedded ONNX hashes match `clinic-system/android-app/models/exports.json`. Export parity remains 25 approved demo comparisons with max box difference 0.000122 pixels, which checks runtime equivalence rather than accuracy.
- Added a patient-safe follow-up API response and a patient appointment confirm/decline endpoint. `clinic-system/clinic-api/tests/test_patient_followup.py` passes 4 tests, including consented case creation → clinic review → appointment proposal → patient confirmation. Test DB and images are isolated under temporary locations; browser QA used `.venv/work/clinic-ecosystem/qa-data` only.
- The responsive dentist/reception portal production build passes. Headless Edge opened three synthetic inbox cases, submitted a dentist reply and rendered the appointment queue with no page errors; screenshot: `.venv/work/clinic-ecosystem/portal-final.png`.
- The clinic demo is unauthenticated and intended only for a trusted local network and synthetic/consented demonstration data. Do not use real patient records or expose port 8765 to the internet.
- Screened static INT8 QDQ candidates calibrated only from training partitions. Graph sizes fell 68.8-73.1%, but developer-workstation CPU latency did not improve consistently; calculus/crowding/spacing also changed detection counts on five smoke images. No INT8 candidate was promoted. Detailed evidence: `reports/android/INT8_QDQ_SCREEN_2026-11-25.md`.
- **Next executable action:** ADB currently lists no physical devices. Reconnect the Galaxy Tab A9; install the latest arm64 APK; check the tightened header, physical camera, history deletion, and the full consent → portal review → patient reply → appointment confirmation round trip over `adb reverse`. Then measure the target OnePlus Ace 5 if available. The emulator and API evidence above does not replace those hardware checks. INT8 candidates were screened and rejected; release signing and production security are later deployment work.

## Previous Android preparation notes - 25 November 2026

## Android preparation - 25 November 2026

Tablet photo import passed on caries validation image `014f6255c69d00613d65.jpg`. The USB copy matched the source SHA-256. With airplane mode enabled and Wi-Fi disabled, the app displayed one box on the annotated tooth. The screenshot box matched the desktop ONNX output within about one screen pixel and overlapped the source annotation at approximately 0.91 IoU. Screenshot is local under `.venv/work/android-device-check/`. Network settings were restored after the check.

Galaxy Tab A9 (SM-X110, Android 16, arm64) connected over USB. The local debug build completed, ADB installed it successfully, and MainActivity reached the resumed state with the app process running. APK SHA-256: `3a383378d1d8ea93178d69efb4c97fa1bc4ddb076aa5b39589b5050ca36162e7`. The next device checks are camera capture, photo import and detection overlay.

The first arm64 Android debug APK built and passed APK signature verification. It bundles the caries FP32 graph and supports CameraX capture and photo import with on-device box overlays. Desktop ONNX/PyTorch same-tensor comparisons passed on five source validation photos. ADB listed zero connected devices. See [build and install instructions](../clinic-system/android-app/README.md#first-apk). Next action is the OnePlus capture and overlay check, followed by the INT8 comparison and additional modes.

The [patient and clinic workflow](../clinic-system/android-app/PRODUCT_PLAN.md) now defines capture guidance, optional mouth framing, box-coordinate recovery, consent, clinician review and scheduling. This is a design milestone.

Android deployment reopened. Five source checkpoints were staged and hash-verified. The [Android plan](../clinic-system/android-app/README.md) defines per-model conversion, calibration, validation and on-device measurements. Next action: export the caries FP32 graph and compare its predictions with the source checkpoint.

## Cross-label model training knowledge - 24 November 2026

- Added `docs/TRAINING_PLAYBOOK.md` as the central reusable training guide: metric definitions, leakage-resistant data preparation, matched baselines, method-block experiments, image processing, Kaggle T4 x2 workflow, promotion criteria, common failure analysis, and per-label verified evidence.
- Added `docs/FINAL_METRIC_SELECTION_2026-11-24.md` with selected model/metric per label, exact cohort scope, and separate primary versus secondary headline guidance. It preserves the OCCLSAL 70.01% crowding result as small-support secondary evidence and excludes FIPDZ 72.57% from headline use because of cross-split overlap candidates.
- README links to the playbook. Its score table distinguishes source-validation metrics from phone/generalization evidence and records candidates that improved AP but failed the predeclared recall gate.
- No model training, dataset changes, validation edits, Kaggle actions, or cleanup were performed for this documentation update.
- GitHub publishing can be done after review by committing an explicit allowlist of documentation files. The worktree currently contains unrelated large/untracked data and experiment outputs; do not use `git add -A` or push the entire worktree. No push was performed in this step.

## User pause checkpoint - 24 November 2026, 05:03 UTC

- The user asked to pause and preserve the work. No further Kaggle polling or dataset acquisition is authorized until they resume.
- Last observed Kaggle state: `hngphc73/ds-spacing-auxiliary-detection` v1, smoke mode, `RUNNING` at 04:51 UTC; GPU quota was 0.84 h (refresh `2026-11-28T00:00:00Z`). No output bundle had been returned. No full training was started. Leave the kernel intact; Kaggle CLI 2.2.3 has no stop/cancel subcommand. On resume, first inspect the current exact-version status/logs/output and quota, then collect if terminal. Keep the 20-minute cadence if still running.
- Research and dataset decision are saved in `docs/reports/alignment/SPACING_DATA_ACQUISITION_DECISION_2026-11-24.md`. No new images were downloaded. MetaDent index audit is resumable: `src/scripts/audit_metadent_dataset_index.py` saved 94 of 607 metadata pages under `.venv/work/metadent_index_audit/parts/`; six requests failed in the first 100 pages, and no summary was emitted. Rerunning the script skips saved pages and retries missing pages. The temporary file containing expiring signed URLs was deleted.
- Best spacing scores remain: fixed primary validation best candidate 62.29% mAP50 / 24.75% mAP50-95 (16.70 context-crop); official reference 60.68% / 24.29%, because the candidate missed the recall promotion gate. Do not change either fixed evaluation view.
- Resume sequence: (1) inspect/collect 16.74 v1, (2) wait for at least 10 GPU-hours before any paired full run, (3) only after resolving 16.74 decide whether the audited MetaDent clinical-image subset and Dual-Teacher adaptation merit implementation. Source tests remain unopened; no validation images are used for pseudo-labeling, data filtering, or calibration.

## Workspace cleanup audit - 24 November 2026

- Scanned the current workspace without deleting files. Approximate folder sizes: `data` 28.29 GB, `.venv` 16.56 GB, `.git` 5.92 GB, root `spacing_nwd` 2.03 GB, `docs` 0.19 GB, and `notebooks` 0.14 GB.
- Safe checkpoint cleanup helper now also scans the root `spacing_nwd` downloaded scratch output. Dry-run selects 108 untracked `epochNN.pt` checkpoint files totaling 10.08 GB across `data/runs`, `.venv/work/kaggle`, and root `spacing_nwd`. It excludes `best.pt`, `last.pt`, `resume.pt`, tracked files, datasets, notebooks and reports. To preview, run `& .\src\scripts\cleanup_large_checkpoints.ps1`; to apply, run with `-Apply`, inspect the printed targets, then type `DELETE-108` at the confirmation prompt.
- Git LFS status has no pending LFS objects to push. `git lfs prune --dry-run --verify-remote` reports 85 cache objects (1.8 GB) eligible for removal and 74 local objects verified with the remote. This only prunes local LFS cache, not worktree files. The actual command is `git lfs prune --verify-remote`.
- Retain all `data/raw`, `data/processed`, `data/manifests`, `data/pilot`, Kaggle staging archives, final checkpoints, reports and local source notebooks. The root `runs` tree is only about 22 MB and `spacing_locked` about 0.5 MB, so they are not part of this cleanup recommendation.
- No cleanup has been applied. Recommended order: run the checkpoint preview and apply only after reviewing the list; then run the LFS prune if the user wants the additional cache space.

## Spacing improvement cycle update - 24 November 2026

- Collected and verified notebook 16.73 (`hngphc73/ds-spacing-negative-filter-ablation`, v1). Filtering 2,265 train images with malposition boxes but no spacing boxes raised precision, but reduced recall and both AP measures on both unchanged project views. It is not promoted. Report: `docs/reports/alignment/SPACING_NEGATIVE_FILTER_ABLATION_RESULTS_2026-11-24.md`; comparison and both checkpoints are archived under `data/runs/spacing_negative_filter_ablation_20261123/`.
- Across completed 16.67/16.72/16.70/16.73 arms, the only train-data change that increased both AP metrics on both views was the 16.70 GHQWDO context-crop add-on (+1.61 pp primary AP50, +0.46 pp AP50-95; recall -1.86 pp). It narrowly fails the predeclared recall gate, so official model stays the matched project-only YOLO26s + CIoU-NWD reference.
- Notebook 16.74 now implements the auxiliary-class experiment and was pushed as `hngphc73/ds-spacing-auxiliary-detection` v1 in smoke mode. This is one Kaggle kernel using both T4s (one arm per GPU), limited to 600 deterministic train rows and three epochs per arm; it is an implementation smoke only, not a model result. At submission, Kaggle CLI reported 1.19 GPU hours remaining, so no full run was started. Check its terminal state on the 20-minute cadence; if smoke passes, wait until there is enough quota for both full workers, then submit the full version.
- Verified 04:28 UTC: 16.74 v1 is `QUEUED`; GPU quota remains 1.19 h, confirming no GPU time has been consumed yet. No duplicate kernel was pushed. Next poll is due 20 minutes after this check.
- Verified 04:31 UTC: the same smoke v1 is now `RUNNING`; quota moved to 1.16 h, so Kaggle has allocated compute. Do not poll again before the 20-minute interval. A full paired run needs about 8.4 GPU-hours by the measured 16.73 worker histories; require at least 10 GPU-hours including setup/evaluation margin.
- Verified 04:51 UTC: smoke v1 is still `RUNNING`; quota is 0.84 GPU h. Kaggle exposes no output bundle while the kernel is active, and no local output artifact was returned. Leave it running; next poll is due 05:11 UTC. No full training can start with the remaining quota.
- New reproducible files: `notebooks/alignment/16_74_spacing_auxiliary_detection.ipynb`, `src/scripts/create_spacing_auxiliary_detection_notebook.py`, and `docs/reports/alignment/SPACING_AUXILIARY_DETECTION_ABLATION_PLAN_2026-11-24.md`. Every code cell has preceding English explanation, the notebook is ASCII-clean for Kaggle CLI on Windows, all ten code cells compile, and its fixed-cohort class-0 evaluator is pinned. Never tune or edit validation labels/membership. Source test remains unopened.
- Exact staged source and queue/quota snapshot: `docs/reports/alignment/SPACING_AUXILIARY_DETECTION_PREFLIGHT_2026-11-24.json`.
- Fresh dataset decision: direct-label candidates already audited do not justify another add-on run; `teeth_gap_v1`, DentalMate v3, OCCLSAL v3 and GHQWDO v2 are not promoted. MetaDent is a 60,669-image CC BY-NC 4.0 image-only resource without target boxes, so its 4.8 GB download is deferred pending a successful 16.74 smoke and a justified teacher-student protocol. Exact-label 2026 paper data remains request-only; the unsent draft is `docs/reports/alignment/PAPER_DATA_ACCESS_REQUEST_DRAFT_NEBIAJ_2026-11-24.md`. See `docs/reports/alignment/SPACING_DATA_ACQUISITION_DECISION_2026-11-24.md`.
- If a post-16.74 branch is needed, literature screening favors an adapted Dual Teacher method (multi-scale + entropy-guided views and uncertainty-weighted pseudo-label fusion) over another direct-label source merge; no data have been acquired or pseudo-labeled for that branch.

## Spacing train-only empty-label triage - 24 November 2026

- Created and ran `src/scripts/generate_spacing_empty_train_review.py`. It samples 24 group-distinct train images with no spacing box but a malposition box, plus 24 group-distinct images empty for both project targets. It reads source train members only, verifies the frozen manifest SHA and all 15,034 train image bytes, and checks the selected source label counts against the normalized manifest. No validation/test images were opened; no labels or source files changed.
- The train manifest contains 10,251/15,034 spacing-empty images (68.2%), including 2,266 with malposition boxes; 7,985 are empty for both project targets. The fixed 477-image validation remains 150 positive images / 215 spacing boxes.
- The contact sheets show a heterogeneous sample, including images where a spacing-like gap may be visible despite no spacing annotation. This is a triage signal only, not an omission-rate estimate or authorization to relabel. Evidence and images: `docs/reports/alignment/SPACING_TRAIN_EMPTY_LABEL_TRIAGE_2026-11-24.md` and its `spacing_train_empty_review_20261124/` figures.
- The current ZIP container SHA differs from an older note; all manifest train image bytes match the current archive. The archive has five exact-duplicate image groups; sampling remained group-distinct.
- This audit did not change source data or labels. Follow-up status: 16.67 raw add-on and 16.72 screened add-on both completed; 16.70 context crop and 16.73 negative-filter are now running in the two Kaggle sessions. Their validation cohorts remain fixed. Next status poll is due at 03:39 UTC.

## Workspace size audit - 23 November 2026

- Before cleanup, the repository occupied about 60 GB across `data` (33.34 GB), `.venv` (14.63 GB), and `.git` (11.03 GB). The `.git` size included 10.52 GiB of local Git LFS cache.
- Ran `git lfs prune` and `git gc` after confirming `main` exactly matched `origin/main` and Git reported no pending commits or LFS objects to push. Prune removed 144 unreferenced local LFS cache objects; it retained 141 objects needed by current refs/index/worktree. After cleanup, `.git` is about 4.21 GB (Git LFS cache 3.76 GiB; packed Git objects 460 MiB). No project/worktree files, datasets, notebooks, or checkpoints were deleted.
- There is nothing to push from the current commit: `HEAD` and `origin/main` are both `7ef9536458181d42d53a99f2bfd9ce2f716f742`. The worktree has 440 changed/untracked entries, so these were not committed or pushed as an unreviewed batch.
- `data/raw` (17.80 GB), `data/processed` (1.65 GB), `data/pilot` (2.47 GB), manifests, notebooks and reports are being retained. 118 intermediate epoch checkpoints in `data/runs` occupy 6.62 GB; 50 are Git-tracked and must not be removed. The safe cleanup helper skips tracked files and selects only untracked `epochNN.pt` files, including downloaded Kaggle-output copies: expected reclaimable total about 8.98 GB. Generated upload ZIPs in `.venv/work/kaggle/staging` add an optional 1.98 GB; these are not selected unless explicitly requested and can be rebuilt from retained data/notebooks.
- Helper: `src/scripts/cleanup_large_checkpoints.ps1`. Preview with `& .\src\scripts\cleanup_large_checkpoints.ps1`; apply after reviewing the exact file list with `& .\src\scripts\cleanup_large_checkpoints.ps1 -Apply`. Add `-DeleteStagingArchives` only if the staged ZIPs are no longer needed. No Kaggle kernel, source data, best/last/resume checkpoint, or tracked artifact is modified by the helper.

## Git and local cache cleanup - 24 November 2026

- Published the reviewed seven-file documentation/notebook change as commit `04b9254` on `origin/main`; unrelated data and generated outputs were not included.
- The local LFS cache had 216 objects (5.25 GB). Seventy-four old checkpoint objects referenced by history but missing remotely totaled about 1.49 GB; they were uploaded to Git LFS. `git lfs prune --verify-remote` then verified remote copies and removed 76 eligible cache objects (about 1.6 GB).
- Current `.git` size is 4.24 GB: `.git/lfs/objects` 3.76 GB and ordinary Git objects 0.48 GB. The remaining LFS cache is retained by Git LFS for current/recent refs and the worktree. No datasets, notebooks, reports, or checkpoint files in the worktree were deleted.
- Main is synchronized with origin. Thousands of untracked local artifacts remain outside `.git`; they were deliberately not bulk-added or deleted in this Git cleanup.
## Kaggle run check - 23 November 2026, 20:13 UTC

- Kernels `hngphc73/ds-spacing-train-add-on-ablation` (16.67 v2) and `hngphc73/ds-spacing-screened-add-on-ablation` (16.72 v1) remain `RUNNING` after about 140 minutes. Both log endpoints remain empty; neither kernel exposes completion output and no error is visible.
- `hngphc73` quota decreased from 15.92 to 15.26 GPU hours during this 20-minute interval, confirming continued GPU use by both sessions. No metrics or checkpoints are available yet. No duplicate was pushed or restarted.
- Notebook 16.72 local syntax preflight passed for all 9 code cells; its GPU/input metadata still targets T4 x2, the pinned v1 datasets, and anatomy-transfer kernel v2.
- Next poll no earlier than 20:33 UTC. On completion, collect logs/output and validate both fixed cohorts (477 primary, 473 sensitivity) before interpreting the data-addition effect.

## Active spacing improvement work - 23 November 2026

### Owner download recheck - 23 November

- `C:\Users\huynh\Downloads\dentalmate-dataset.v3i.yolov8.zip` is byte-identical to the already archived DentalMate v3 source (`data/raw/alignment_external/dentalmate_v3/original.zip`; SHA-256 `f43277174a60be6b8bc578c6c5d31a09fe4860997f62b529f6cd7bc2063f8344`). Do not create another copy or re-run its audit: notebook 16.68 already found only 9 `spaced-teeth` boxes on 8 train images and none in source validation.
- The supplied path `C:\Users\huynh\Downloads\ghqwdo-glvhdvh.v2i.yolov8.zip` was not present under that exact name during the check. The previously archived GHQWDO v2 source (`data/raw/alignment_external/ghqwdo_glvhdvh_v2/original.zip`; SHA-256 `5f4d9a6c974b6a43521119b1edd6f3c17cf67c24aa62e1eebb6c5b0b9b95521a`) is already audited in 16.69 and its screened train-only derivative feeds staged notebook 16.70. No replacement or duplicate archive was added.
- A recursive Downloads search also found no differently named GHQWDO archive. The previously flagged Okashas Roboflow v2 is **the same project** (`okasha/dental-ktzqf`) as the already archived `Dental.v1-dataset-version-2.yolov8.zip`; the local archive's `data.yaml` identifies project version 1 and the same 11 classes, including `gap_or_spacing` and `malposition_present`. Its older archive audit counted 15,034 train views and 477 validation views. Version 2 may contain revisions, but exact per-image overlap cannot be claimed without its export; it is not an independent source and does not justify a duplicate download/training run now. Do not download unless a specific v2 change becomes useful to test. See the updated source note in `reports/alignment/FRONTAL_DATASET_RESEARCH_2026-11-18.md`.

### New data-source decision - DentalMate v3

- The executed train/validation-only audit is saved in `notebooks/alignment/16_68_dentalmate_v3_train_valid_audit.ipynb`; report: [DentalMate v3 audit](reports/alignment/DENTALMATE_V3_TRAIN_VALID_AUDIT_2026-11-23.md).
- Archive SHA-256: `f43277174a60be6b8bc578c6c5d31a09fe4860997f62b529f6cd7bc2063f8344`. Train/validation have 2,427/699 images, with 1,074/317 boxes overall. The `spaced-teeth` class has 9 boxes on 8 train images and no validation positives. No malformed rows, missing pairs, or exact train-validation duplicates were found.
- Reject this dataset for spacing experiments: class support is too small, its validation cannot score the target, and label equivalence to `gap_or_spacing` is unverified. Test payload was not opened.

### Next data intervention

- After the two active runs release the GPUs, the next planned paired experiment is notebook 16.70: add 536 train-only, deduplicated context crops / 662 boxes from GHQWDO to the project train arm, using the best verified YOLO26s + CIoU-NWD / common tooth-anatomy initialization. Local smoke and duplicate review passed; source validation/test are excluded. The locked 477/473 project views remain unchanged. This tests context/data compatibility, not a paper benchmark score.

### Kaggle state (latest check: 20:13 UTC; 16.67 v2 and 16.72 v1 are running)

- `hngphc73/ds-spacing-train-add-on-ablation`: version 1 was `CANCEL_ACKNOWLEDGED` at 15:42 UTC. Validated version 2 was re-pushed at 15:48 UTC and remained `QUEUED` at the 17:11 UTC poll. No execution log or metrics exist yet. Keep version 2 in place; do not push a duplicate.
- `hngphc73/ds-spacing-full-camera-ready-eval-20261123` version 1 is `COMPLETE`. Verified output is saved under `data/runs/spacing_camera_ready_eval_20261123/`; both checkpoint hashes and the frozen cohort hashes match. On the same 477-image primary validation, CIoU-NWD is 60.68% mAP50 / 24.29% mAP50-95; its 167-image post-hoc camera-ready subgroup is 63.04% / 24.92%. The subgroup is descriptive only and does not replace the primary result. Full report: `reports/alignment/SPACING_CAMERA_READY_COHORT_2026-11-23.md`.
- A fresh CLI pull of the queued 16.67 kernel confirms its remote 19-cell code exactly matches the staged version 2 sources and its metadata requests GPU with the two expected datasets and IOP transfer kernel. The output endpoint returned no log/JSON artifacts while the kernel remains `QUEUED`; do not replace or duplicate the submission.
- Uploaded the hash-verified 93-image/165-box screened train-only candidate as public Kaggle dataset `hngphc73/spacing-addon-screened-93-v1` v1. `kaggle datasets files` confirms the package files are present; no source validation/test items are in the dataset. The first relative-path upload attempt failed before creating the dataset; retry with the resolved absolute path succeeded. The dataset has since moved to [trihuynhviprovcl](https://www.kaggle.com/datasets/trihuynhviprovcl/spacing-addon-screened-93-v1).
- Created and pushed the distinct screened-data comparison as `hngphc73/ds-spacing-screened-add-on-ablation` v1 (T4 x2, project data + screened add-on v1 + IOP initialization source). Remote code was pulled back and its 19 cell sources match the staged notebook. It is also `QUEUED`; no logs or metrics yet. Kaggle quota reports 20.38 GPU hours remaining. Both queued kernels are distinct experiments; do not push duplicate versions while they wait.
- At the 20:13 UTC check, both 16.67 v2 and 16.72 v1 were `RUNNING` after about 140 minutes; logs remained empty and quota was 15.26 GPU hours. No duplicate kernels were started. Next poll no earlier than 20:33 UTC (20-minute cadence); collect checkpoint hashes, per-arm histories, worker logs and comparison JSON only.
- Prepared, but did not send, a research data-access email draft to the corresponding author of the 2026 standardized intraoral malocclusion paper. The paper reports separate diastema/spacing labels and allows data requests; any received data must be screened for permitted use, source patient splits, overlap with our fixed validation, and annotation compatibility before training. Draft: `reports/alignment/PAPER_DATA_ACCESS_REQUEST_DRAFT_NEBIAJ_2026-11-24.md`.
- `hngphc73/ds-spacing-sliced-training-20261122`: `CANCEL_ACKNOWLEDGED` at 15:42 UTC. This duplicates the already collected sliced-training comparison in `data/runs/spacing_sliced_training_v1/spacing_tile_results/summary.json`. The earlier completed experiment scored 52.82/22.33 mAP50/mAP50-95 for the full-frame control and 53.24/21.61, 53.97/23.00, 54.18/22.97 for the sliced model under full-frame, tiled and hybrid inference; it missed its promotion gate.
- At 15:42 UTC the previous version and redundant sliced-training kernel both returned `CANCEL_ACKNOWLEDGED`. Version 2 was re-pushed after confirming the staged notebook and pinned inputs; it remained `QUEUED` at the 17:11 UTC check. The redundant sliced-training kernel was not restarted. `kaggle kernels --help` exposes no cancel/stop command; deleting a kernel would delete its artifact rather than safely cancel a session.
- Last measured `hngphc73` quota was 20.42 GPU hours at 15:01 UTC (30-hour total; refresh 28 November); quota was not re-queried in this status-only poll. The queued sliced-training kernel is a redundant repeat of a collected run; the 16.67 add-on ablation remains substantive. No metrics are available yet.
- 16.70 hardware preflight: its metadata `machine_shape: NvidiaTeslaT4` is the Kaggle identifier for **GPU T4 x2**, so worker devices 0 and 1 match the allocated hardware. No metadata correction is needed; see the [official Kaggle CLI accelerator documentation](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels_metadata.md).
- 16.67 is the substantive queued data-addition ablation. It excludes source-test data and keeps project validation fixed. No execution metrics are available yet; preserve the queued version and wait for the next scheduled status poll.

### Additional spacing source screen - 23 November

- A targeted search found no new, immediately usable public 2D spacing dataset. The 2026 YOLOv11 study distinguishes frontal midline diastema from occlusal spacing (reported AP50 97.9% and 91.0% on its own held-out set); these are protocol references, not transferable scores for our merged `gap_or_spacing` label.
- Executed local notebook 16.71 to stage the next train-only data-quality candidates from the existing `teeth_gap` source: screened 93 images/165 boxes and screened-plus-strict-deduplicated 60 images/104 boxes. Both packages verify image/label hashes, include attribution and Kaggle metadata, and omit the source validation/test. They retain uncertain manual-review labels and are not clinically adjudicated. Staged under `.venv/work/kaggle/spacing_addon_screened_candidates/`; neither uploaded nor trained. Wait for 16.67's fixed-validation result before selecting one for follow-up. Notebook: `notebooks/alignment/16_71_spacing_train_addon_quality_filter.ipynb`.
- MouthCare's 480-image/80-patient sample is gated for evaluation only and explicitly prohibits training/published research without a separate license; it also has segmentation labels, not spacing boxes. The Tsinghua orthodontic dataset includes a dental-spacing cohort but consists of 3D models, requires access approval/DUA and is not direct 2D phone-photo training data. Neither source was downloaded or added. Details and primary links: `reports/alignment/SPACING_NEXT_METHOD_PLAN_2026-11-23.md`.

### Spacing method results and next step

- Research check, 16:23 UTC: reviewed the 12 Oct 2026 DinoDental paper and official code. It provides a current DINOv3 + ViTDet/LoRA method for intraoral detection; its released DentalAI ViT-S/16 config uses 1333×800, batch 4, 12 epochs, but neither benchmark dataset provides spacing-specific results. Meta lists DINOv3 ViT-S at 21M parameters and requires following its weight-access procedure. The stack is OpenMMLab (Python 3.11, PyTorch 2.5/CUDA 11.8, MMCV/MMDetection); T4 x2 training feasibility remains unverified. Keep it as a gated architecture candidate; no run was launched. See `SPACING_NEXT_METHOD_PLAN_2026-11-23.md`.
- IOP-Compass is **not a new candidate**: it was already mirrored, audited, deduplicated against the frozen validation, and used for a matched tooth-mask pretraining transfer. The source split was exposed during exploratory work; never report its source holdout metrics. See [mirror/split audit](reports/alignment/IOP_COMPASS_MIRROR_AUDIT_2026-11-23.md), [overlap audit](reports/alignment/IOP_PROJECT_VALIDATION_OVERLAP_AUDIT_2026-11-23.md), and [transfer results](reports/alignment/IOP_ANATOMY_TRANSFER_RESULTS_2026-11-23.md).
- IOP anatomy transfer raised AP50 by 4.45 pp but AP50-95 only 0.02 pp and reduced recall by 2.79 pp; it was not promoted.
- The subsequent CIoU-NWD comparison passed the paired screening gate: on the reused 477-image validation, AP50/AP50-95 rose from 57.09/22.42 to 60.68/24.29 and recall from 53.02% to 59.53%. Sensitivity cohort gains were +3.52/+1.83 pp. Both checkpoint hashes were verified against the comparison manifest; this remains the strongest current method result. See [results](reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md).
- Use the existing [next-method plan](reports/alignment/SPACING_NEXT_METHOD_PLAN_2026-11-23.md) and [annotation-noise follow-up](reports/alignment/SPACING_NOISY_LABEL_FOLLOWUP_NOTE_2026-11-23.md). Collect 16.67 before scheduling a filtered-data or method repeat. DentalMate v3 has now been downloaded to `data/raw/alignment_external/dentalmate_v3/original.zip` and audited in executed notebook 16.68. It is rejected for spacing training: 9 target boxes across 8 train images and 0 target boxes in validation. See [audit report](reports/alignment/DENTALMATE_V3_TRAIN_VALID_AUDIT_2026-11-23.md); source test payload was not opened.

### New AI WideTech source audit - GHQWDO v2

- The owner downloaded the Roboflow [AI WideTech Dental Disease v2](https://universe.roboflow.com/ai-widetech-kpxhm/ghqwdo-glvhdvh/dataset/2) export. It is archived at `data/raw/alignment_external/ghqwdo_glvhdvh_v2/original.zip`; SHA-256 `5f4d9a6c974b6a43521119b1edd6f3c17cf67c24aa62e1eebb6c5b0b9b95521a`. Executed notebook 16.69 and [audit report](reports/alignment/GHQWDO_V2_DIASTEMA_TRAIN_VALID_AUDIT_2026-11-23.md) record train/validation-only findings. The source has 588 positive train images and 13 positive source-validation images. After content deduplication and overlap/conflict exclusions, 572 positive train images remain as an unapproved candidate. Visual review shows many collages, screenshots, mixed views and inconsistent box scope; **do not train on this export as-is**. No exact or pHash≤8 matches were found against the fixed project validation in screened positive images. Source test was not opened.
- The owner also downloaded DentalMate v3, but its archive hash matches the existing immutable copy; no second copy was added. It remains rejected for sparse spacing support.
- A train-only candidate package was published as [Kaggle dataset version 1](https://www.kaggle.com/datasets/trihuynhviprovcl/ghqwdo-v2-diastema-train-only). Notebook 16.70 is staged locally for a scale-preserving context-crop ablation; exact plan and promotion rule: [context-crop plan](reports/alignment/SPACING_CONTEXT_CROP_ABLATION_PLAN_2026-11-23.md). The crop smoke produced 559 images / 690 boxes from 572 candidates / 917 boxes; 13 crops were excluded because another target would be partially visible, and 184 boxes on pre-dedup crops fall fully outside the selected crop. After crop-level deduplication, 180 out-of-crop boxes remain among retained source annotations. Validation is unchanged. A notebook review corrected stale text claiming 4x external repetition: an extended crop-level duplicate audit found 7 visually confirmed mirror-invariant pHash pairs at distance 0 or 2 plus 16 additional confirmed same-photo pairs from 31 pHash-distance 3-8 candidates, reviewed with SIFT and aligned-pixel evidence; the deterministic lexicographic rule removes 23 copies (32 source-box and 28 crop-box instances), so the Kaggle arm now adds 536 crops / 662 boxes. Notebook output now includes an overlay gallery of the reviewed pairs. The revised notebook crop/dedup cell passed a local smoke against the exact staged crops and verified 559->536 retained images, 662 labels, 23 exclusions, relative manifest paths and one matching label per image. Receipt: `reports/alignment/SPACING_CONTEXT_CROP_REVISED_LOCAL_SMOKE_2026-11-23.json`; detailed pair decisions and contact sheets: `reports/alignment/GHQWDO_CONTEXT_CROP_DUPLICATE_AUDIT_2026-11-23.md`. The notebook records both pre-dedup and final out-of-crop counts. Visual review also shows this crop narrows the field of view but does not remove every split-view/letterbox artifact, now stated explicitly in the notebook and plan. The execution cell now uses unbuffered worker logs, epoch heartbeats, a 15-minute no-progress watchdog, and a 6.25-hour paired-run cap; all notebook code cells compile. Both pinned archive hashes match local files, and the Kaggle staging metadata resolves the intended v1 inputs. Updated notebook SHA-256 is recorded in the revised smoke receipt. Notebook has not been pushed or run while the existing paired kernels are queued.
- A direct visual recheck of generated crop files confirms some crops still contain more than one original panel; context cropping reduces the field of view but does not curate the source layout. Keep the 16.70 result as a measured ablation, with no assumed gain.
- A layout-level review of all 559 pre-dedup crop thumbnails (12 contact sheets saved under `.venv/work/audit_ghqwdo/context_crop_visual_audit/`) confirms the candidate contains a mixture of usable single-view positives and many collages, screenshots/watermarks, near-identical case variants, missing-tooth/fracture imagery, and boxes with uncertain target semantics. This is not clinical relabeling; no examples or validation cases were changed. Treat GHQWDO as weak auxiliary data, not a clean substitute for the project source.
- The higher-quality 2026 YOLOv11 paper reports strong diastema/spacing results on 5,854 standardized photos, but its authors state that data are not public and may be shared upon reasonable request; see the [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12839579/). This is a possible data-access request, not an immediately reproducible source.
- New adjacent-method lead: Hatoum et al. (online 2026) describe YOLOv8-Pose tooth detection plus mesial/distal landmarks for maxillary crowding/spacing measurement; 90% were within 2 mm of manual TSALD, with correlation >0.92. Data are author-request only, and the preprint's development-set total (831) differs by one from its 740+92 split. A draft request is at `reports/alignment/PAPER_DATA_ACCESS_REQUEST_DRAFT_HATOUM_2026-11-23.md`; it has not been sent. Treat TSALD agreement as a separate metric family from detector mAP. See the [PubMed record](https://pubmed.ncbi.nlm.nih.gov/41483405/) and [preprint](https://doi.org/10.21203/rs.3.rs-6898322/v1).
### Data and method research

- DentalMate v3 (Roboflow): [download page](https://universe.roboflow.com/dentalmate6v/dentalmate-dataset/dataset/3). The archive is present and audited; reject for spacing due to 9 train boxes and zero validation positives (see the report above).
- IOP-Compass: 5,000 standardized intraoral photos from 1,000 patients with expert-verified FDI tooth-instance masks. It has no direct spacing/diastema boxes; its anatomy-transfer experiment is complete and not promoted. The source validation/test partitions are not usable for this project after exploratory exposure.
- Nebiaj et al. (2026) report YOLOv11 AP50 97.9% for diastema and 91.0% for spacing, but their study dataset is not publicly released and the annotation rules differ. Treat it as a label-protocol reference, not a project target. [Paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12839579/).
- DentalMate v3 is no longer an unaudited candidate; its train/validation audit is complete and it is rejected as a spacing training source. IOP-derived anatomy results and limitations are recorded in the linked reports above.

## Historical status - 9 November 2026

## Public GitHub handoff preparation - 18 November 2026

The owner requested a repository handoff to `https://github.com/Cheesenoice/oral-disease.git`. The publication set contains source, notebooks, research reports, and `data/runs/` metrics/visuals/checkpoints. Raw and processed datasets, manifests, pilot captures, Kaggle credentials, local-only phone notebooks/reports, and the authored progress-report DOCX are excluded. Checkpoints are Git LFS objects (154 pointers; 140 unique objects, 3.76 GiB locally). The new agent guide is `docs/AGENT_HANDOFF.md`. Commit `ba9892025e30025f4a48e3c7869d41cb853e2b8d` was pushed to `main`; GitHub reported all 140 LFS objects uploaded (4.0 GB), the remote ref matches local `HEAD`, and `git lfs fsck --objects` passes. Next action for the research branch remains checking the live state and collecting the 16.21 GigiKita baseline before planning a follow-up experiment.

## Current focused crowding baseline - 18 November 2026

Selected GigiKita v1 alone; cross-source annotation disagreements make a merged set indefensible. Built a one-class crowding train/validation derivative with duplicate groups isolated, five conflicting groups quarantined, and source test untouched. Integrity: 6,873 images (5,516 train / 1,357 validation), 0 group overlap, 0 malformed boxes, 0 missing image-label pairs. Source labels are not clinically adjudicated and no patient IDs exist, so results are source-label/model-selection evidence only. The train/validation-only dataset is public on Kaggle; notebook 16.21 kernel v4 is RUNNING on T4 x2: [notebook](../notebooks/alignment/16_21_gigikita_crowding_yolo11s_baseline.ipynb), [decision/data record](reports/alignment/GIGIKITA_CROWDING_BASELINE_2026-11-18.md). v1 stopped before training on `StopIteration` while resolving the attached dataset; v4 searches all of `/kaggle/input`. The updated integrity cell is not yet confirmed passed. No model metrics yet. Next: verify the data cell, then collect checkpoint/logs and validation results.

## Crowd/spacing public-data research - 18 November

The owner requested a higher-scoring, cleaner crowding/spacing direction. Primary-source review found no verified public intraoral-photo dataset with exact clinical crowding/spacing labels, clean reviewed annotations, reusable rights and a reproducible 70-80+ result. Exact high-score papers are not public-data reproductions: Nebiaj et al. report crowding AP50 90.1% / diastema 97.9% but their 5,854 images are unavailable; DCC-Net reports 72-74% accuracy and about 70% F1 using private scan-grounded photographs. Hertig et al. report crowding ICC 0.90 / MAD 0.36 mm and publish code/models, but not the 125-person source cohort.

The closest licensed exact-label source already in the project is OCCLSAL: 70.01% overall mAP50, but only 57.0% source-crowding AP50 on 36 occlusal validation boxes and 83.0% diastema AP50 on six boxes. OMNI is cleaner and larger but its labels are not the project's target, reported overall mAP50 is 66.39%, and its repository does not state image redistribution rights. IO150K contains tooth masks rather than crowding-grade labels and its data-use license remains unverified. No new data or training run was started; test remains unopened. Evidence and exact source links: `docs/reports/alignment/PUBLIC_CROWDING_DATA_RESEARCH_2026-11-18.md`. Next executable action: strengthen the licensed OCCLSAL annotation/group audit and validation support before deciding whether another controlled model comparison is meaningful; do not chase a score by filtering hard validation cases.

## Teammate repository audit - 9 November

The owner requested a review of `C:/Users/huynh/Desktop/oral-disease-ai` before eventual integration. The bounded audit is complete: [team review](reports/team_review_2026-11-09/TEAM_REVIEW.md). It covers training, saved results, public source imagery, ONNX inference and app integration risks. Six v1 prediction sets were recomputed (371 rows each, zero gingivitis support); mixed ResNet50 aggregate metrics agree with its plotted confusion matrix but cannot be independently evaluated without the actual manifest/predictions. The checked-in mixed notebook omits training and contains a confirmed YOLO source-label mapping mismatch. Whether that reconstruction produced the deployed model remains unresolved. Public samples also demonstrate exact cross-source duplicates and capture/augmentation differences from ordinary phone inputs.

On 11 November, the teammate's mixed ResNet50 INT8 ONNX model was run locally on four user-supplied phone photographs. Top-1 scores ranged from 18.04% to 18.43%, all below the app's 50% low-confidence threshold. No clinical labels or accuracy claims were inferred. The shareable report is `docs/reports/team_review_2026-11-09/PHONE_IMAGE_MODEL_TRIAL_2026-11-11.md`; image hashes remain in ignored local work evidence.

Both registered ONNX artifacts executed locally on synthetic inputs. Mobile lint passed; TypeScript failed on the global CSS import declaration. The audit did not verify an on-device build or remote deployment, modify teammate source, merge data, train models, access our held-out test, upload data or process private captures. Review receipts and public-source examples are saved alongside the report. Next executable action: recover the exact mixed Kaggle execution, source versions, manifest/group assignments and per-image predictions, then reconcile mappings and splits before deciding on corrective training or selective app integration. Existing research split locks and mobile deferral remain unchanged by this review.

## Limited local capture testing resumed - 9 November

The owner explicitly requested local testing of two personal phone captures, authorizing this bounded resumption after the supervisor-report pause. Notebook 12.2 was re-executed successfully on both captures with both existing caries models, then an executed section 9 added a clearly separated manual-mouth-framing sensitivity check. Eight real model/image results are retained across the primary full-image and supplemental manual-ROI conditions. All private images, observations and reports stay under ignored `data/pilot/phone_feasibility/`; the notebook remains local_only and excluded from code publication. Do not copy private case images/results into the public supervisor report.

See the private local `data/pilot/phone_feasibility/FINDINGS_2026-11-09.md` for observations and limits. No clinical accuracy, sensitivity or specificity was computed. This is one owner's two captures, without independent clinical annotations. Copies were hash-verified; original Downloads files preserved. No training, cloud submission, mobile implementation or held-out test access occurred. Next action: discuss the observed capture/domain limits and mouth-framing/visibility requirements with the owner before any new implementation or training. Older awaiting-capture and pause entries below are historical.

## Technical presentation chapter added - 23 October

Added `report/06_TECHNICAL_WALKTHROUGH.md`: 24 numbered sections explaining data/splits, annotation geometry, local/context crops, source resolution, augmentation, normalization, scratch CNN, manual ResNet, fusion, ordinal supervision, imbalance objectives, DINO token readouts and partial adaptation. Eleven technical figures are generated by `report/script/build_technical_report.py`; selected train/validation image hashes are checked and `report/technical_demo_evidence.json` records provenance. Existing caries weights were hash-verified and freshly executed on one locked validation image per model. DINO examples are explicitly archived full-v8 predictions/feature diagnostics, not fresh inference; the missing adapted checkpoint is disclosed. All local chapter links and figure outputs were checked, and the figure contact sheet was visually inspected. No training, uploads, test-image access, private captures or mobile work occurred. Development remains paused for supervisor review.

## Development paused for supervisor reporting - 23 October

The user explicitly paused development and requested an English Markdown supervisor report. Created `report/` as the user-requested exception to the earlier four-folder layout. `report/README.md` links five numbered chapters covering data/protocol, research decisions, measured results/limitations, all 21 canonical notebooks and supervisor discussion. Six data-driven figures are available as PNG and SVG in `report/figure/`; `report/script/build_report.py` regenerates the Markdown and figures from collected evidence and records input hashes in `report/evidence_manifest.json`. The script completed and all local report links were verified; figures were visually inspected. No models were trained, no cloud execution started, no dataset/test images or private captures opened, and no personal data was copied into the report.

Next action: review the supervisor report with the owner/supervisor. Resume experiments or capture processing only when the user resumes that work. Prior capture readiness remains pending; the historical execution records below are preserved.

## Evidence synthesis and local phone feasibility - 22 October

Notebooks 12.1 and 12.2 are implemented and executed locally. 12.1 consolidates 17 ROI comparison rows (including the repeated CLS control, explicitly identified) and eight existing caries detector audit rows, with figures, presentation narrative, evidence gaps and source hashes under `docs/reports/synthesis/`. 12.2 loaded both existing caries weights, verified hashes against the 10.2 audit and processed three locked validation images per model. This is a six-row source-validation plumbing smoke, not a phone-domain result. Both notebooks have eight executed code cells and no error outputs.

Real captures are pending: `data/pilot/phone_feasibility/images/` is empty; readiness is AWAITING_PHONE_PHOTOS. Photo inputs/results and reviews remain local under ignored data/pilot. The capture notebook is excluded from code packages by reserved filename and local-only metadata; two focused regression tests pass. See `docs/PHONE_PHOTO_FEASIBILITY.md`. Next action: owner supplies 15-30 ordinary captures locally and confirms permission; agent fills capture metadata, reruns 12.2 and reports qualitative feasibility. Clinical annotation review remains pending. No new training, Kaggle upload, test evaluation or mobile work occurred. The old proposed notebook 12 finalist repeats remains deferred; numbering now follows this user-authorized stage.

## DINOv3 full results collected - 22 October

Both exact full v8 runs are COMPLETE and collected: 11.1 script 361137081 (783.2 seconds), 11.2 script 361136686 (2054.6 seconds). Every arm has 1,920 locked validation predictions; IDs, labels, confusion matrices and metrics verified. 11.1 CLS accuracy/macro-F1: 67.97%/47.83%; CLS+patch: 68.54%/52.21%. 11.2 frozen CE: 66.04%/44.16%; last-two-blocks plus norm adaptation: 70.57%/47.64%. Both 11.2 arms have 0/49 no-visible recall. Adaptation improves its matched control by 3.48 macro-F1 points (2,000-draw group-bootstrap 95% interval +2.07 to +4.97), but remains below historical R2 57.40%. The validation set is reused; no clinical readiness or independent confirmation is established.

11.2 frozen ran 30 epochs (selected 22); adaptation early-stopped at 21 (selected 13). Both passed gradient checks and neither hit the one-hour worker budget. Its 682.5-second initial delay was verification of all crop hashes. Actual executed notebooks are at `data/runs/ROI_11_1_full_v8/executed.ipynb` and `data/runs/ROI_11_2_full_v8/executed.ipynb`. Important artifact limitation: 11.2 trained checkpoints stayed in Kaggle temp and are absent from committed outputs; predictions are verified but no reusable adapted inference checkpoint was collected.

See `docs/reports/training/dinov3_publication/FULL_FINDINGS_2026-10-22.md` and per-run verification receipts. No new training was started during collection. Next executable action: consolidate the fixed comparison/failure evidence; resolve the pending 10.1 annotation review before a new expert-labelled data extension. Keep caries as provisional demo anchor pending ordinary-photo feasibility. Do not automatically launch notebook 12 or distillation. Test remains locked; mobile deferred. CLI authentication was unavailable at submission; collection succeeded through public exact-version browser downloads.

## Post-09 plan - 22 October

Notebooks 10.1 and 10.2 executed successfully locally; follow `docs/POST_09_PLAN.md`. Gingival: ten full prediction tables verified over 1,920 validation ROIs; 99 all-model errors, 79 unanimous wrong predictions, 114 review cases with original labels retained. No-visible support is 210 train ROIs/87 observable groups and 49 validation ROIs/23 groups. Explicit technical assertions passed; clinical review remains pending. Caries: eight full-image CPU evaluations over 327 validation images / 1,054 annotations. Clean mAP50/mAP50-95: YOLOv8n 93.54%/72.73%, YOLO26n 94.12%/73.01%. At confidence 0.25 and IoU 0.5, precision/recall are 78.71%/95.07% and 87.62%/85.96%; do not select an operating point from AP alone. Size bins contain no small boxes. See `docs/reports/post09/FINDINGS_2026-10-22.md` and executed notebooks for galleries, strata, curves and limitations. Three focused matching tests pass. UTF-8 console logging and verified one-based native JSON category decoding were corrected during execution. No training or Kaggle GPU job started. Test remains locked; mobile deferred. Next executable stage: bounded 11.1 patch-readout and 11.2 partial-adaptation matched comparisons, with pinned inputs and runtime smoke before any GPU submission. Clinical review is pending and no improvement is promised.

## Recovery results collected - 22 October

09.1 v1 and 09.2 v1 completed; four full results and successful smoke/checkpoint-restore evidence collected. Recomputed 1,920-row predictions match labels, confusion matrices and metrics. Macro-F1 R0 old CE 56.61%, R1 raw CE 57.26%, R2 raw CB-CE 57.40%, R3 raw Balanced Softmax 53.36%. Original-source crops and CB-CE provide small one-seed changes whose paired group-bootstrap intervals include zero. See `docs/reports/training/ROI_RECOVERY_FINDINGS_2026-10-22.md`.

09.3 valid v3 is now COMPLETE and collected with both full frozen probes. P0 ResNet18: accuracy 66.67%, macro-F1 50.08%; P1 DINOv3: accuracy 67.97%, macro-F1 47.83%. All 1,920 predictions per probe, grid selection and smoke evidence verified. DINOv3 no-visible recall is 2/49 (4.08%). Latest v4 was cancelled with no outputs; explicit SDK version_label=v3 was required because the CLI defaults to latest. Earlier v2 had training disabled; preserve that history.

Combined report: `docs/reports/training/ROI_09_COMBINED_FINDINGS_2026-10-22.md`. Best observed macro-F1 remains R2 57.40%, near-tied with R1 57.26%, below the 75% project aspiration. No teacher improvement supports distillation. Next executable action: bounded task-feasibility/label review and full-image caries error/generalization checks, not another uncontrolled model stack. No new GPU run started; mobile/export remain deferred.

## Current method findings - collected on 21 October

Both 07.1/07.2 public version-1 runs are complete. C2 remains the best observed macro-F1 reference (55.76%); context/gate/ordinal screening did not surpass it. CORAL raises no-visible recall but weakens mild classification. Training stopped through early stopping, not a timeout. Raw results: `data/runs/ROI_07_1_v1/` and `data/runs/ROI_07_2_v1/`. Verified comparison and next action: `docs/reports/training/ROI_METHOD_FINDINGS_2026-10-21.md`. The v1 protocol has seed, augmentation, patience and worker-RNG confounders; use matched controls next. Mobile remains deferred.

## Next research decision - 21 October

The next executable stage is notebook 08: source-resolution and error audit. The current ROI pipeline crops after 1280px whole-image preparation; median train ROI is about 100 x 102 px, versus approximately 569 x 582 px at source coordinates. This motivates a controlled raw-source crop experiment, not a claimed accuracy improvement. Follow `docs/RESEARCH_NEXT_STEPS.md`: crop comparison, class-imbalance objectives, then a frozen DINOv3 feature probe. Caries remains the provisional demo anchor pending photo-domain validation. That planning turn created no GPU jobs; implementation and current runs are recorded above.

## Public sharing policy and multi-account execution

The user explicitly authorized public research artifacts on 21 October. `src/configs/kaggle.json` now declares public visibility for data, code, paired ROIs and collected model evidence. Credentials and personal/pilot photos remain excluded. YOLO notebooks 03/04 have public QUICK_SAVE v5; training artifacts still originate from completed v4, not a new run. Exact public dataset versions/readiness are recorded in `docs/reports/data_preparation/kaggle_upload_receipt.json`; visibility/update evidence is under `docs/reports/publication/`. Independent model/seed tracks may run on the user's authorized accounts with pinned shared inputs, so the original account's remaining quota is not the overall experiment budget.

Public handoff is verified complete: prepared data v1, code v13, paired ROI v1 and YOLO v4-results dataset v1 are public and ready. Public notebooks 6.1–6.3 use ASCII-clean titles. All three ROI baselines are complete on T4 x2. The 6.2 version 2 initialization error is documented and excluded; corrected version 3 is the valid scratch baseline. 6.1 v3, 6.2 v3 and 6.3 v2 outputs and validation metrics are collected. See `docs/reports/training/ROI_BASELINE_FINDINGS_2026-10-21.md`, `roi_baseline_comparison.json` and `roi_baselines_publication.json`.

## Current alert — bounded v4 completed

Both full-v3 sessions were cancelled after approximately 11 hours; no v3 results were collected. The cause of that run's lack of visible progress remains unknown. The corrected protocol (private code v10) caps training at 30 epochs, patience 8, one hour per worker, per-worker 10-minute no-progress watchdog, and two-hour Kaggle session. Version 4 completed and was collected for both models on T4 x2. Four workers completed 19–22 epochs; total wall time was about 14 minutes, and GPU quota moved from 22.33h to 22.66h used (7.34h remains). Results below are validation metrics, not held-out test results. See `docs/reports/training/INCIDENT_2026-10-21.md`.


## Completed locally

Research extension implementation started on 21 October: see `KE_HOACH_DO_AN.md`, sections 8–14. Notebook 05 derives 10,889 ROIs / 21,778 local-context view files from 907 train/validation images, with crop/source hashes and unchanged parent split locks. Test images were not opened. Six focused ROI tests pass; visual geometry review is saved in `docs/reports/roi_preparation/QA_REVIEW.md`. Notebooks 6.1–6.3 are published. 6.1 version 3, corrected 6.2 version 3 and 6.3 version 2 are complete on T4 x2; notebooks 07.1/07.2 are now complete and collected. The prior plan is archived in `docs/archive/PROJECT_PLAN_BEFORE_RESEARCH_EXTENSION_2026-10-21.md`.

Historical code package v12 had 48 expanded members verified by remote names and sizes; later public versions are recorded in the publication receipt. A stale-ready-version publication race was corrected and regression-tested; see `docs/reports/roi_preparation/publication_recovery.json` for the earlier recovery evidence. The last quota reading before the three ROI classifier runs was 7.07 hours remaining; no post-run quota reading has been recorded.

| Item | Evidence |
|---|---|
| Both original archives extracted | Caries: 13,003 files; gingivitis: 2,195 files. Original ZIP/RAR preserved |
| Source fingerprints | Caries publisher MD5 matched; gingivitis local SHA-256 recorded in its receipt |
| Full source-image audit | 7,361 images; real geometry, class interpretation and caption checks; notebook 01 outputs |
| Label review | Named caries LabelMe rectangles; gingivitis 0/1 jaw ROIs excluded and MGI grouping verified with captions/overlays |
| Prepared data | 2,175 caries images and 1,067 gingivitis images; RGB JPEG, maximum edge 1280, fixed quality/subsampling |
| Locked splits | Caries: 1522/327/326; gum: 747/160/160, train/val/test, seed 42 |
| Complete output validation | File hashes, labels, class coverage, group/byte/visual constraints and reproducible split assignments checked |
| Notebook outputs | Notebooks 01, 02 and 02b executed successfully; figures, manifests, data card and publication receipts generated |
| Pipeline tests | 29 passed, including interrupted preparation/resume, split integrity, worker failure handling, checkpoint preservation, verified session-local staging and GPU submission guards |

## Source issues retained in the record

- Caries archive has 6,265 JPGs rather than the source description's 6,313. Missing labels, unknown M/m labels/shapes, invalid geometry and defined non-identity EXIF rotations are not guessed or silently repaired.
- Gingivitis has 28 byte-identical images with conflicting annotations, all quarantined, plus one invalid-geometry image.
- COCO caries category IDs vary between JSON files; the pipeline uses named LabelMe labels.
- Gingivitis class counts differ from the published table. Actual archive counts are reported; source class semantics were independently checked using captions and geometry.
- Patient-disjointness is not independently certified. The dataset is isolated under observable filename/hash/visual constraints only.

## Kaggle publication

Notebook `02b_upload_kaggle.ipynb` is the publication entry point. Both datasets are private and ready. Check `docs/reports/data_preparation/kaggle_upload_receipt.json` for the latest verified remote versions and local archive SHA-256. Publication used no GPU; the separately authorized training runs are tracked below.

Targets: `trihuynhviprovcl/dentalselfie-data-v1` and `trihuynhviprovcl/dentalselfie-code`, both private.

The prepared-data publication is version 1. Its 6,492 archive members match the remote filenames and byte sizes, with zero mismatches. Four additional remote files are publication metadata/readme files. This is an inventory comparison, not a download-based remote SHA-256 check. The latest code version is recorded in the upload receipt and notebook 02b.

## Training execution

The user authorized CLI GPU execution. Preflight confirmed 30.00 GPU hours remaining, both private inputs ready, and pinned the first run to data v1/code v5. Baseline smoke version 1 was submitted to `trihuynhviprovcl/dentalselfie-03-baseline` with `NvidiaTeslaT4` (T4 x2) and a 3600-second session cap. This runs three epochs per task with batch 32, AMP, RAM cache and two data-loader workers per task; smoke results are excluded from research comparisons.

Comparison smoke version 1 was also submitted to `trihuynhviprovcl/dentalselfie-04-yolo26` with the same inputs, accelerator and protocol. Authenticated server metadata confirmed private visibility and the requested T4 x2 machine for both. Reports retain the original submissions and collected outputs.

Version 1 of both notebooks completed both GPU workers but then failed in the implementation appendix: the existing notebook process had not added the newly installed editable package's `src` to its import path. Their outputs and logs were collected under `data/runs/{E0,E1}_smoke_v1` and `docs/reports/training/`. Real post-first-epoch times were approximately 11.91/6.44 seconds for baseline caries/gum, and 13.87/8.23 for YOLO26 caries/gum. Smoke metrics are excluded from the final comparison. See `SMOKE_NOTES.md` for failure evidence and limitations.

Version 2 smoke runs used data v1/code v7, with explicit notebook import-path bootstrap and hash-verified parallel staging onto session-local `/tmp`. Both smoke runs completed and were collected. Their measured throughput was used to estimate runtime, but the estimate was not enforced by the subsequent full-run submissions; see the incident report.

Both version-2 smoke notebooks completed and their outputs were collected. Version-3 full runs were submitted with data v1/code v7 and later cancelled after approximately 11 hours; Kaggle acknowledged cancellation. No full-v3 metrics or checkpoints were collected. The corrected bounded protocol is published in private code dataset v10. Version-4 runs now use code v10/data v1 on T4 x2; see the live status below.

Version-4 full-screening outputs are collected under `data/runs/E0_full_v4` and `data/runs/E1_full_v4`; receipts and summaries are under `docs/reports/training/`. Do not interpret smoke metrics as full-training results. Training checkpoints preserve optimizer/EMA/scaler plus scheduler/process RNG state; worker/prefetch RNG states are not serialized.

| Model | Task | Epochs | Worker seconds | Val mAP50 | Val mAP50–95 |
|---|---|---:|---:|---:|---:|
| YOLOv8n | Caries | 21 | 366 | 0.935 | 0.728 |
| YOLOv8n | Gingivitis | 22 | 258 | 0.535 | 0.293 |
| YOLO26n | Caries | 21 | 471 | 0.942 | 0.732 |
| YOLO26n | Gingivitis | 19 | 314 | 0.544 | 0.287 |

Single-seed validation comparison only; do not claim a reliable model winner from these small differences. Test remains locked for final evaluation.

All active documentation and new notebook content use English. Historical Vietnamese plans remain in `docs/archive/`.

## Live Kaggle execution

Updated automatically by the active local workflow. Times below are UTC.

| Track | Phase | Version | State |
|---|---|---:|---|
| E0 | full | 4 | collected |
| E1 | full | 4 | collected |
| 6.1 | custom CNN | 3 | complete; outputs collected |
| 6.2 | corrected ResNet18 scratch | 3 | complete; v2 invalid (pretrained weights loaded) |
| 6.3 | ImageNet ResNet18 | 2 | complete; outputs collected |
| 07.1 | Context concat vs gate, CE | 1 | complete; outputs collected |
| 07.2 | Local/gated CORAL | 1 | complete; outputs collected |
| 09.1 | crop resolution control | 1 | complete; verified results collected |
| 09.2 | imbalance objectives | 1 | complete; verified results collected |
| 09.3 | frozen feature probes | 3 | complete; two full probes verified; latest v4 cancelled |

Last YOLO training update: 2026-10-21T04:01:26.976072+00:00. Both method ablation kernels v1 are COMPLETE and collected. Workers ran 22.1-26.4 minutes and stopped normally after five stale epochs. M1/M2/M3/M4 macro-F1: 53.60% / 53.99% / 51.46% / 49.48%; C2 remains the provisional reference at 55.76%. All four 1,920-row prediction files and checkpoint ZIP CRCs verified. See `ROI_METHOD_FINDINGS_2026-10-21.md` for imbalance tradeoffs and protocol confounders. Next executable action: prepare a matched local-CE/local-ordinal control with isolated RNGs and identical training rules before further method claims. No new GPU run was started during this analysis.

## Five-label product plan - 12 November 2026

See [five-label MVP plan](archive/plans/FIVE_LABEL_MVP_PLAN.md). Next action: audit calculus and frontal orthodontic boxes and permissions. Existing caries weights are the proposed first Android detector. Planning only.

## Calculus source audit started - 16 November 2026

Downloaded public Singh868 archive (292869544 bytes; SHA-256 a85da694d304d3f53c85421b201fad49a3cb6661b639ad05374d341d41f460ca). Executed notebooks/calculus/13_1_calculus_source_audit.ipynb: archive metadata shows 6029/1720/867 source train/valid/test images and calculus index 0. Original test images unopened. Next inspect train/validation annotation coverage and boxes, duplicates and source permissions. Kaggle CLI kernels list requires authentication; no new run submitted. Existing notebooks have not been reorganized; path references require migration.

Notebook 13.1 now counts train/validation labels: 846/241 images with calculus and 5898/1513 calculus boxes. Two train annotation rows failed basic validation. A seeded nine-image train overlay is saved in the executed notebook. Next inspect invalid rows and overlays, duplicate/source split integrity, and source rights before data conversion or training. Existing notebooks remain in place pending path migration.

## Kaggle authentication restored - 17 November 2026

Kaggle kernels list succeeded for trihuynhviprovcl. Notebook 13.1 records the two invalid annotation rows: both are source class 1 cancer boxes, one with zero width and one with zero height. Originals preserved. Calculus training has not started; training preparation, duplicate and overlay review remain pending.

## Calculus baseline submitted - 17 November 2026

Notebook notebooks/calculus/14_1_calculus_baseline.ipynb was submitted as trihuynhviprovcl/dentalselfie-calculus-baseline-20261117 v1 and live CLI status is RUNNING. Attached source singh868/multi-class-oral-disease-detection-dataset v1, requested NvidiaTeslaT4. Uses YOLOv8n, 60 epochs max, patience 12, one GPU. Positive-only train and validation, exact cross-split duplicate removal, invalid rows quarantined; does not measure negative-image false positives or establish patient independence. Source montage includes clinical retractors and image collages. Next collect execution logs and outputs, verify accelerator and evaluate failures. No new data upload: existing public dataset attached.

Calculus v1 failed before execution because notebook kernelspec was absent. Added python3 kernelspec and submitted v2. Runtime estimate pending first measured epochs; maximum 60 epochs and patience 12 are configured but no hard wall-time guard exists.

## Calculus v3 results - 17 November 2026

Collected version-3 results.csv, args.yaml and best.pt. YOLOv8n trained 60 epochs, epoch 58 best: precision 0.72210, recall 0.73164, mAP50 0.75471, mAP50-95 0.42435. best.pt metrics match epoch 58, SHA-256 4b9c40eca3696903555f9c1c6be69dfc1ce7210e37fddb989b39e6084b8ec0e9. Reported runtime 618.775 seconds. Positive-only validation; no negative-image false-positive assessment, near-duplicate/patient independence unverified. Log and GPU identity pending; Kaggle output download failed on Windows console Unicode encoding after collecting key artifacts. Source-only results, not phone accuracy. Next retrieve logs with UTF-8, audit original photo grouping, review errors and evaluate independent negative cases before choosing next experiment.

## Calculus YOLO26n comparison submitted - 17 November 2026

Created notebooks/calculus/14_3_calculus_yolo26n.ipynb and submitted public Kaggle kernel trihuynhviprovcl/dentalselfie-calculus-yolo26n-20261117 v1. Status RUNNING. Source Singh868 v1; requested NvidiaTeslaT4, one GPU worker, max 60 epochs, early stopping 12 and 1 hour training cap. Data staging in /tmp avoids exporting input copies. Comparison uses the locally stored 14.1 preparation, seed and nominal settings; validate its image counts and split against actual v3 baseline before interpreting. Ultralytics version and recipes differ, so not an isolated architecture ablation. Error/split audit, negative images and on-device evaluation remain pending. Next collect exact v1 logs, outputs and accelerator status, then compare.

## Calculus YOLO26n v1 results - 17 November 2026

Collected data/runs/calculus_yolo26n_v1. Log confirms two Tesla T4 GPUs visible, one used. 846 training images / 5898 boxes, 239 validation images / 1498 boxes, positive-only; one validation exact duplicate removed. 593 train and 181 validation images rejected by strict full-label geometry validation, including non-calculus labels; inspect before interpreting counts. Early stopping at epoch 92, best epoch 80: P 0.72701, R 0.68978, mAP50 0.75212, mAP50-95 0.39601; best.pt matches these metrics SHA-256 5ed2e9175be9b1baf8ed020c7b144911e74fab1880a5675acc2089d244c20ddc. Training 976 seconds, staging about 8 minutes. Despite configured epochs=60, time=1.0 enabled Ultralytics dynamic epoch budgeting; initial statement of max 60 was incorrect. Baseline YOLOv8n v3 best was 0.75471/0.42435 mAP, but library, recipes, training budget differ, and split image hashes have not been compared. No independent phone or negative-image performance measured. Next inspect rejected labels and near duplicates, compare exact manifests, then prepare fixed-epoch matched experiments.

## Calculus 960 experiment - 17 November 2026

SciSpace reviewed intraoral calculus and small-lesion methods. Source geometry review found 593 train files rejected, 585 due to class 1, zero of those train files contain calculus; validation 181 rejected, including one calculus image with malformed class 0. Submitted public trihuynhviprovcl/dentalselfie-calculus-v8-960-20261117 v1, notebook calculus/14_4_calculus_yolov8n_960.ipynb. Fixed 60 epochs, patience 12, YOLOv8n 960, batch 8, /tmp staging, Singh868 v1, T4 requested. Baseline v3 batch 16 versus 8 is a confounder; not a pure single-variable comparison. No dynamic time cap. Check live logs, fixed split hashes and 960 inference performance before conclusion.

## Five-label literature expansion - 17 November 2026

Completed three SciSpace searches, eight shortlisted studies, targeted reproducibility extraction and primary-source checks. See docs/archive/plans/FIVE_LABEL_RESEARCH_ROADMAP.md and saved search evidence. AlphaDent author repo provides dataset mirrors, code and large YOLO segmentation weights; no new dataset downloaded here. HFSA-DETR PubMed abstract reports external 93.2% mAP50, but exact external dataset/labels and usable code/weights unresolved. Alignment still lacks verified ready-to-train exact-label frontal boxes. Next independent work: collect 14.4 calculus, prepare D2 binary detection conversion, audit frontal alignment sources. New proposed advanced methods and reserved notebook numbers are plans, not executed results.

## Calculus 960 v1 results - 17 November 2026

Collected data/runs/calculus_v8_960_v1. 60 epochs completed, epoch 59 best: P 0.75150, R 0.67429, mAP50 0.74854, mAP50-95 0.42465. best.pt metrics verified, SHA-256 12d533b7b7f0269c5cfc716b541f522c19154bc6ee4e6373d663900a18a7d777. Train time 1246 seconds; two T4 visible, one used. Log reports 846 train and 239 validation images; image identity with v3 not hash-verified. Baseline 640 v3 0.75471/0.42435; batch 8 versus 16 confounds resolution comparison. Positive-only validation; phone and negative-image evaluation pending. No meaningful mAP gain observed. Next audit image grouping, box localization errors and false positives before selecting P2 or higher-capacity comparison.

## Calculus split audit and YOLOv8s submission - 17 November 2026

Executed notebooks/calculus/14_2_calculus_split_audit.ipynb on collected v3 846/239 positive images. dHash <=4 produced 186 candidate train-validation pairs involving 98 validation images; hash similarity does not establish all are duplicates. Visually checked train calculus_-1176-_jpg.rf.13d0f4ef8e94f6fa30b73c6fc0480f49.jpg and validation calculus_-1176-_jpg.rf.3acc5357928604ae93567cf0f9945846.jpg and confirmed the same underlying photo with appearance changes across splits. Therefore historical validation is not independent by source image. Train boxes 5898, median normalized-width times 640 54.38 pixels; 985 have minimum side below 32 by this approximation without letterbox correction. Notebook notebooks/calculus/14_5_calculus_yolov8s.ipynb submitted as public trihuynhviprovcl/dentalselfie-calculus-v8s-20261117 v1; RUNNING, T4 requested, 640 batch 16 60 epochs patience 12. This is a historical split comparison, not reliable independent validation. Next group original scenes and near duplicates, construct a separately named audited split, rerun paired baselines and prepare genuinely reviewed negatives; retain locked test.

## Calculus YOLOv8s v1 results - 17 November 2026

Collected data/runs/calculus_v8s_v1. 60 epochs, best epoch 57: precision 0.73370, recall 0.73568, mAP50 0.78025, mAP50-95 0.44675. Best checkpoint metrics match CSV; SHA-256 06ebc0d4ffa28c446b1021d71d74a6389fec0dea184b4538005bb4357246c156. Training time 942 seconds; two T4 visible, one worker on device 0. Logged 846 train/239 validation positive images and same box counts as YOLO26n, but sample identity not independently hash-verified against v8n v3. Compared to historical v8n 640: +2.554 percentage points mAP50, +2.240 mAP50-95. Historical split has confirmed near-duplicate scene across train/validation; results not independent. Next prepare grouped split and matched baselines, plus clinician-reviewed negative and phone data.

## Calculus YOLOv10s exploratory comparison - 17 November 2026

Submitted public trihuynhviprovcl/dentalselfie-calculus-v10s-20261117 v1, notebook calculus/14_7_calculus_yolov10s.ipynb. Paper inspiration https://link.springer.com/article/10.1186/s12903-026-08295-6 uses YOLOv10 for plaque, not calculus, and its data is not public. Our experiment tests transfer of model family only; not paper reproduction. Historical Singh868 split has confirmed scene leakage and positive-only validation. Config pretrained v10s 640 batch16 60 epochs patience12, one GPU, requested T4 x2. Check model download and exact live status; dataset identity not hash verified between runs.

## Calculus YOLOv10s v1 results - 17 November 2026

Collected data/runs/calculus_v10s_v1. 60 epochs, best epoch 59: P 0.71892, R 0.67356, mAP50 0.73047, mAP50-95 0.40517. best.pt metrics match CSV, SHA-256 bfa3768cb5bbf372df4cd5d1b5249bbf3be44c90de7295ea2cf6db1d133760e8. Two T4 visible; one worker device 0; training 1274.6 seconds. 846 train/239 validation positive images with same reported box counts as v8s; actual image identity not hash verified. mAP50 down 4.978 points, mAP50-95 down 4.158 points against v8s. Historical split contains confirmed same-source scene across train/validation and no reviewed negative cases; independent phone validation remains pending. Next create grouped split and verify on a reviewed independent dataset before comparing additional model improvements.

## Conservative calculus grouping and matched baselines - 17 November 2026

Executed notebook 14.8. Conservative connected groups use matching source names, exact bytes and dHash <=4. Retained 350 train images /3022 boxes and existing 239 validation images /1498 boxes; excluded 496 train images /2876 boxes. No patient-independence claim; within-validation repeats remain. See docs/reports/calculus_grouped/README.md and manifest/checksums. Test unopened. Created self-contained English notebooks 14.9n and 14.9s with fixed identical 60-epoch AdamW protocol, source checksum checks and outputs. Public Kaggle v1 submissions grouped-v8n and grouped-v8s succeeded; live states RUNNING and QUEUED. NvidiaTeslaT4 requested, actual GPU pending logs. Next collect both outputs and audit small-box misses before conditional P2. Phone negatives pending.

## Grouped calculus v1 results collected - 17 November 2026

Both v1 runs completed 60 epochs. Latest v8s v2 CANCEL_ACKNOWLEDGED has no outputs; retrieved v1 explicitly through SDK version_label. Results under data/runs/calculus_grouped_v8n_v1 and calculus_grouped_v8s_v1. Manifest and best-checkpoint SHA-256 verified. Final best-checkpoint validation v8n P54.82 R50.73 mAP50 49.25 mAP50-95 21.08%; v8s P55.11 R49.73 mAP50 49.33 mAP50-95 22.15%. Selected epochs 58/41; both two T4 visible, one worker. Small CSV-versus-final validation differences documented. See docs/reports/calculus_grouped/RESULTS.md. Historical decline combines grouping, training support reduction and optimizer change; no isolated leakage effect claim. Next saved-weight per-image/lesion-size failure audit, then conditional P2. No new training started or test opened.

## Binary gingival stage prepared - 17 November 2026

User requested transition to the next label and later return to calculus. Executed notebooks/gingivitis/15_1_binary_gingival_data.ipynb. Verified locked manifest and all 907 train/validation image and label checksums. Derived data/processed/gum_binary_v1 contains 747 train images /8759 positive boxes and 160 validation images /1871 positive boxes. Zero completely annotation-negative images in both splits; negatives remain a coverage gap. Mild and marked source regions merged, grade0 regions omitted as target background. Inspected six seeded box overlays. Original test unopened. Prepared 15.2n and 15.2s training notebooks, schema and syntax checked; not executed or uploaded. Research and execution plan in docs/archive/plans/GINGIVITIS_NEXT_STAGE.md. HFSA-DETR abstract checked, full method/code still unresolved. Next package audited binary data with manifest and attach fixed Kaggle version, then launch matched baselines. Alignment exact-label data still pending.

## Binary gingival Kaggle submission - 17 November 2026

Allowlist package verified 1814 image/label files, 907 images, archive 278703022 bytes. Public dataset dentalselfie-gum-binary-v1 uploaded successfully. Dataset status/files APIs returned 403, but authenticated server kernel metadata confirms both submissions attach this dataset. Prepared input manifest checksum and archive checksum saved in docs/reports/gingivitis_binary/publication_preflight.json. Both training notebooks now verify all staged bytes, use /tmp input staging, show box/letterbox visualization and enforce a five-hour epoch-boundary guard with periodic checkpoints. Public kernels dentalselfie-gum-binary-v8n-20261117 and dentalselfie-gum-binary-v8s-20261117 version1 submitted successfully; states QUEUED and RUNNING respectively. Server metadata confirms NvidiaTeslaT4 and dataset attachment. Receipts in submission.json. Actual GPU and input verification await execution logs. Next collect both v1 outputs and assess AP, recall and localization. The dataset has no completely annotation-negative images. No test or personal images uploaded.

Submission correction: v1 failed before training because Kaggle automatically expanded ZIP data; the archive lookup returned no files. Both local notebooks and staging generator now read the mounted manifest directory and verify checksums after /tmp staging. YOLOv8n corrected v2 was submitted and latest live state is QUEUED. Corrected YOLOv8s submission repeatedly rejected with Maximum batch GPU session count of 2 reached; latest remote v1 remains ERROR and has no training result. Do not interpret initial RUNNING as successful training. Next retry kernels push from .venv/work/kaggle/gum_binary_v8s once account batch slots clear, then verify both runtime input checks. No user action required for the code fix.

## Binary gingival baselines collected - 18 November 2026

Latest Kaggle YOLOv8n v4 and YOLOv8s v3 COMPLETE, both 60 epochs, one Tesla T4 worker per run. Verified input manifests, checkpoint hashes, selected epoch metrics and matched training arguments. On 160 validation images / 1870 boxes after one loader deduplication, v8n final precision 93.25%, recall 96.11%, mAP50 95.45%, mAP50-95 55.78%; v8s 94.01%, 95.94%, 95.19%, 56.33%. Provisional next evaluation candidate v8n, with v8s retained for comparison. See docs/reports/gingivitis_binary/BASELINE_RESULTS.md and baseline_results.csv. Next audit misses by source severity and prediction overlap with source grade-0 regions. Whole-image negatives and independent phone evaluation remain pending.

## Binary gingival error audit completed - 18 November 2026

Executed notebook 15.3 on both checkpoints and 160 locked validation images. At confidence 0.25 and IoU 0.50, v8n matched 908/931 mild and 905/938 marked regions; v8s matched 902/931 and 904/938. One conflicting mild/marked box is counted once as ambiguous. Both models overlap 49/49 source grade-0 regions with positive-unmatched predictions; at confidence 0.50 the counts are 45/49 and 43/49. See docs/reports/gingivitis_binary/ERROR_AUDIT.md. Next review grade-0 overlap examples, then prepare reviewed negative and mixed-region evaluation data before choosing targeted training. No new GPU training or test evaluation.

## Grade-0 review packet prepared - 18 November 2026

Executed notebook 15.4. Verified and rendered 23 locked D2 validation images spanning all 49 grade-0 boxes. Zero grade-0 source boxes overlap a positive source box at IoU >= 0.50. See docs/reports/gingivitis_binary/grade0_review/index.html and review_queue.csv. All review decisions are pending. Next complete human region review and assemble a consented independent negative/mixed evaluation cohort using the packet protocol. Keep saved checkpoints for the comparison.

## Grade-0 technical assessment completed - 18 November 2026

Inspected all 23 source panels and representative model overlays. Both detectors flag all 49 grade-0 source regions at confidence 0.25. Per-region highest-confidence unmatched predictions have median IoU 0.811/0.822 and median confidence 0.721/0.630 for v8n/v8s. See grade0_review/ASSESSMENT.md and overlap_evidence.csv. Technical observation is consistent with localization of anatomical regions. Human clinical review remains pending. Next evaluate both checkpoints on independent reviewed negative and mixed images.

## Gingival filter feasibility planning - 18 November 2026

Counted 210 grade-0 source regions in 87 D2 train images, 49 in 23 validation images and zero entire-image negatives. Historical R1 ROI predictions on annotation crops correctly retained 18/49 grade-0 labels and 1826/1871 positive rows after grade collapse. These counts precede binary box deduplication and do not evaluate predicted crops. Next execute 15.5 with saved YOLOv8n and R1 weights on predicted crops, compare grade-0 overlaps and positive recall at the fixed 15.3 operating point, and separately prepare an independently reviewed negative/mixed evaluation cohort. See docs/archive/plans/GINGIVITIS_NEXT_STAGE.md.

## Gingival region filter feasibility completed - 18 November 2026

Executed notebook 15.5 with saved YOLOv8n v4 and R1 ResNet18 on 2,060 predicted crops from 160 locked validation images. At detector confidence 0.25 and matching IoU 0.50, the filter lowers grade-0 flagged counts from 49/49 to 40/49 and positive matches from 1814/1870 to 1776/1870, including mild 908/931 to 875/931 and marked 905/938 to 900/938. Keep filter as a research baseline. Next use independently reviewed negative and mixed images to evaluate false alarms and support a targeted binary filter experiment. See docs/reports/gingivitis_binary/roi_filter/RESULTS.md.

## Alignment source audit started - 18 November 2026

Alignment is the active research branch at user request. Gingivitis checkpoints and error analysis are retained for later review. Notebook 16.1 executed after downloading the 91,200,313-byte author OMNI ZIP. Verified 2481/857 train/validation images, 76/30 TM-positive images across all views, 85/42 TM boxes, four invalid boxes and zero exact cross-split image hash matches. TM combines malpositions and boxes individual teeth. No explicit image view field or archive data license verified. Test content unopened. Roboflow OCCLSAL ORTHO AI metadata declares CC BY 4.0 and lists both candidate labels; COCO endpoint returned 401 without a configured credential. Next obtain official v3 COCO export and audit frontal view, exact class box semantics, source families and label coverage. See docs/reports/alignment/SOURCE_AUDIT.md. No new training or publication.
Alignment follow-up: prepared and fixture-tested the Roboflow v3 COCO intake script. The real frontal counts and box review depend on an authenticated official export. See SOURCE_AUDIT.md for the command and annotation reference.
Roboflow v3 official export received and audited. Train/validation 834/42 images; diastema 183/6 boxes, crowding 615/36, zero invalid target geometry. All inspected samples are occlusal; some crowding boxes are posterior. dHash flagged 210 cross-split pairs involving 12 validation images. Direct frontal use rejected. Next verify OMNI reuse terms and source frontal reannotation, or secure an already reviewed frontal dataset. Details in docs/reports/alignment/SOURCE_AUDIT.md.
OMNI frontal pilot prepared. Audited a seeded 30-image suffix sample and created a 3338-row local review queue with 724 suffix-1 candidates, including 36 with broad TM annotations. Created two 18-photo pilot sheets. Filename suffix is for prioritization only. Exact target labels and clinical review are pending. Author release supports academic benchmarking, but redistribution terms remain unverified. Next review the pilot for frontal suitability, dentition and both target box definitions, then count approved positives and negatives. See SOURCE_AUDIT.md.
Alignment continuation: prepared notebook 16.2 YOLO11n with reviewed two-label frontal manifest checks, visualization, bounded training and checkpoint output. Notebook validated syntactically and is unexecuted. OMNI lacks exact task boxes; Roboflow v3 samples are occlusal. Source redistribution rights for OMNI still unresolved. Next acquire or produce auditable frontal two-class boxes and review coverage, then publish eligible data and notebook to Kaggle.
Alignment search continuation: identified Rocky midline-shift-segementation-ns2ce (42 images, CC BY 4.0, MIDLINE-DIASTEMA plus other classes) as a candidate for audit. Exact target support and frontal view remain unverified; the source has no crowding class. Notebook 16.2 is staged locally.
Alignment notebook-only public Kaggle artifact created at trihuynhviprovcl/dentalselfie-alignment-notebook. Uploaded 16_2_frontal_yolo11_baseline.ipynb SHA256 1aa7a303bdd6f7b219103f7b9096da8c40b0ec52da974c91169ce268de23df35. This artifact contains code only, no data, and no model run. Preparing a verified frontal data source remains outstanding.
Occlusal source exploratory benchmark submitted 18 November 2026. User requested Kaggle data and training. Prepared COCO target-positive images with conservative train exclusion for dHash cross-split candidate pairs, 624 train images /705 boxes and 38 validation images /42 boxes. This source is occlusal with some posterior crowding and is not a frontal-phone benchmark. Data published as trihuynhviprovcl/dentalselfie-alignment-occlusal-source; notebook 16.3 YOLO11n public kernel trihuynhviprovcl/dentalselfie-alignment-occlusal-20261118 v1 RUNNING. Requested Tesla T4, actual GPU and input checks pending logs. Source test unopened. Frontal two-label data preparation remains pending; do not interpret this auxiliary experiment as the requested frontal model.
Alignment occlusal YOLO11n v1 completed and collected 18 November. 60 epochs, best 12, final mAP50 70.01%, mAP50-95 32.89%, P54.63%, R78.74%. Per class AP50 midline diastema 83.0% (6 boxes), source crowding 57.0% (36 boxes). Checkpoint hash and epoch metrics verified. Tesla T4 observed. Data is source occlusal and contains posterior examples; source-positive-only and repeated-looking validation scenes limit interpretation. See docs/reports/alignment/OCCLUSAL_BASELINE_RESULTS.md. Frontal target data remains outstanding.
Alignment improvement implementation started. Created and visually inspected 12 original Roboflow cross-split candidate pairs; several show same scenes, including train 114 / validation 27. The suspected train images were excluded from 16.3. Wrote docs/archive/plans/ALIGNMENT_EXPERIMENT_ROADMAP.md with paper-backed annotation protocol, matched YOLO11n/YOLO11s/occlusal-initialization arms, error-driven ablations and independent phone evaluation. OMNI target annotation and eligible publication remain pending; no new GPU run or test access.
Extracted 36 OMNI priority-1 candidate photos to data/processed/alignment_omni_pilot after verifying source SHA256 (26 train, 10 validation). Pilot provenance and pending annotation protocol saved; no synthetic labels created. Exact frontal status and target boxes remain unreviewed.
Alignment frontal stage: executed 16.4 local pilot audit verifying 36 candidate image hashes and saved visual outputs. Prepared 16.2b YOLO11s and 16.2c YOLO11n occlusal-initialization comparison notebooks, validating notebook structure, syntax and matching epochs/imgsz/batch/seed with 16.2. Transfer notebook checks 16.3 checkpoint SHA256. These are unexecuted; no frontal target boxes or reviewed target-negative statuses exist yet, and OMNI redistribution terms remain unresolved. No GPU job or data upload started.
User requested two frontal Kaggle training runs. Checked local alignment data: no reviewed two-target frontal manifest, boxes or confirmed negative status; 36 OMNI pilot images remain pending review. Published notebook-only artifact update including 16.2b and 16.2c to trihuynhviprovcl/dentalselfie-alignment-notebook. No new kernels pushed, because both would fail the missing-manifest assertion. Initial code-only publication retry accidentally republished baseline alone before the corrected update. Next obtain target annotations and confirmed image usage terms, publish dataset and submit two GPU kernels.
Ran existing occlusal YOLO11n 16.3 checkpoint locally on all 36 OMNI pilot images, confidence 0.25, CPU. Produced six crowding boxes in four images and zero diastema boxes; contact sheets show some boxes fall on retractors or occlusal views. This is an unlabelled qualitative transfer probe, not a performance metric or annotation source. Outputs under docs/reports/alignment/omni_pilot_predictions. Frontal target annotation still required.
Submitted two exploratory source-view alignment comparisons 18 November: dentalselfie-alignment-s-20261118 v1 YOLO11s 640 batch16 and dentalselfie-alignment-n960-20261118 v1 YOLO11n 960 batch8. Both status RUNNING, NvidiaTeslaT4 requested, dataset trihuynhviprovcl/dentalselfie-alignment-occlusal-source/1. The 960 comparison is confounded by batch size 8 versus baseline 16. Source images are occlusal and source crowding can be posterior; these runs do not fulfill frontal phone evaluation. Frontal target boxes and reviewed negative data still pending.
Alignment occlusal comparison results collected: v1 YOLO11s 640/16 completed 60 epochs, best 13, final mAP50 66.69% and mAP50-95 33.73%, AP50 diastema 69.9%, source crowding 63.5%. YOLO11n 960/8 completed 60 epochs, best 18, final mAP50 56.60% and mAP50-95 33.54%, AP50 61.0% /52.2%. Both T4; checkpoints match log hashes. Dataset source occlusal, 6/36 validation boxes, repeated-looking scenes, positive-only images; 960 batch change confounds comparison. See docs/reports/alignment/OCCLUSAL_COMPARISON_RESULTS.md. Frontal data and reviewed negatives remain pending.

Alignment 16.6 local error audit executed on 38 source validation images with three saved checkpoints, confidence 0.25 and class-aware IoU 0.50. Per-image counts and 12 comparison panels are in docs/reports/alignment/audit_16_6. Unmatched predictions require annotation review; source validation is occlusal and positive-only. Next inspect panels and prepare frontal annotation pilot; no training or test access.

Alignment 16.7 local frontal annotation pilot executed: SHA256 verified all 36 OMNI candidate images (26 train, 10 validation). Saved review queue, empty box template and contact sheets to docs/reports/alignment/frontal_pilot_16_7. All view and target decisions remain pending; existing review files are preserved on rerun. Next review image suitability and obtain dental review of target boxes and negative statuses; verify redistribution rights before Kaggle publication. No GPU training or test access.

Alignment 16.8 readiness notebook executed locally. Review audit checks target/box consistency, geometry and named reviewers; current result 36 images, 0 boxes, 0 reviewed candidates and 0 consistency issues (pending data is not a clean labelled dataset). One fixture test passed. Plan in docs/reports/alignment/FRONTAL_NEXT_ACTIONS.md. Next obtain reviewed labels and confirm redistribution terms before frontal GPU training.

Alignment continuation, 18 November 2026: visually screened all four 16.7 pilot contact sheets for acquisition view. Three of 26 train candidates are clearly occlusal; 23 train and 10 validation candidates remain frontal or near-frontal candidates, not accepted training cases. Recorded IDs and limits in docs/reports/alignment/FRONTAL_VIEW_SCREEN_2026-11-18.md. The official OMNI repository publishes the dataset and citation request but displays no explicit license or redistribution permission. Built a local Tk annotation tool for view/status review, pixel boxes, separate box approval and atomic CSV saves; Python compilation passed. No clinical labels or source images were uploaded. Next run human dental review in the local tool, then rerun 16.8 and verify image redistribution terms before Kaggle data publication.

Alignment candidate expansion, 18 November 2026: source-hash-verified and extracted all 724 OMNI suffix-1 train/validation candidates locally (538 train, 186 validation), preserving source splits and per-image checksums; test untouched. No clinical boxes or reviewed negative labels. Cross-split exact hashes: 0; one first-level folder key `2021.11` occurs in both splits (two train/one validation). dHash <=4 yields 66 candidate pairs; first 12 visual pairs include clear false positives. Conservative pending-review train exclusion list contains 34 images. See data/processed/alignment_omni_frontal_candidates and docs/reports/alignment/omni_frontal_candidate_audit. Local review UI defaults to the full pool; current full-pool readiness is 724 images, 0 boxes, 0 reviewed candidates. Broad-label Roboflow DentalMates sources were located but do not yet match the exact two target definitions. Next obtain qualified dental review of labels and boxes, verify rights, and audit overlap candidates before frontal training.

Owner-directed agent visual review, 18 November 2026: the owner chose Codex as image/box reviewer for the school project. Executed 16.9 candidate expansion and 16.10 visual annotation pilot. The source occlusal YOLO11n ranked all 724 local candidate images at confidence 0.05 as a review aid; its top crowding results were mostly occlusal views, confirming poor direct transfer. Codex inspected original train photos and created five provisional target boxes (four apparent upper midline gaps, one anterior crowding/displacement candidate) with explicit agent provenance and visual overlays. Initial box QA found excessive vertical margins and the boxes were tightened and re-executed. Proposals are in docs/reports/alignment/agent_visual_pilot; they are not clinician-verified labels and do not support model performance claims. No validation or test image was used as training label. Next expand visual annotations with explicit target-negative and uncertain states, review overlap candidates, and obtain enough balanced frontal support before Kaggle training. OMNI redistribution rights remain unverified.

Alignment agent review continuation, 18 November 2026: examined a deterministic sample of model-zero-score source-train images and inspected selected originals at 512x341. The occlusal model assigned zero diastema score at conf 0.05 to image `201875201810241`, despite a visible upper central gap. Executed 16.11 with two additional provisional gap boxes and one explicitly reviewed visual negative for both targets; overlay QA passed. Executed 16.12 to consolidate both annotation batches: eight train images, seven provisional boxes (six gap, one anterior crowding), one reviewed two-target visual negative, remaining other-target statuses uncertain. Every image hash, split, conservative exclusion and target/box consistency check passed. No reviewed validation support, phone benchmark or clinically verified ground truth exists. Source images remain local. Next expand reviewed mixed examples substantially and resolve source rights before cloud training.

Alignment review update, 18 November 2026: executed 16.13 and 16.14 as local, source-train-only visual review notebooks. Added eight provisional upper-midline-gap boxes and reviewed five low-seam images (all gap absent; crowding absent in two, uncertain in three). Re-executed 16.12 to consolidate v3: 21 source-train images and 15 boxes (14 gap, one anterior crowding); statuses for unreviewed targets remain uncertain. The seam heuristic is only a review ranking aid. There are still no independently reviewed validation labels, phone photos, clinician verification, or redistribution clearance; do not train/publish this manifest yet. Next expand crowding positives and balanced negatives, then establish a separate reviewed validation cohort and resolve data rights.

Alignment update, 18 November 2026: inspected original train image `201815201808161` and added a provisional anterior-crowding box (160,135)-(355,245); diastema remains uncertain. Executed notebook 16.12 after adding the explicit crowding batch. Reproduced v4 with 22 source-train images and 16 boxes (14 diastema, two crowding); source split, SHA-256, box geometry and target/box consistency checks passed. This remains a small Codex visual research annotation set, with no reviewed validation support, phone benchmark, clinical verification or redistribution clearance. Do not train or upload. Next expand balanced frontal examples and obtain validation support; resolve rights before any cloud publication.

Alignment method correction, 18 November 2026: the published YOLOv11 malocclusion paper reports crowding labels overwhelmingly on occlusal views (5,628 instances), with none on frontal views in its view-wise table; its box rule covers the affected tooth and two adjacent teeth. Therefore the two provisional frontal crowding boxes in visual manifest v4 are retained as historical review records but are ineligible as crowding training labels. Continue frontal diastema only. Any crowding experiment needs a separately sourced/reviewed occlusal dataset with matching view and box definition. Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC12839579/.

Alignment Kaggle stage closeout, 18 November 2026: confirmed all three public kernels COMPLETE and collected their outputs/checkpoints: YOLO11n 640, YOLO11s 640, and YOLO11n 960. Final metrics are summarized in `docs/reports/alignment/ALIGNMENT_STAGE_CLOSEOUT_2026-11-18.md` and the detailed comparison report. On the authorized OCCLSAL source, YOLO11n 640 is the strongest diastema candidate (AP50 83.0%); YOLO11s improves broad source crowding AP50 by 6.5 points but loses 13.1 points on diastema; YOLO11n 960 is lower on both classes. Small positive-only occlusal validation and posterior crowding mean these are not frontal-phone results. The code notebooks and CC BY 4.0 data were already published to Kaggle. OMNI frontal images remain local because no dataset redistribution license was identified; 14 provisional diastema train boxes and zero reviewed validation support are insufficient for a valid frontal training run. Thus the authorized Kaggle baseline/comparison stage is complete, while the intended frontal phone label remains untrained pending an authorized, reviewed train/validation dataset. Do not upload OMNI or present the occlusal results as frontal performance.

Alignment phone transfer audit, 18 November 2026: executed local-only notebook 16.15 on six owner-provided phone photos with YOLO11n/YOLO11s at 640 and YOLO11n at 960, using fixed confidence thresholds 0.05/0.25 and IoU 0.70. At 0.25, the models returned 2/17/4 boxes respectively; every box was `source_crowding`, and none was `midline_diastema`. The six images were visually screened for frontal target suitability and all marked not evaluable due to oblique/occlusal views, blur/crop, or insufficiently clear target geometry. This is qualitative transfer evidence only: no AP/precision/recall/F1 or clinical labels were inferred. Personal images/results stay under ignored `data/pilot/phone_feasibility/alignment_phone_2026-11-18`; notebook `notebooks/alignment/16_15_local_phone_alignment_probe.ipynb` is `local_only` and must not be published. Findings: `docs/reports/alignment/PHONE_TRANSFER_PROBE_2026-11-18.md`. The phone-evaluation goal remains incomplete because there are no suitable phone images with independently reviewed target boxes/statuses.

## Frontal dataset/paper rights audit - 18 November 2026

SciSpace is available again; its first targeted search returned relevant intraoral-photo work, while a second broad search was noisy. Primary-source checks confirm the 2026 YOLOv11 malocclusion paper reports 211 frontal diastema instances and frontal AP50 97.8%; it defines the box over maxillary central incisors. It reports crowding 0/4/5628 across frontal/buccal/occlusal views, reinforcing separate view-specific tasks. The paper explicitly says its data is not publicly available due to institutional regulations. The OMNI repository links its 4,166-image dataset (903 frontal views) but shows no explicit dataset license. A second Roboflow candidate lists 4,773 CC BY 4.0 images and classes `gap_or_spacing`/`malposition_present`, but its source/view/label protocol is unspecified and direct unauthenticated export returned 403; no Roboflow API key/session is available. Research notes: `docs/reports/alignment/FRONTAL_DATASET_RESEARCH_2026-11-18.md`. Next obtain an authorized export and audit it, or seek explicit OMNI redistribution permission; no OMNI images were uploaded and no new Kaggle run was started.

Visible alignment data/training update - 18 November 2026: owner-supplied Roboflow archive audited; train/validation-only, two-class broad-label package built with hashed manifest and attribution, test excluded. Archive and prepared-package SHA-256, counts, source-version metadata mismatch, no-patient-ID limitation, and public-image privacy limitation are in `docs/reports/alignment/DENTALMATES_VISIBLE_DATASET_AUDIT_2026-11-18.md`. Kaggle public dataset `trihuynhviprovcl/dentalselfie-visible-alignment-v2` version 1 uploaded successfully (~722 MB). Created English, stepwise notebooks 16.17 (YOLO11n) and 16.18 (YOLO11s); both public kernels accepted and were QUEUED at last check. 16.19 cross-view transfer was corrected to transfer non-head weights only and retain a fresh Detect head because the source and target class schemas differ; push is waiting because this account has a two-session GPU limit. Once a run slot frees, push 16.19. Do not present broad source labels as clinician-defined diastema/crowding or claim phone accuracy; owner phone probe remains non-evaluable.

Kaggle debugging update - 18 November 2026: original YOLO11n/YOLO11s failed before training because Kaggle expands the uploaded ZIP into dataset files; corrected notebook finds `manifest.csv`. First retry also failed before training because Kaggle input is read-only; corrected notebook writes the runtime YAML under `/kaggle/working`. Kaggle rejected one retry for title >50 chars; subsequent short-slug YOLO11n r2 was accepted and RUNNING (integrity verification cell, no epochs reported yet). YOLO11s original short-ID run remains QUEUED and still has the read-only-YAML code, so it is expected to fail; then submit corrected YOLO11s r2. No model results exist yet. Keep third transfer kernel pending until a GPU session slot is available.

Kaggle correction update - 18 November 2026: confirmed YOLO11s v1 failed at the read-only `/kaggle/input/.../data.yaml` write. The YOLO11n r2 full-file hashing attempt was cancelled before training due to slow mounted-filesystem reads. Integrity check now validates exact manifest SHA, split inventory, source-group disjointness, plus eight deterministic image/label hashes per split. This passed in YOLO11n r3; logs show two Tesla T4s and dataset label scanning, so training is progressing toward epoch 1. Matched YOLO11s r2 is accepted and RUNNING. No scores yet. Transfer notebook is ready to submit once a GPU slot opens.

Visible alignment baseline results collected - 18 November 2026: both corrected YOLO11n r3 and YOLO11s r2 completed training and saved usable best/last checkpoints, results.csv, curves, confusion matrices and validation panels. Notebook post-training bookkeeping failed because `model.train()` returned None and cell 6 dereferenced `result.save_dir`; separate final-checkpoint validation therefore did not run. Extracted best source-validation metrics from results.csv: YOLO11n best epoch 37/46, P 50.47%, R 41.43%, mAP50 41.30%, mAP50-95 18.31%, 1.751 h. YOLO11s best 24/32, P 50.21%, R 46.62%, mAP50 44.09%, mAP50-95 20.85%, 1.435 h. Both best.pt files load locally and have expected broad source class names. Artifacts and hashes in `data/runs/alignment_visible_yolo11n_r3/`, `data/runs/alignment_visible_yolo11s_r2/`, `data/runs/alignment_visible_results_2026-11-18.json`; report `docs/reports/alignment/VISIBLE_ALIGNMENT_RESULTS_2026-11-18.md`. Fixed notebook run-directory handling locally; no new training started. Scores are weak source-validation baselines, not phone/clinical performance. Next collect final-checkpoint validation and class-specific AP without opening test, then launch cross-view transfer when GPU slot is free.

## Expanded external source search - 18 November 2026

Searched Roboflow Universe, Kaggle (CLI metadata search), Hugging Face, GitHub, Zenodo, and recent dental imaging papers for replacement data with the current spacing/crowding target. Direct detection candidates include Roboflow `crowded-teeth-fipdz` (1,064 images, one `Crowded` class), GigiKita `discloration and 6 cases` (7,948 images including `crowded`), `caries_crowded_calculus` (2,730 images including `crowded`), `Crowded` v2 (1,167 images including `crowded`), `dental app` (167 images currently listed; includes `diastema`, `spacing`, `misaligned teeth`, with historical version/model counts that differ), `teeth_gap` (314 images, `spaced` and `misaligned`), and `oral-disease-union` (1,471 images, includes `dentalCrowding`). All list CC BY 4.0 on Roboflow, but most have no provenance, label instructions, patient IDs, or documented image protocol. A 10,957-image Roboflow Dental Dataset also includes `tooth gap` and `mal aligned tooth`, but those categories do not establish diastema/crowding semantics. GigiKita sets may overlap; do not combine before deduplication. These are candidates only; no data were downloaded or added, no model was trained, and the test split was not opened.

Broader academic sources now include Bite2Text/IOP-Compass (1,000 patients / 5,000 standardized intraoral photos; crowding/spacing appear in clinician-authored reports, while IOP-Compass provides tooth masks and patient-disjoint splits), MetaDent (60,669 images; 2,588 semi-structured reviewed samples; CC BY-NC 4.0), and COde (50,000 photos with clinical records; CC BY 4.0). They do not provide exact target bounding boxes, so they are not drop-in detector training data. Kaggle CLI searches returned no new independent crowding/spacing dataset.

Frozen export metadata audit: `crowded-teeth-fipdz` v1 contains 1,064 images (801/147/116 train/valid/test); GigiKita `discloration and 6 cases` v1 contains 7,933 (5,559/1,584/790), while project overview says 7,948; `dental app` v8 contains 167 (117/30/20) and has no preprocessing/augmentation. v7 is 401 but applies auto-contrast and train augmentation, so v8 is the cleaner fixed candidate. `teeth_gap` v1 contains 314 (249/45/20) and remaps one class. Exact metadata and unresolved source/box rules are in `docs/reports/alignment/PUBLIC_CROWDING_DATA_RESEARCH_2026-11-18.md`.

External archive access blocker: a HEAD request to the public GigiKita v1 download endpoint returned HTTP 403; no Roboflow key is configured, and the open browser session has no Roboflow tab. No candidate archive was downloaded. User asked to be guided if their action is required. Next required user action: download the three frozen Roboflow exports and place the ZIPs in `data/inbox/external_alignment/`; after arrival, verify and audit train/valid only. Do not inspect candidate test splits. No new training started.

External candidate intake update - 18 November 2026: user supplied all three Roboflow YOLO ZIPs; moved them (not copied) from Downloads into immutable `data/raw/alignment_external/<source>/original.zip`, SHA256 verified after move. Executed local train/validation-only audit and stepwise notebook `notebooks/alignment/16_20_external_candidate_audit.ipynb`; implementation `src/scripts/audit_external_alignment_candidates.py`. All 8,238 train/validation images decoded, paired to labels, and had zero invalid class indices/geometry after correctly parsing both YOLO box and polygon rows. Test members were counted only from ZIP directory metadata; test bytes were not opened/extracted. SHA256 found zero exact cross-source or existing-project overlaps. Equal-dHash review found 625 GigiKita/FIPDZ cross-source groups, 203 crossing train/validation across sources, and 81 within-source train/validation groups; reviewed contact sheets show repeated/near-repeated scenes. Do not merge sources or use frozen validation for a combined score. Dental App v8 has only 2 validation diastema boxes and 5 spacing boxes. Full counts, attribution, hashes, caveats and overlays: `docs/reports/alignment/EXTERNAL_ALIGNMENT_CANDIDATE_AUDIT_2026-11-18.md`. No Kaggle upload, GPU training, test access or model metric was produced. Next: create a duplicate-aware, source-specific split/manifest and confirm the source box unit before any training/publication.



## Kaggle run check - 24 November 2026, 20:33 UTC

- `hngphc73/ds-spacing-train-add-on-ablation` v2 and `hngphc73/ds-spacing-screened-add-on-ablation` v1 are both `RUNNING`. The 20-minute quota check decreased GPU remaining from 15.26 h to 14.57 h; current account quota is 14.57 GPU h (refresh 28 November). CLI status returned no log or metric content. Both runs are about 160 minutes old.
- No duplicate, restart, or new submission was made. Keep the prepared 16.70 context-crop comparison staged until one of the two T4 x2 sessions completes; collect both paired outputs before selecting the next run.
- Next poll no earlier than 20:53 UTC.


## Kaggle run check - 24 November 2026, 20:53 UTC

- Both `hngphc73/ds-spacing-train-add-on-ablation` v2 and `hngphc73/ds-spacing-screened-add-on-ablation` v1 remain `RUNNING` after about 180 minutes. The CLI still exposes no log content, output artifacts, or metrics. GPU quota is 13.87 h remaining, down 0.70 h since 20:33, confirming both sessions continue consuming resources.
- No duplicate or replacement run was started. Next status check: 21:13 UTC.


## Kaggle run check - 24 November 2026, 21:15 UTC

- Both hngphc73 spacing add-on kernels remain RUNNING at about 200 minutes. Logs, outputs and metrics remain unavailable through CLI while running. GPU quota is 13.17 h, down 0.70 h since 20:53.
- No duplicate or restart. Next check 21:35 UTC.


## Kaggle run check - 24 November 2026, 21:37 UTC

- Both spacing add-on kernels remain RUNNING at about 220 minutes. CLI exposes no logs, output artifacts, or metrics yet. GPU quota remaining is 12.45 h, down 0.72 h since 21:15.
- No duplicate or restart. Next check: 21:57 UTC.


## Kaggle run check - 24 November 2026, 21:58 UTC

- Both add-on kernels remain RUNNING after about 240 minutes. The notebook launches two matched 60-epoch arms concurrently on separate T4 devices, with a five-hour epoch-boundary guard; quota confirms both sessions active. CLI still returns no logs or output artifacts. Remaining GPU quota: 11.76 h, down 0.69 h since 21:37.
- No duplicates or replacements. Next check 22:18 UTC.


## Kaggle run check - 24 November 2026, 22:18 UTC

- Both data-add-on kernels remain RUNNING after about 265 minutes. CLI exposes no logs or artifacts yet. GPU quota remaining is 11.06 h, down 0.70 h since 21:58.
- No duplicate or replacement runs. Next check 22:38 UTC.


## Spacing data add-on collected; context crop launched - 24 November 2026, 22:40 UTC

- 16.67 v2 completed; the raw 119-image add-on reduced primary AP50/AP50-95 from 60.68/24.29 to 57.29/23.46 and sensitivity from 60.33/24.10 to 56.99/23.35. The project-only control exactly reproduced its prior NWD metrics. Hash-verified artifacts and results are under data/runs/spacing_train_addon_ablation_20261123/; report: docs/reports/alignment/SPACING_RAW_ADDON_ABLATION_RESULTS_2026-11-24.md.
- 16.72 screened add-on v1 remains RUNNING. 16.70 context-crop v1 was pushed and is RUNNING, using the slot released by 16.67.
- Before submission, fixed 16.70 to match the actual Kaggle input layout (flattened files, not a ZIP). The Kaggle train-only manifest hash matches the local source package manifest exactly; all 572 image/label entries are pinned by per-file hashes in the notebook. The revised notebook compiles; all code cells pass syntax compilation.
- Last quota check before 16.70 launch: 10.63 GPU h remaining. Do not infer current quota; next poll 22:59 UTC.


## Spacing add-on results and two active experiments - 24 November 2026, 23:23 UTC

- 16.72 screened external add-on v1 completed. Primary mAP50/mAP50-95 was 58.13/24.03 versus control 60.68/24.29; recall fell 6.04 pp. Sensitivity was 57.70/23.94 versus 60.33/24.10; recall fell 7.04 pp. It is not promoted. Hash-verified output: data/runs/spacing_screened_addon_ablation_20261123/; report: docs/reports/alignment/SPACING_SCREENED_ADDON_ABLATION_RESULTS_2026-11-24.md.
- 16.70 context-crop v1 remains RUNNING. 16.73 negative-filter v1 was pushed into the slot released by 16.72 and is RUNNING. Both use the fixed cohorts.
- The 16.73 rule excludes 2,265 train images with zero spacing boxes and at least one malposition box; all 8,223 spacing boxes and positive train images are retained. Labels are unchanged.
- Last quota check was 10.23 GPU h at 23:11 UTC before the 16.73 launch. Next poll: 23:31 UTC.

## Two spacing GPU experiments - 24 November 2026, 23:32 UTC

- Kaggle kernels 16.70 context-crop v1 and 16.73 negative-filter v1 both remain RUNNING. GPU quota is 9.72 h, down from 10.23 h at 23:11. No outputs or metrics are available yet.
- Both sessions are distinct matched data experiments on hngphc73. No duplicate/restart. Next check: 23:52 UTC.


## Two spacing GPU experiments - 24 November 2026, 23:53 UTC

- 16.70 context-crop v1 and 16.73 negative-filter v1 both remain RUNNING. Quota: 9.02 GPU h remaining, down 0.70 h since 23:32. No metrics or output artifacts yet.
- Keep both sessions unchanged. Next check 00:13 UTC.


## Two spacing GPU experiments - 24 November 2026, 00:14 UTC

- 16.70 context-crop v1 and 16.73 negative-filter v1 both remain RUNNING. Quota: 8.33 GPU h remaining, down 0.69 h since 23:53 UTC. No metrics or outputs yet.
- Next check 00:34 UTC; keep both kernel versions unchanged.


## Two spacing GPU experiments - 24 November 2026, 00:34 UTC

- Both 16.70 and 16.73 remain RUNNING. Remaining GPU quota is 7.65 h, down 0.68 h since 00:14. No metrics or outputs yet.
- Next check 00:54 UTC.


## Two spacing GPU experiments - 24 November 2026, 00:55 UTC

- 16.70 and 16.73 remain RUNNING. GPU quota is 6.96 h, down 0.69 h since 00:34. No logs/output metrics accessible yet.
- Next check 01:15 UTC; no restarts.


## Two spacing GPU experiments - 24 November 2026, 01:15 UTC

- 16.70 and 16.73 remain RUNNING. Remaining GPU quota: 6.28 h, down 0.68 h since 00:55. No output/metrics exposed yet.
- Next check 01:35 UTC.


## Two spacing GPU experiments - 24 November 2026, 01:36 UTC

- Both 16.70 and 16.73 remain RUNNING; quota is 5.60 GPU h, down 0.68 h since 01:15. No metrics available.
- Next check 01:56 UTC.


## Two spacing GPU experiments - 24 November 2026, 01:56 UTC

- Both runs remain RUNNING. Quota is 4.91 GPU h, down 0.69 h since 01:36. No output artifacts or metrics yet.
- Next check 02:17 UTC.


## Two spacing GPU experiments - 24 November 2026, 02:17 UTC

- Both 16.70 and 16.73 remain RUNNING at about 3–4 h. Quota is 4.23 GPU h, down 0.68 h since 01:56. No results yet.
- Next status check 02:37 UTC.


## Two spacing GPU experiments - 24 November 2026, 02:37 UTC

- Both runs are still RUNNING, elapsed approximately 4 h for 16.70 and 3.5 h for 16.73. Quota remaining is 3.55 GPU h, down 0.68 h since 02:17. No outputs exposed yet.
- Next poll 02:58 UTC.


## Two spacing GPU experiments - 24 November 2026, 02:58 UTC

- Both kernels remain RUNNING after more than 4 h / 3.75 h. Remaining GPU quota is 2.86 h, down 0.69 h since 02:37. The notebook worker has a five-hour epoch-boundary guard; no failure signal is available through CLI.
- Next check 03:18 UTC.


## Two spacing GPU experiments - 24 November 2026, 03:19 UTC

- Both runs remain RUNNING; 16.70 has run about 4 h 40 min, 16.73 about 4 h. Quota is 2.17 GPU h, down 0.69 h since 02:58. Both still have time before the five-hour worker guard.
- Next poll 03:39 UTC.


## Context-crop experiment collected; negative filter still running - 24 November 2026, 03:40 UTC

- 16.70 v1 is COMPLETE. Context crops beat the NWD control on primary mAP50/mAP50-95: 62.29/24.75 vs 60.68/24.29 (+1.61/+0.46 pp). Sensitivity: 62.11/24.67 vs 60.33/24.10 (+1.78/+0.57 pp). Recall fell 1.86/1.87 pp, just beyond the 1.5 pp promotion limit; retain the control as official, report crop arm as promising but not promoted. Report: docs/reports/alignment/SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md.
- Both best checkpoint hashes and result JSONs match the pinned comparison. Core data, logs, crop manifests and duplicate-review evidence are stored under data/runs/spacing_context_crop_ablation_20261123/.
- 16.73 negative-filter v1 remains RUNNING. Quota at 03:39 UTC was 1.55 GPU h; next poll 03:59 UTC. No third run launched.

## On-device inference auto-save - 26 November 2026

- The Android scanner now saves each successfully completed grouped inference locally without requiring a separate Save action. The saved record includes the JPEG, selected group, model IDs, normalized boxes, scores and timestamp. Reopening history displays the stored result; deleting history removes its image and annotation record.
- Verified on the Android 15 `DentalSelfie_API35` emulator after correcting the AVD system image path. Installed the rebuilt APK, opened the native scanner, selected `01_visible_caries.jpg`, and observed offline inference from the caries and calculus models (2 marked regions). The status changed to “Đã phân tích và lưu riêng trên thiết bị”. Reopened local history and verified one record with two boxes in app-private SharedPreferences and the image file stored in app-private files.
- This verifies the scanner's real local inference/history flow. The Patient/Dentist/Reception/Manager WebView still uses synthetic browser-local demo cases and is not yet backed by the native store.

## WebView-to-native inference in the new UI - 26 November 2026

- Added a WebChrome file chooser for the packaged WebView and a JavaScript bridge that accepts the user-selected/captured photo, runs the selected native ONNX detector group, saves the source image and boxes in app-private storage, and returns normalized boxes with model labels/scores to React.
- The new patient photo-check screen now uses the actual photo picker/camera capture input in the Android APK. The browser-only web demo keeps its sample flow.
- Rebuilt and installed the APK on Android 15 emulator. Selected a real oral photo from the emulator gallery; the new React result screen displayed the selected image and two model boxes (calculus 31%, caries 87%), and reported local save. The Android history contains the saved inference record.
- Remaining integration: make these inference records appear as real patient cases in the new Dentist/Reception local workflow; current clinic case state remains sample/localStorage data and is not yet joined to native inference history.

## Local scan inbox for dentist - 26 November 2026

- Extended the Android WebView bridge with a read-only local scan listing. It returns records, timestamps, saved image data and normalized detector boxes from app-private storage.
- The new Dentist review queue now shows locally analyzed patient photos, model labels/scores and boxes. Dentist notes are persisted in WebView localStorage on this device.
- Web demo TypeScript/Vite build passes; rebuilt Android debug APK successfully. Emulator runtime verification of the new dentist inbox is still pending.

## Dentist inbox runtime verification - 26 November 2026

- Installed the latest APK on `DentalSelfie_API35` (Android 15), switched to Dentist and confirmed the local scan inbox loads the previously saved scan, photo, normalized boxes and scores from the native app-private store.
- Runtime screenshot: `.venv/work/dentist-local-inbox.png`. This confirms the WebView-to-native scan listing works after a cold app restart/reinstall. Note editing is implemented with localStorage but was not yet exercised through a reload in this pass.

## Final submission review - 29 November 2026
Reconciled five detector metrics and the exploratory ROI result with archived evaluator outputs. Appendix D records the notebook and evaluation view. The refreshed final_thesis_report package has 36 figures and an 87-page A4 Word-exported PDF. The research sign-off covers source validation and emulator verification. Next action: submit the reviewed PDF to the supervisor.

## Dental spacing conference paper draft
The English IEEE A4 draft is in paper/output/ with two figures and one results table. It uses archived notebook 16.64 v2 and 16.70 v1 results. Next action: supervisor review of the study framing and author block.

## Expanded IEEE paper for supervisor review
The revised spacing paper in paper/output/ spans five A4 pages with five figures and two tables. A local prediction diagnostic verified the archived CIoU and CIoU-NWD checkpoints and validation labels before rendering three matched tooth-area examples. Main metrics are the archived development-validation results. Next action: supervisor review and confirmation of author order.

## IEEE-style review of the spacing manuscript
The paper/output Word and PDF contain the revised six-page IEEE-format supervisor draft. All main detector scores now trace directly to the hash-checked Kaggle output JSON files. The audit in paper/REVIEW_AUDIT.md records the distinct checkpoints, operating-point definition, citation checks and regenerated prediction pairs. Next action: supervisor review and author confirmation.

**2 December 2026.** Rebuilt the supervisor-returned IC2IT spacing draft with the marked corresponding author and three supervisor-selected citations. Removed one of our less task-aligned references and its sentence so the final bibliography fits on page 9. The paper is again nine A4 pages.

## Dataset atlas

[00_dataset_atlas](../notebooks/00_dataset_atlas.ipynb) executed and validated with eight embedded figures. No shared recorded train/validation group IDs in D1, D2, GigiKita or filtered spacing. Patient independence remains unverified. For rehearsal, compare the two calculus domains in section 03 before showing detector results.

## RAG defense update

[88-slide Vietnamese edition](../defense_slides/output/DentalSelfie_Defense_VI_E11_RAG.pptx) rendered in PowerPoint. Rehearse the offline versus online distinction on 29 and the worked retrieval example on 85–88. Chat checks are software tests only.

## Single-slide introduction

Captured DentalSelfie_API35 home and a saved example in defense_slides/assets/intro-{home,result}.png for the new one-slide presentation. Keep the historical result distinct from fresh inference. Await the next requested slide.

## Revised introduction for the defense

The 13-slide opening in the E11 presentation uses new Android API 35 screenshots and the current shared web UI for the retrieval example. Source captures are under defense_slides/assets/overview. Offline scans returned a caries box and a spacing box on two examples. AI review showed one candidate at 25 percent and two at 7 percent. No live Gemini request was made. For rehearsal, distinguish local photo review from a separate appointment request.

## Dataset introduction

Slides 14–18 of the live E11 presentation use notebook 00 outputs. The calculus slide reconciles notebook 14.47 retained groups with box counts, 287 train images and 1,344 boxes before replication. Rehearse the distinction between repeated scenes and broad spacing labels.

Local E11_Intro_PTIT.pptx restores the PTIT logo on the 18-slide introduction. Spaces access unavailable. Next discussion covers caries and calculus.
E11_Intro_Classic.pptx retains the 18 slides and restores the original white cover with the app icon beside the title. Use this local edition for rehearsal.
E11_Intro_IC2IT_2027.pptx adds slide 19, a 20-second manuscript highlight based on Table 2 (477 validation images). Rehearse using its speaker notes. No acceptance claim.

## E11 defense presentation

The [Vietnamese deck](../defense_slides/output/E11_Intro_IC2IT_2027.pptx) now has 20 slides. Slides 14 and 15 cover the spacing manuscript and the matched development comparison before the five datasets. PowerPoint rendered all slides without text overflow and retained table edits on a disposable copy. The [build guide](../defense_slides/README.md) describes the shared layout and language files. Next rehearse the speaker notes on slides 14 and 15, including the recall tradeoff and handoff to slide 16.
The prior 19-slide edition (retired) was rebuilt from the retained source. Keep it separate from the active presentation.
The [full Vietnamese RAG defense](../defense_slides/output/DentalSelfie_Defense_VI_E11_RAG.pptx) was rebuilt separately from local sources. Preserve both editions. Review the full deck before the defense.
The separated defense_slides/code/rag88 and intro20 packages rebuilt from a clean Git snapshot. Text, notes and chart values matched both reference presentations. Next use the edition-specific build commands in defense_slides/README.md.
Intro slides 14–15 now distinguish training-only NWD from mobile inference. PowerPoint rendered all 20 slides. Next rehearse the checkpoint comparison at separate F1 operating points.
The intro20 source now builds 23 slides. Slides 21–23 compare image counts, target presence and label structure against notebook 00. PowerPoint rendered all 23. Next rehearse the distinction between missing annotations and negative cases.
Slide 21 now names each dataset alongside its counts. Next review the source breakdown during rehearsal.
Slides 24–33 cover the caries and calculus experiments by Nguyen Viet Anh. Rendered 33 slides and verified speaker notes for all ten additions. Next rehearse the tradeoffs at fixed confidence and across calculus validation views.
The current introduction includes 43 slides with the gingival section on 34–43. PowerPoint rendered all pages. Next rehearse the handoff to the alignment experiments, keeping D2 region detection and MIO image alerts separate.
The current 37-slide talk condenses the gum section to four slides. Next rehearse the shift from grading to localization.
The current deck includes six alignment slides on pages 38–43. PowerPoint rendered all 43 slides and the six new speaker notes were verified. Next rehearse why the 576 px crowding model and the 60.68% spacing model were retained.
Five one-image detector probes added to the 48-slide defense. PowerPoint rendered all slides without overflow. Next rehearse the distinction between activation magnitude and causal evidence.
The introduction now has 53 slides. Weight initialization diagrams are on pages 27, 35, 40, 45 and 50. Next rehearse the distinction between transferring weights and generating pseudo-labels.
The five initialization diagrams now use branching connectors. All 53 slides rendered. Next rehearse the parallel model paths.
Mobile slides 54–58 now distinguish CPU timing from Android emulator screenshots. Next benchmark the same inputs on ARM64 hardware.
The current deck has 58 original slides plus 12 title-only section dividers. PowerPoint rendered 70 pages. Next rehearse speaker transitions.

The 77-slide edition includes the RAG section on slides 71–77. Verified two local retrieval traces and five chat tests. Next, rehearse the Evidence walkthrough.
The 80-slide edition covers RAG on slides 71–80. All 33 English/Vietnamese page texts and URLs matched the TypeScript library across 14 PDF briefs. Next, rehearse the distinction between retrieval relevance and clinical evidence on slides 74 and 79.
The Vietnamese defense now has 90 slides. PowerPoint rendered the closing section (81–90). Slide 86 reports an Android 15 emulator example only. Next, rehearse the on-device demo from slide 88 with an approved image.
The 90-slide edition now places the live demo on slide 17 between the last clinic screenshot and the research section. Next, rehearse the transition from the demo into the spacing study.
Added defense_slides/HUYNH_HUU_TRI_HOC_BAO_VE.md for the 90-slide Vietnamese defense. Checked the slide order and all 21 links and image references. Next, rehearse slide 17 and explain the matched versus selected-checkpoint comparisons on slides 58 and 64.
Restored the full 90-slide Vietnamese defense and original build path. The demo with notes remains at slide 17. Next, rehearse using the matching 90-slide study guide.
Rendered IOP 909 tooth contours and Dental v1 validation box in report/figure/IOP_Dental_compare.png. Next, use the comparison to explain slide 60.
Slide 60 and the study guide now show IOP vs Dental v1. Verified the 90-slide file in PowerPoint after replacing only slide 60 and its notes. Check chart validator compatibility before rebuilding the entire deck.

Slide 57 now covers five possible crowding cues in Vietnamese and English. Verified the PowerPoint rendering. Next, rehearse the distinction between visual cues and annotation classes.

## Frozen source tests opened for five detectors

User-authorized local inference completed for nine source cohorts plus nine sensitivity checks. See [results and reproduction](reports/heldout/README.md). No retraining. These test views have now been read and must not guide tuning. Next obtain independent, labeled full-mouth calculus photos with documented patient separation.
The 92-slide Vietnamese defense now includes the five-model test comparison and screening sensitivity on slides 66–67. Verified in PowerPoint. Next rehearse the handoff to mobile optimization on slide 68.
Slide 67 now summarizes screening qualitatively. Full metrics remain in docs/reports/heldout/comparison.csv. Next verify patient-separated data.
Slides 72–73 clarify desktop model medians and single-run emulator timings. No connected ADB device. Next benchmark repeated scans on ARM64 hardware.
English PTIT Form 11 summary exported to final_thesis_report/en/summary in DOCX and PDF. Word rendered 15 A4 pages. Next print three PDF copies for the committee after checking the class entry against the roster.
Form 11 uses black headings and monochrome table styling. RAG appears on page 13. Print the 15-page PDF for review.
Created a separate 92-slide English PowerPoint and English notes in defense_slides/output/E11_Intro_IC2IT_2027_EN.pptx. English build and QA scripts live in defense_slides/code/english92. The Vietnamese source remains unchanged. Next rehearse with the original bilingual app screenshots.
E11 defense reference index added in defense_slides/E11_PHAN_BIEN.md and .html. All local targets exist. Next check access to external Kaggle and Roboflow sources before presenting.

- Defense quick reference, section 6 (HTML and Markdown): verified WHO Vietnam figures and the US ADA survey. Next validate the proposed photo review workflow with local dentists.

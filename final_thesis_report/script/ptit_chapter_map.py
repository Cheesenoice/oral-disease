"""Select thesis evidence for the seven chapters of the PTIT edition."""

import re


def exhibit(source, number):
    match = re.search(rf'^!\[.*?\]\(.*?\)\n\*\*Figure {number}\. .*?\*\*$', source, re.M)
    return match.group()


def data_table(source, extract, title):
    return f'**Table 1. {title}.**\n' + extract(source, title)


def chapters(here, subsection, extract):
    source = (here / 'report.md').read_text(encoding='utf-8-sig')
    contents = {i: (here / f'chapters/{i:02d}.md').read_text(encoding='utf-8') for i in range(1, 10)}
    metrics = (here / 'references/metric_audit.md').read_text(encoding='utf-8')
    c = contents

    def fig(number):
        return exhibit(source, number)

    def data(chapter, title):
        return data_table(c[chapter], extract, title)

    def part(chapter, title, index=0):
        return subsection(c[chapter], title, index)

    def join(*blocks):
        return '\n\n'.join(block.strip() for block in blocks)

    return [
        ('Overview and theoretical foundations', [
            ('Research context and scope', join(
                c[1].split('### ', 1)[0].split('\n', 1)[1],
                fig(1),
                'Dental health and smile alignment are two routes through the same photographic workflow. '
                'Each specialist places boxes for one visible finding. The resulting region can be reopened '
                'in photo history or reviewed through the clinic workflow after the patient consents.')),
            ('Object detection and localization', join(
                'The detector predicts class confidence and a box in transformed image coordinates. '
                'Resizing and padding must be inverted before drawing a box on the patient photograph. '
                'YOLOv8n supplies the compact reference for the initial tasks and YOLO26n supplies a '
                'comparison on the same prepared data. Larger specialist variants were studied in later tracks.',
                'The spacing study varies the regression objective while retaining assignment, '
                'classification and initialization. Complete intersection over union (CIoU) includes '
                'overlap, center distance and aspect ratio terms. The hybrid adds normalized '
                'Wasserstein distance (NWD), whose scale is calibrated on training boxes.')),
            ('Region classification and pretrained features', join(
                'A region of interest (ROI) classifier receives a crop whose location is already known. '
                'The scratch CNN, scratch ResNet18 and ImageNet initialized ResNet18 controls distinguish '
                'architecture from initialization. The automated detector receives the full image, so its '
                'performance also depends on locating eligible regions.',
                fig(2),
                'Context fusion compares an inner crop with nearby tissue. Ordinal loss uses the order of '
                'appearance labels. DINOv3 experiments examine either a frozen encoder with a new prediction '
                'head or limited parameter updates to the encoder.')),
            ('Evaluation measures and interpretation', c[2].split('### ', 1)[0].split('\n', 1)[1]),
        ]),
        ('Data collection, exploration and preparation', [
            ('Source data and annotations', join(data(4, 'Fixed sources and provenance'),
                'The later calculus and alignment sources contain different image views and annotation conventions. '
                'An unannotated region can reflect missing coverage. The preparation preserves source '
                'provenance and avoids assuming that a missing annotation for another condition is a negative.')),
            ('Integrity audit and fixed splits', join(fig(11), fig(12), data(4, 'Locked splits and observation units'),
                'Exact duplicates and likely repeated scenes were inspected before split comparisons. '
                'Derived crops inherit the parent image membership. Keep the source test reserved and report '
                'the actual grouping unit where patient identifiers are unavailable.')),
            ('Box geometry, crop context and preprocessing', join(
                part(4, 'Bounding boxes: converting labels into pixels'), fig(16),
                'Source normalized box centers and extents are mapped to pixel bounds before extracting '
                'the crop. Context padding extends the field of view. Comparing original-source and prepared '
                'images helps determine whether upsampling is recovering actual visual detail.', fig(18),
                data(4, 'Training augmentation: flipping, rotating and changing appearance'),
                'Tensor conversion preserves RGB channel order. The fixed ImageNet normalization constants '
                'match the pretrained classification recipe. Validation data follow deterministic geometry.')),
            ('Calculus data and repeated scenes', join(part(4, 'Calculus data preparation', 0),
                                                       part(4, 'Calculus data preparation', 1))),
            ('Crowding and spacing data', join(part(4, 'Crowding data preparation', 0),
                                               part(4, 'Crowding data preparation', 1),
                                               part(4, 'Spacing data preparation', 0),
                                               part(4, 'Spacing data preparation', 1))),
        ]),
        ('Baseline models and experimental protocol', [
            ('Matched validation design', c[5].split('\n', 1)[1]),
            ('Compact YOLO baselines for caries', join(part(6, 'Caries experiments'),
                part(6, 'Caries evaluation').replace(fig(27), ''),
                '![Source annotation and two saved-weight caries predictions](../progress_report_02/figure/06_caries_demo.png)')),
            ('CNN and ResNet18 controls for known gingival regions', join(
                part(2, 'Baseline 1: a CNN built from scratch'),
                part(2, 'Baselines 2 and 3: ResNet18, scratch versus ImageNet').replace(fig(2), ''),
                'The scratch CNN reached 48.32% macro-F1 and had zero recall for the no-visible class. '
                'Scratch ResNet18 reached 55.42% macro-F1. These scores describe one known-crop '
                'classification study. The dedicated full-image gingival localization experiments are described in Chapter 4.')),
        ]),
        ('Specialist models and controlled improvements', [
            ('Gingival appearance and region localization', join(fig(27),
                part(6, 'Gingiva evaluation').replace(fig(29), ''),
                'Context and ordinal variants did not establish a gain over the initialization control. '
                'Original-resolution crops and class-balanced cross entropy produced the selected ROI result. '
                'The best archived frozen probes reached 50.08% macro-F1 for ResNet18 and 47.83% for DINOv3 '
                'in 09.3 v3. Subsequent frozen patch pooling and partial adaptation provided additional '
                'comparisons. The binary region detector has its own target, annotations and evaluation.')),
            ('Calculus across close-ups and full photographs', join(fig(29), part(6, 'Calculus experiments'),
                part(6, 'Calculus evaluation').split('#### Reproduce', 1)[0])),
            ('Crowding and screened external training images', join(
                'The GigiKita YOLO11s baseline reached 67.26% mAP50. The next YOLO26s reference reached '
                '68.75%. Notebook 16.42 then added screened FIPDZ training data and preserved the same primary '
                'validation membership. Notebook 16.44 compared the primary and secondary views. '
                'Multi-scale and weighted-box-fusion experiments studied separate training and inference changes.',
                part(6, 'Crowding evaluation'))),
            ('Spacing and narrow-box localization', join(
                'Notebook 16.64 compared matched YOLO26s arms using native CIoU and the hybrid '
                'CIoU–NWD loss. The distance scale of 17.79 pixels came from the training annotations. '
                'Notebook 16.70 retained the hybrid and added 536 reviewed external context crops containing 662 boxes. '
                'The addition changed the training input while the primary validation membership stayed fixed.',
                fig(31), part(6, 'Spacing evaluation').split('![Detector metrics', 1)[0])),
        ]),
        ('Android implementation and offline deployment', [
            ('Application architecture and patient flow', join(fig(10),
                data(3, 'Android architecture and operation'),
                'The patient chooses a group and submits a camera or gallery image. The bundled runtime '
                'runs each selected specialist and maps normalized boxes to the same captured image. '
                'The result can be reopened from private local photo history.')),
            ('Model export and checkpoint traceability', join(
                c[7].split('### ', 1)[0].split('\n', 1)[1],
                'The Android manifest records deployed checkpoints. The gingival graph uses the '
                'weak-balanced detector and the crowding graph uses the multi-scale variant '
                '(69.80% mAP50 and 32.92% mAP50–95 on the primary GigiKita view). Match any quoted score '
                'to the relevant research or deployment checkpoint.')),
            ('Quantization experiment and retained FP32 configuration', join(
                'The static QDQ experiment used signed symmetric INT8, per-channel convolution weights '
                'and train-only MinMax calibration. Five approved demo photos were held out for an '
                'output comparison and desktop timing.',
                data(7, 'Results'),
                'Graph size fell by roughly 69–73%. Several candidates changed detection counts and '
                'most increased desktop CPU median latency. The deployment retained FP32. '
                'Target-phone measurements and fixed-validation comparisons are needed for an INT8 release.')),
        ]),
        ('System verification and clinic workflow', [
            ('Offline inference on the Android emulator', join(data(8, 'Two patient choices run their complete groups'),
                'An Android 15 x86_64 emulator used bundled ONNX assets with Wi-Fi disabled and without '
                'the clinic API or ADB reverse port. Both routes returned marked regions. '
                'The ARM64 APK is the phone build. The recorded timings describe this emulator only.')),
            ('Patient consent and clinic review', join(
                'The separate LAN prototype uses a FastAPI service, local SQLite and a dentist and reception '
                'portal. The verification run submitted an approved demo photo with a spacing suggestion after consent. '
                'The service re-encoded the upload and removed EXIF metadata. A dentist reply and proposed '
                'appointment reached the patient and the patient confirmed the slot.',
                'The staff updates for that run were exercised through the API paths used by the portal. '
                'The portal has separate browser evidence recorded in docs/STATUS.md.')),
            ('Verification cases and evidence boundaries', join(
                '**Table 1. Recorded verification cases.**\n'
                '| Case | Setup and action | Observed result |\n'
                '|---|---|---|\n'
                '| Dental health offline | Android 15 emulator, Wi-Fi disabled, clinic service stopped | Caries and calculus boxes returned. All three specialists ran. |\n'
                '| Smile alignment offline | Same offline setup, alignment demo photograph | Spacing box returned. Both specialists ran. |\n'
                '| Consented clinic submission | Separate connected run, approved demo photo | Photo and normalized spacing box reached the clinic inbox. |\n'
                '| Appointment follow-up | Clinic proposed a time, patient reopened follow-up | Patient confirmed the appointment. The follow-up response contained no photo. |',
                'These observations are attributable to the recorded emulator and clinic verification. '
                'The model validation tables answer a different question because they quantify performance '
                'against source annotations on fixed cohorts. The deployment manifest records the exported '
                'model identities used to reproduce the application workflow.')),
            ('Acceptance evidence and outstanding measurements', join(data(8, 'Acceptance checklist'),
                'Capture and responsiveness should be measured on the target handset. Independent '
                'phone accuracy requires a consented evaluation cohort with reference annotations.',
                '![Android workflow diagram from the second progress report](../progress_report_02/figure/05_android.jpg)')),
        ]),
        ('Comparative results and discussion', [
            ('Selected results and their evaluation cohorts', join(
                '**Table 1. Selected source validation results.**\n' +
                '\n'.join(line for line in metrics.splitlines() if line.startswith('|')),
                fig(32),
                'The separate ROI classifier reached 57.40% macro-F1 and 69.11% accuracy across 1,920 crops. '
                'Its inputs have known locations, so its metrics answer a different question from detection AP.')),
            ('Contributions and limitations', join(
                'The project ties annotation review, fixed validation, experiment configuration, '
                'checkpoint recovery and offline export into a reproducible workflow. The comparison '
                'that retained CIoU–NWD shows how a recall guard can change model selection even when '
                'another arm achieves higher AP.',
                'Cohorts differ in annotation policy, prevalence, framing and overlap screening. In '
                'particular, the gingival localization cohort contains no fully annotation-negative '
                'images and the calculus close-up score differs substantially from its hard full-photo score. '
                'Repeated development selection and uncertain patient independence limit generalization.')),
            ('Future evaluation design', join(
                'Freeze the deployed model identities, inference thresholds and capture instructions. '
                'Collect and independently annotate a consented phone-photo cohort with positive and '
                'negative examples. Report predeclared capture strata, errors and operating-point metrics. '
                'Measure latency and memory on the target hardware.')),
        ]),
    ]

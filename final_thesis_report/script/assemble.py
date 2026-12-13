"""Assemble the acceptance report from the reviewed local research records."""
from pathlib import Path
import re
import shutil
import hashlib

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
FIG = HERE / 'figure'
figures = []
tables = []

def read(name):
    return (ROOT / name).read_text(encoding='utf-8-sig')

def figure(source, caption):
    path = source.resolve()
    path.relative_to(ROOT.resolve())
    name = f'{len(figures)+1:02d}_{path.name}'
    shutil.copyfile(path, FIG / name)
    label = f'Figure {len(figures)+1}. {caption}'
    figures.append((label, path.relative_to(ROOT).as_posix(), hashlib.sha256(path.read_bytes()).hexdigest()))
    return f'![{caption}](figure/{name})\n**{label}**\n'

def source(name, depth=0, label=None):
    path = ROOT / name
    content = read(name)
    lines = []
    fenced = False
    in_table = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith('```'):
            fenced = not fenced
            lines.append(line)
            continue
        if fenced:
            lines.append(line)
            continue
        if stripped.startswith('|') and not in_table:
            title = f'Table {len(tables)+1}. {label or name.rsplit("/",1)[-1].replace(".md","").replace("_"," ")}.'
            tables.append(title)
            lines.append(f'**{title}**')
        in_table = stripped.startswith('|')
        match = re.fullmatch(r'!\[(.*?)\]\((.*?)\)', stripped)
        if match:
            target = path.parent / match[2]
            if target.is_file():
                lines.append(figure(target, match[1] or 'Project evidence.'))
            continue
        if re.match(r'\*?\*?Figure\s+\d', stripped):
            continue
        if re.match(r'^#+ ', line):
            if not lines and depth == 2:
                lines.append('### ' + (label or line.lstrip('# ')))
            elif lines or depth == 2:
                lines.append('#### ' + line.lstrip('# '))
            continue
        line = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: m[0] if m[2].startswith('https://') else m[1], line)
        lines.append(line)
    return '\n'.join(lines).strip()

def write(location, body):
    (HERE / location).write_text(body.rstrip() + '\n', encoding='utf-8')

def chapter(num, title, body):
    text = f'## {num}. {title}\n\n{body}'
    write(f'chapters/{num:02d}.md', text)
    return text

def diagram(key, caption):
    path = ROOT / f'progress_report_02/figure/{key}'
    if not path.exists():
        path = ROOT / f'progress_report_01/figure/{key}'
    return figure(path, caption)

chapters = []
chapters.append(chapter(1, 'INTRODUCTION AND SCOPE', """DentalSelfie studies whether visible regions in oral photographs can be localized using small detectors and reviewed using an Android application that runs inference offline. The deployed workflow offers dental health and smile alignment. The experimental scope covers visible caries, gingival regions, calculus, crowding and spacing, plus an exploratory experiment on three-category gingival appearance grading from crops.

The project contributes a traceable protocol for transforming heterogeneous annotations into task-specific experiments, a record of controlled comparisons and unsuccessful alternatives, and a deployable prototype that preserves image coordinates for review. The validation cohorts were developed from particular sources and views. Independent patient and phone-domain performance require further measurements.

### 1.1 Research questions

1. Which annotations and source views support each target?
2. Which detector and data changes improve comparable validation outcomes?
3. How can the selected research artifacts be converted and exercised on Android?
4. What evidence is needed to extend source validation to real phone use?

""" + diagram('01_research_pipeline.png', 'Research workflow from the initial experimental phase.')))
tech = read('report/06_TECHNICAL_WALKTHROUGH.md')
def technical(a,b):
    tmp = tech[tech.index(f'## 6.{a} '):tech.index(f'## 6.{b} ')]
    # Preserve source location when resolving existing technical figures.
    chunks=[]
    for line in tmp.splitlines():
        m=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',line.strip())
        if m:
            path=ROOT/'report'/m[2]
            if path.is_file(): chunks.append(figure(path,m[1] or 'Technical illustration.'))
        elif not re.match(r'^\*?\*?Figure\s+\d',line.strip()):
            chunks.append(re.sub(r'^## (6\.\d+ )','### ',line))
    return '\n'.join(chunks)
chapters.append(chapter(2,'BACKGROUND AND RELATED METHODS', """Intersection over union is intersection area divided by union area. A detection can match a reference box only under the evaluator’s matching rule and required overlap. Precision measures the share of accepted detections that match reference objects. Recall measures the share of reference objects detected. AP summarizes precision across recall. mAP50 uses IoU 0.50 and mAP50–95 averages thresholds from 0.50 through 0.95. Classification macro-F1 gives every class equal weight by averaging the per-class harmonic means of precision and recall.

Residual networks provide a supervised baseline for region classification. DINOv3 provides pretrained visual representations for a downstream classifier. The project compares these approaches through frozen probing and partial adaptation. The spacing experiments evaluate CIoU–NWD for localization on narrow boxes, and the crowding experiments examine the effect of train-only external data and training scale. Detailed source and paper traceability accompanies the relevant experimental branches.

""" + technical(10,19)))
chapters.append(chapter(3,'SYSTEM REQUIREMENTS AND DESIGN', """The Android client must accept a photo from camera or gallery and run the relevant detectors without a network connection. It must report the result in source-image coordinates, keep local scan history and expose a deliberate action for sharing. Android packages the shared React interface and supplies the camera permission, inference and storage bridges. The separate clinic API and portal support a LAN demonstration with their own persistence and staff workflow. This distinction determines what can be accepted from emulator evidence.

""" + diagram('05_android.jpg','The two Android routes and local results workflow.') + '\n' + source('clinic-system/android-app/README.md',2,'Android architecture and operation')))
chapters.append(chapter(4,'DATASETS AND PREPARATION', diagram('02_data_split.png','Data audit and grouped split workflow.') + '\n' + source('report/01_DATA_AND_PROTOCOL.md',2,'Fixed source protocol') + '\n\n' + technical(5,10) + '\n\n' + '\n\n'.join(source(f.relative_to(ROOT).as_posix(),2,f'{label} data preparation') for label, folder in [('Calculus','03_calculus'),('Crowding','04_crowding'),('Spacing','05_spacing')] for f in sorted((ROOT/'report'/folder).glob('0[12]*/README.md')))))
chapters.append(chapter(5,'EXPERIMENTAL PROTOCOL', """A comparison begins by naming the dataset revision, split, evaluation view and unit of observation. The recorded training recipe and seed identify the run. Change the factor under study while holding the validation view fixed. Where a different evaluator was necessary, interpret the values within that comparison. Thresholded precision and recall characterize a particular operating point. AP characterizes performance over confidence thresholds. Detecting a region in a full image and assigning a grade to an already extracted crop are distinct tasks.

In repeated validation experiments, selecting models against one cohort can bias the final estimate. The held-out source tests remain reserved. Exact hashes and near-duplicate groups address known image overlap, with patient independence reported only when established by the source. The spacing recall gate is an example of a decision rule that was declared before assessing the candidate.

""" + figure(ROOT/'report/figure/supervisor_splits.png','Image counts from the original prepared split manifest.')))
parts=[]
for folder in ('01_caries','02_gingiva','03_calculus','04_crowding','05_spacing'):
    for f in sorted((ROOT/'report'/folder).glob('0[34]*/README.md')):
        parts.append(source(f.relative_to(ROOT).as_posix(),2,folder[3:].capitalize() + ' ' + ('experiments' if f.parent.name.startswith('03') else 'evaluation')))
chapters.append(chapter(6,'MODEL DEVELOPMENT AND RESULTS', diagram('03_model_progression.png','Model progression from the initial research phase.') + '\n' + '\n\n'.join(parts) + '\n\n' + figure(ROOT/'report/figure/supervisor_detectors.png','Detector metrics on their respective source-validation cohorts.') + '\n\n' + figure(ROOT/'report/figure/03_roi_results_and_minority_recall.png','Gingival crop classification and minority recall.')))
chapters.append(chapter(7,'IMPLEMENTATION AND DEPLOYMENT', """The build packages signed debug Android artifacts assembled with the five fixed-size FP32 model exports. The export receipts record source checkpoint hashes, model class names, input geometry and parity checks. The research archive remains the checkpoint source of record. The user selects a group. The local bridge runs each relevant specialist, maps results back to image coordinates and returns boxes for display. The camera workflow uses a captured frame for the result, including the mirrored orientation of the front preview.

A separate clinic workflow provides staff review and scheduling with shared demo data on a trusted local network. The on-device review workflow uses local records. The validation reported in this thesis distinguishes those paths and does not infer patient outcomes from API responses or screenshots.

### 7.1 Deployment artifacts

""" + source('docs/reports/android/INT8_QDQ_SCREEN_2026-11-25.md',2,'Quantization screening and retained FP32 deployment')))
chapters.append(chapter(8,'VERIFICATION AND ACCEPTANCE', source('docs/reports/android/ANDROID_EMULATOR_E2E_2026-11-25.md',2,'Recorded emulator verification') + """

### 8.2 Acceptance checklist

| Requirement | Evidence | State |
|---|---|---|
| Reproduce a selected validation run | Locked splits, notebook and receipt | Documented per task |
| Route both patient choices locally | Android 15 emulator | Demonstrated |
| Compare ONNX and source-model output | Export receipts on approved examples | Recorded parity check |
| Verify front and rear capture on target handset | Physical-device protocol | Pending documented measurements |
| Establish independent phone accuracy | Consented dataset with reference annotations | Pending evaluation |

For the committee demonstration, use approved demo photos. Open the Android patient interface, select dental health and import a photo. Inspect marked regions and open the result from local history. Repeat for smile alignment. If showing the separate LAN prototype, demonstrate the patient-safe handoff and staff review with demo records. Record the APK version, Android environment and example before each demonstration. The observed emulator route supports prototype acceptance, while a hardware-camera verification requires the target device."""))
chapters.append(chapter(9,'DISCUSSION AND CONCLUSION', """The project established reproducible research workflows across five visible targets and delivered a prototype capable of on-device image analysis. The strongest source validation is found in caries detection and annotated gingival-region localization. Gingival grading exposed the effect of class imbalance and calculus exposed a substantial change across camera views. Crowding demonstrated how train-only additions can be compared against a fixed reference. The spacing study showed the practical reason for judging gains in AP together with recall.

Clinical and patient-independent performance remains open. Sources differ in image view, completeness of annotation and grouping metadata. The final system therefore presents model-generated regions for review. A follow-up study should freeze input and inference settings, collect consented and independently annotated phone images, report separate capture conditions, record device latency and assess localization and false positives across subgroups."""))
appendices=[]
for title, paths in [
 ('APPENDIX A. REPRODUCTION AND CHECKPOINT PROVENANCE',['docs/FINAL_METRIC_SELECTION_2026-11-24.md']),
 ('APPENDIX B. NOTEBOOK REGISTER',[f'report/06_notebook_register/{x}.md' for x in ('shared','gingivitis','calculus','alignment')]),
 ('APPENDIX C. TRAINING AND EVALUATION PROCEDURES',['docs/TRAINING_PLAYBOOK.md']),
]:
    body = '## ' + title + '\n\n' + '\n\n'.join(source(p,2,Path(p).stem.capitalize().replace('_',' ')) for p in paths)
    write(f'appendices/{title[9]}.md',body)
    appendices.append(body)

# Add technical diagrams alongside the decisions they explain.
for idx, marker, stem, caption in [
    (5, '### Gingiva experiments', '06_roi_experiments', 'Controlled experiments on gingival appearance crops.'),
    (5, '### Calculus experiments', '07_calculus_views', 'Calculus evaluation across crop and full-image views.'),
    (5, '### Crowding experiments', '08_alignment_selection', 'Checkpoint selection for crowding and spacing on fixed validation views.'),
    (6, '### 7.1', '09_export_acceptance', 'Checkpoint export and acceptance checks for offline Android inference.'),
]:
    assert marker in chapters[idx], marker
    img = figure(HERE/'diagram_assets'/f'{stem}.png', caption)
    chapters[idx] = chapters[idx].replace(marker, img+'\n'+marker, 1)
appendices.append('## APPENDIX D. METRIC VERIFICATION\n\n' + source('final_thesis_report/references/metric_audit.md', 2, 'Archived evaluator outputs'))
from number_items import finalize
sections = [(f'chapters/{i:02}.md', x) for i,x in enumerate(chapters,1)]
sections += [(f'appendices/{chr(65+i)}.md', x) for i,x in enumerate(appendices)]
numbered = list(finalize(HERE, sections, figures, figure))
chapters = [x[0] for x in numbered[:9]]
appendices = [x[0] for x in numbered[9:]]
_, captions, tables, figures = numbered[-1]
front=read('progress_report_02/report.md').split('# INTRODUCTION')[0]
front=re.sub(r'## LIST OF FIGURES AND DIAGRAMS.*?## ABBREVIATIONS',lambda _: '## ABSTRACT\n\nDentalSelfie investigates visual oral findings with five specialist detectors and an Android prototype that executes inference locally. On their respective source-validation cohorts, caries localization reached 94.12% mAP50 on 327 images and gingival-region localization reached 95.45% on 160 images. The calculus detector achieved 81.11% on 127 close-up crops and 52.26% on 26 hard full photographs. Crowding reached 69.76% on 1,357 images. The selected spacing model reached 60.68% on 477 images. A candidate with higher AP lost more recall than the selection rule allowed. An exploratory three-class gingival crop classifier reached 57.40% macro-F1. The Android prototype demonstrated offline inference on an emulator. Independent phone-photo accuracy and target-handset performance remain open.\n\n## LIST OF FIGURES AND DIAGRAMS\n\n' + '\n'.join(captions) + '\n\n## LIST OF TABLES\n\nTable P.1. Team work plan.\n' + '\n'.join(tables) + '\n\n## ABBREVIATIONS',front,flags=re.S)
front=front.replace('SECOND PROGRESS REPORT','GRADUATION THESIS FINAL REPORT')
references=read('progress_report_02/report.md').split('## REFERENCES')[-1].strip()
references += '\n9. He et al. Deep Residual Learning for Image Recognition. CVPR, 2016. https://arxiv.org/abs/1512.03385\n10. Cao et al. Rank Consistent Ordinal Regression for Neural Networks. Pattern Recognition Letters, 2020. https://arxiv.org/abs/1901.07884\n11. Siméoni et al. DINOv3, 2025. https://arxiv.org/abs/2508.10104'
write('report.md',front+'\n# INTRODUCTION\n\nThis final acceptance report traces the project from source annotation through model selection and offline deployment.\n\n'+'\n\n'.join(chapters)+'\n\n## REFERENCES\n\n'+references+'\n\n'+'\n\n'.join(appendices))
write('references/figure_provenance.tsv','Caption\tSource\tSHA256\n'+'\n'.join('\t'.join(v) for v in figures))
print(f'{len(figures)} figures and {len(tables)} numbered evidence tables assembled.')


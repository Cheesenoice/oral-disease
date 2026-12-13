# DentalSelfie Final Thesis Acceptance Report

## PTIT undergraduate graduation project editions

The two current editions identify DentalSelfie as an undergraduate graduation project. The cover uses the title, topic, student and supervisor order shown in the [PTIT graduation project example](https://tel.ptit.edu.vn/wp-content/uploads/sites/24/2025/10/Mau-huong-dan-quyen-DA-TN.-doc.pdf) and the faculty and campus labels appropriate to this report. The PTIT example is published by Faculty of Telecommunications 1. The prior local Word template supplies the frame and Word layout. The report keeps the seven-chapter research progression of the BRCA example and the requested separate assignment sheet.

| Edition | Editable Word | PDF |
|---|---|---|
| English | [DOCX](output/DentalSelfie_PTIT_Report_EN.docx) | [49 pages](output/DentalSelfie_PTIT_Report_EN.pdf) |
| Vietnamese | [DOCX](output/DentalSelfie_PTIT_Report_VI.docx) | [74 pages](output/DentalSelfie_PTIT_Report_VI.pdf) |
| Separate task assignment sheet | [DOCX](output/DentalSelfie_Task_Assignment.docx) | [1 page](output/DentalSelfie_Task_Assignment.pdf) |

The Vietnamese task assignment sheet is a separate file. Both reports start their table of contents on physical page 3. Confirm the proposed individual responsibilities and fill in the assignment, due and signature dates before the supervisor signs. Both editions use enlarged layouts for five oral-photo montages.

The expanded Vietnamese edition combines [the report text](report_vi.md) with [the technical chapters and appendices](report_vi_technical.md). It covers preprocessing and feature extraction, detector and ROI classifier architectures, per-label experiments, Android export and local inference. The reproducibility appendix summarizes 12 notebook ranges by function and links to the Kaggle runs and checkpoint records. Chapter 6 embeds [nine screens captured on Android 15](figure/emulator_vietnamese/) from the camera, offline analysis, scan history and clinic workflows. The camera preview uses the emulator scene. The offline scans use two repository sample photos imported through the gallery.

The Word files have editable chapter headings and automatically generated contents, table and figure lists. The PDF cover uses a white page with the approved working frame. References follow the appendices.

The Vietnamese edition uses 14 [A4 flowcharts](figure/flowcharts_vi/) with Vietnamese labels, vertical reading order and parallel branches laid out across the text area. Regenerate the figures with `python final_thesis_report/script/ptit_flowcharts.py` using Pillow and the Windows Arial fonts, then rebuild the Vietnamese edition.

Chapters 4 and 5 include eight [English-language experimental figures](figure/review_charts_vi/) covering detector and ROI learning curves, caries threshold and error analysis, matched spacing comparisons, and the FP32/INT8 trade-off. The captions and interpretation are in Vietnamese. Recreate the figures with `.venv/Scripts/python.exe final_thesis_report/script/ptit_review_charts.py`. The figure folder records the archived input paths and hashes in `source_sha256.json`.

Build with the workspace Python that includes python-docx. The builder defaults to the original PTIT DOCX under Desktop/skillset/gen_report. Pass `--template` if it is elsewhere.

```powershell
python final_thesis_report/script/build_ptit_report.py --template '<path to original PTIT template.docx>'
./final_thesis_report/script/export_ptit_report.ps1
python final_thesis_report/script/build_ptit_report.py --language vi --template '<path to original PTIT template.docx>'
./final_thesis_report/script/export_ptit_report.ps1 -Docx final_thesis_report/output/DentalSelfie_PTIT_Report_VI.docx
./final_thesis_report/script/export_ptit_report.ps1 -Docx final_thesis_report/output/DentalSelfie_Task_Assignment.docx
```

## Previous acceptance report

The editable thesis is in report.md. The numbered chapter and appendix files are generated from the versioned research reports and the authored narrative in script/assemble.py. The report uses the PTIT Word template also used for the first progress report. Cover metadata is in report_config.json.

## Rebuild from the repository root

1. Run `.venv/Scripts/python.exe final_thesis_report/script/assemble.py` to regenerate Markdown, collect the referenced figures and record their source hashes.
2. Run `final_thesis_report/script/build_report.py` with the bundled workspace Python containing python-docx. The builder reads the original template in Desktop/skillset/gen_report, creates a separate file and uses installed Microsoft Word to refresh the TOC and pagination fields.
3. Run `./final_thesis_report/script/export_pdf.ps1` to export the DOCX using Word.

The submission contains 36 numbered figures. Sixteen are rendered Mermaid diagrams: four inherited overview diagrams, eight technical diagrams originally embedded as Markdown fences, and four new diagrams explaining ROI experiments, calculus evaluation views, alignment model selection, and Android export and acceptance. Editable sources are in mermaid/. The newer rendered assets live in diagram_assets/. The assembly step embeds them in reading order. The figure provenance register records source image paths and checksums.

Appendix D reconciles the five headline detectors and the exploratory gingival classifier with archived Kaggle outputs and the clean local caries evaluation. Its editable source is references/metric_audit.md. Appendix A maps the corresponding notebooks, data, and checkpoints. The device section distinguishes emulator verification from the outstanding independent phone evaluation.

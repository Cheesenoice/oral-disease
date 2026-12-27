# DentalSelfie Final Thesis Acceptance Report

**Submitted editions** · [English PDF](en/DentalSelfie_PTIT_Report_EN.pdf) · [Vietnamese PDF](vie/DentalSelfie_PTIT_Report_VI.pdf) · [English files](en/) · [Vietnamese files](vie/) · [Research handoff](../docs/handoff/README.md). Earlier output paths below belong to the build history.

## PTIT undergraduate graduation project editions

The two current editions identify DentalSelfie as an undergraduate graduation project. The cover uses the title, topic, student and supervisor order shown in the [PTIT graduation project example](https://tel.ptit.edu.vn/wp-content/uploads/sites/24/2025/10/Mau-huong-dan-quyen-DA-TN.-doc.pdf) and the faculty and campus labels appropriate to this report. The PTIT example is published by Faculty of Telecommunications 1. The prior local Word template supplies the frame and Word layout. The report keeps the seven-chapter research progression of the BRCA example and the requested separate assignment sheet.

| Edition | Editable Word | PDF |
|---|---|---|
| English | [DOCX](en/DentalSelfie_PTIT_Report_EN.docx) | [72 pages](en/DentalSelfie_PTIT_Report_EN.pdf) |
| Vietnamese | [DOCX](vie/DentalSelfie_PTIT_Report_VI.docx) | [74 pages](vie/DentalSelfie_PTIT_Report_VI.pdf) |
| Separate task assignment sheet | [DOCX](vie/forms/DentalSelfie_Task_Assignment.docx) | [1 page](vie/forms/DentalSelfie_Task_Assignment.pdf) |
| Group work allocation form | [DOCX](vie/forms/DentalSelfie_Phan_Cong_Nhom_Chia_Deu.docx) | [PDF](vie/forms/DentalSelfie_Phan_Cong_Nhom_Chia_Deu.pdf) |

The `en/` and `vie/` folders contain the current language-specific sources and deliverables. The Vietnamese assignment sheets remain separate from the main report. Both reports start their table of contents on physical page 3 and list 15 work items: three shared tasks and four tasks for each member. Individual label names are bolded in the relevant assignments.

The Vietnamese source in `vie/` combines the main report and technical chapters. It covers preprocessing and feature extraction, detector and ROI classifier architectures, per-label experiments, Android export and local inference. The reproducibility appendix summarizes notebook ranges by function and links to Kaggle runs and checkpoint records. Chapter 6 embeds [nine Android 15 emulator screens](figure/emulator_vietnamese/) from the camera, offline analysis, scan history and clinic workflows.

The Word files have editable chapter headings and automatically generated contents, table and figure lists. The PDF cover uses a white page with the approved working frame. References follow the appendices.

The English and Vietnamese editions each have 14 A4 flowcharts in [en/figures/flowcharts](en/figures/flowcharts/) and [vie/figures/flowcharts](vie/figures/flowcharts/). They use vertical reading order and parallel branches. Rebuild them with `ptit_flowcharts_en.py` and `ptit_flowcharts.py`, respectively.

Chapters 4 and 5 include eight [English-language experimental figures](figure/review_charts_vi/) covering detector and ROI learning curves, caries threshold and error analysis, matched spacing comparisons, and the FP32/INT8 trade-off. The captions and interpretation are in Vietnamese. Recreate the figures with `.venv/Scripts/python.exe final_thesis_report/script/ptit_review_charts.py`. The figure folder records the archived input paths and hashes in `source_sha256.json`.

Build with the workspace Python that includes python-docx. The builder defaults to the original PTIT DOCX under Desktop/skillset/gen_report. Pass `--template` if it is elsewhere. Build the Vietnamese source first; run `translate_report_en.py` only when you intentionally want to regenerate the English Markdown translation. Both Word and PDF outputs are written to their language folders.

```powershell
python final_thesis_report/script/build_ptit_report.py --language en --template '<path to original PTIT template.docx>'
./final_thesis_report/script/export_ptit_report.ps1
python final_thesis_report/script/build_ptit_report.py --language vi --template '<path to original PTIT template.docx>'
./final_thesis_report/script/export_ptit_report.ps1 -Docx final_thesis_report/en/DentalSelfie_PTIT_Report_EN.docx
./final_thesis_report/script/export_ptit_report.ps1 -Docx final_thesis_report/vie/DentalSelfie_PTIT_Report_VI.docx
```

## Archived earlier report source

`report.md`, `chapters/`, `appendices/` and `references/` preserve the earlier acceptance-report source and its evidence. They are retained for provenance and are not the current submission editions above. The current English and Vietnamese reports are built from `en/report_en.md` and `vie/report_vi.md`.

## Rebuild from the repository root

1. Run `.venv/Scripts/python.exe final_thesis_report/script/assemble.py` to regenerate Markdown, collect the referenced figures and record their source hashes.
2. Run `final_thesis_report/script/build_report.py` with the bundled workspace Python containing python-docx. The builder reads the original template in Desktop/skillset/gen_report, creates a separate file and uses installed Microsoft Word to refresh the TOC and pagination fields.
3. The preceding legacy assembly workflow is retained for historical reconstruction only. For the current language editions, use `build_ptit_report.py` and `export_ptit_report.ps1` as shown above.

The submission contains 36 numbered figures. Sixteen are rendered Mermaid diagrams: four inherited overview diagrams, eight technical diagrams originally embedded as Markdown fences, and four new diagrams explaining ROI experiments, calculus evaluation views, alignment model selection, and Android export and acceptance. Editable sources are in mermaid/. The newer rendered assets live in diagram_assets/. The assembly step embeds them in reading order. The figure provenance register records source image paths and checksums.

Appendix D reconciles the five headline detectors and the exploratory gingival classifier with archived Kaggle outputs and the clean local caries evaluation. Its editable source is references/metric_audit.md. Appendix A maps the corresponding notebooks, data, and checkpoints. The device section distinguishes emulator verification from the outstanding independent phone evaluation.

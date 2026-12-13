# DentalSelfie Second Progress Report

The English report summarizes the five detection labels, the gingival ROI study, experimental decisions and the Android prototype. The 16-page Word document follows the first report's PTIT cover and page format. Values describe the source-validation cohorts listed in the report.

- `report.md` is the editable source.
- `report_config.json` contains cover metadata copied from the first report. Verify the names and identifiers before submission.
- `script/build_report.py` builds the Word file from the template in `C:/Users/huynh/Desktop/skillset/gen_report` and updates fields using Microsoft Word.
- `script/build_figures.py`, `script/render_android.py`, `mermaid/` and `figure/` hold figure source, rendering code and images. `supervisor_splits.png` and `supervisor_detectors.png` originate from `report/script/build_supervisor.py`. `02_bbox_crop.png` and `06_caries_demo.png` are copied from the first progress report's figures. The workflow diagram is the first report's existing figure and source; the Android diagram is rendered by `render_android.py`.
- `output/` contains the final Word and PDF files.

From the repository root, use the bundled Python runtime with python-docx and Microsoft Word installed:

```powershell
& 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe' progress_report_02/script/build_report.py
./progress_report_02/script/export_pdf.ps1
```

To regenerate the Android diagram, run `.venv/Scripts/python.exe progress_report_02/script/render_android.py`. This contacts Mermaid Ink. To refresh the two validation charts, run `.venv/Scripts/python.exe report/script/build_supervisor.py` and copy the `supervisor_*.png` charts from `report/figure/` into this folder's `figure/`.

PDF was exported by Microsoft Word after field refresh. LibreOffice was unavailable, so the DOCX render helper could not be used. The Word-exported PDF was rasterized with Poppler for a 16-page visual overview.

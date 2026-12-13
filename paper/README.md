# Dental spacing paper

The editable English draft is manuscript.md. The supervisor copies are in output/. The Word draft uses the A4 page dimensions, title block and two-column body geometry of the supplied IEEE conference template. Authorship is shown at team level pending confirmation.

## Rebuild

Run build_paper.py with the bundled workspace Python containing python-docx and Pillow. The script checks the metrics directly against both versioned comparison JSON files and verifies the four checkpoint hashes and generates the main diagrams and assembles all five embedded figures into Word. Run export_pdf.ps1 with Microsoft Word installed to produce the PDF.

## Evidence

- Notebook 16.64, Kaggle version 2, supplies the matched comparison, initialization and manifest. See [collected result and hashes](../docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md).
- Notebook 16.70, Kaggle version 1, supplies the train-only context-crop comparison. See [collected result and hashes](../docs/reports/alignment/SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md).
- Figures show the paired design, aggregate metrics, two archived learning curves and three matched validation examples. The source archive metadata declares CC BY 4.0. Figure 5 carries source attribution and uses identical tooth-area crops after full-image inference. The Roboflow project lists CC BY 4.0. The local source archive identifies version 1.

The draft applies PaperOrchestra's outline, literature, section-writing, plotting and reflection workflow locally. The Codex CLI critique is saved in codex_review.md. The framework's hosted-model pipeline was not run.

## Regenerate qualitative and learning-curve figures

Run predict_pairs.py and render_diagnostics.py with the repository venv before building. The first script verifies input, mapped label and checkpoint hashes, then runs local inference on a deterministic 40-image positive validation subset. The second script renders the first matching single-target case in each outcome category and builds curves from the archived training histories. paired_examples_receipt.json records selected case IDs, hashes, original coordinates, scores and display crops. Intermediate full images and predictions are kept under ignored .venv/work/ieee-pairs.

See [REVIEW_AUDIT.md](REVIEW_AUDIT.md) for reviewer scoring, the claim audit, and matched-prediction verification.


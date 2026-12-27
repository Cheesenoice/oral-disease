> Historical record. For the final release use the [English handoff](handoff/README.md), [Kaggle index](handoff/KAGGLE.md), [checkpoint map](handoff/MODELS.md) and [source tests](reports/heldout/README.md).

# DentalSelfie report handoff

**Repository checked:** 9 December 2026  
**Repository root:** `C:/Users/huynh/Desktop/oral-disease`

This file identifies the current report sources, generated deliverables, and remaining checks. It does not treat a generated PDF as current merely because the file exists.

## Repository layout

| Path | Current role |
|---|---|
| `data/`, `notebooks/`, `src/`, `docs/` | Research data records, experiments, implementation, and evidence |
| `report/` | Supervisor-facing research narrative, label chapters, figures, and notebook register |
| `final_thesis_report/` | Editable acceptance report, numbered chapters, appendices, and generated DOCX/PDF |
| `progress_report_01/`, `progress_report_02/` | Earlier progress submissions; preserve as historical versions |
| `paper/ic2it2027/` | Separate conference manuscript and anonymous review copy |
| `web-demo/`, `clinic-system/` | Shared browser UI and grouped companion application components |

The main app/API/portal relocation is reflected in the README, report sources, and build scripts. The repository is still rooted at the path above; application components are under `clinic-system/`. Research history and evidence remain in their existing root folders.

## Canonical documents and outputs

| Purpose | Editable source | Generated output / state |
|---|---|---|
| Supervisor research overview | `report/README.md` and `report/01_*.md` through `report/06_*.md` | Figures under `report/figure/`; rebuild with `.venv/Scripts/python.exe report/script/build_supervisor.py` |
| Final thesis acceptance report | `final_thesis_report/report.md`, assembled by `final_thesis_report/script/assemble.py` from numbered chapters, appendices, and linked research records | `final_thesis_report/output/DentalSelfie_Final_Thesis_Report.docx` and `.pdf`; PDF is 87 pages, last generated 29 November 2026; PDF SHA-256 `2d95151651ffae6f8f8b70ebfa9320643af2996ac47e273b8379feda8e28c30f`; DOCX SHA-256 `04ecfc2657b9b337cea02a5dfc9c067965f54a0619508cb7a6de5d7d03a45e77` |
| Progress report 02 | `progress_report_02/report.md` plus its source/build scripts | `progress_report_02/output/DentalSelfie_Progress_Report_02.pdf`, last generated 29 November 2026; SHA-256 `240d248dd5705c96c2b589414305a1f650f3f25fb5a7421a75bf6a57114fb476` |
| Spacing conference paper | `paper/ic2it2027/Spacing_IC2IT.tex` and its anonymous variant | Named and anonymous PDFs are nine pages, last generated 2 December 2026; named SHA-256 `281edc13be53aa426b9f2169e988295c688045abf5926736d579ac003cfaccb4`; anonymous SHA-256 `3c1acea3c87e464fed90b62b8e1d50e086411e352c7231d859c0deb64a22ac9f`. Keep the anonymous copy for peer review and verify author metadata before sharing either copy. |
| Selected detector evidence | `docs/FINAL_METRIC_SELECTION_2026-11-24.md` and `final_thesis_report/references/metric_audit.md` | Archived validation JSON, notebook/version references, checkpoint hashes, and limitations are listed in those files |

## Evidence and reproducibility checks

- The current report sources use the relocated `clinic-system/` paths. Markdown link checks passed for `README.md`, `docs/AGENT_HANDOFF.md`, `report/README.md`, `final_thesis_report/README.md`, and the assembled `final_thesis_report/report.md`.
- `final_thesis_report/script/assemble.py` resolves research inputs relative to the repository. The DOCX builder uses a local PTIT Word template at `C:/Users/huynh/Desktop/skillset/gen_report/...` and requires the bundled `python-docx` runtime and Microsoft Word for field refresh. That template is outside the repository; a clean clone cannot reproduce the DOCX until the user supplies the template path. The path exists on the checked machine.
- `final_thesis_report/references/metric_audit.md` records one known provenance gap: the selected calculus run has local archived evidence but no verified Kaggle kernel slug/version receipt. Do not fill this by guessing. Verify it from the account history if exact remote recovery is required.
- The final thesis report and progress report contain named student/supervisor metadata. Treat their outputs as private submission documents; do not add them to a public source release without removing personal details and checking the resulting Git diff.
- The spacing conference source has a supervisor-returned revision dated 2 December 2026. The thesis PDF predates that paper revision; the paper is a separate submission and its newer citations/results should not be silently inserted into the thesis.
- Current project instructions defer further mobile implementation. Existing app implementation/evidence may be reported as already completed, but do not start new mobile work while preparing the thesis report.

## Before the next report export

1. Confirm the final thesis title, team/supervisor metadata, submission language, and whether the Android prototype chapter remains in scope.
2. Reconcile the five detector headline rows and the exploratory gingival ROI result against `docs/FINAL_METRIC_SELECTION_2026-11-24.md`; keep each metric attached to its validation cohort and checkpoint.
3. Check that every experiment cited in the thesis has its input/version, notebook, evaluator, checkpoint or metric artifact, and limitations represented in Appendix A/D. Keep the unresolved calculus remote identifier explicit unless verified.
4. Re-run the assembly script, inspect figure provenance and internal links, rebuild DOCX/PDF using the supplied institutional template, and visually verify pagination, tables, references, and the final page.
5. Compare the regenerated PDF to the editable source and record the export date, page count, and checksum in `docs/STATUS.md`.
6. Keep the named submission copy private; prepare an anonymized conference manuscript separately if required.

## Rebuild commands

From the repository root:

```powershell
.venv/Scripts/python.exe final_thesis_report/script/assemble.py
# Build the DOCX with the configured PTIT template, python-docx runtime, and Microsoft Word.
./final_thesis_report/script/export_pdf.ps1
```

The current builder's template path is machine-specific. Do not describe the PDF as freshly rebuilt until the export command succeeds and the resulting file has been visually reviewed.

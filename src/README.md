# Source guide

| Folder | Responsibility |
|---|---|
| [dentalselfie](dentalselfie/) | Installable Python package for data acquisition, geometry checks, preprocessing, splits, ROI extraction, packaging and training support |
| [configs](configs/) | Source records, approved mappings, experiments, ROI settings and Kaggle project identifiers. No credentials belong here. |
| [scripts](scripts/) | Notebook builders, per-study drivers, import/export and evaluation tools. Check the target paths before running a generator. |
| [tests](tests/) | Unit and notebook checks, run with `python -m pytest -q` at repository root |
| [web_demo](web_demo/) | Earlier local Python inference demo. The Android UI is in [web-demo](../web-demo/). |

Use [verify_handoff.py](scripts/verify_handoff.py) to check files without network access. [package_handoff.py](scripts/package_handoff.py) prepares a local recovery archive for the primary account. The [evaluation guide](../docs/reports/heldout/README.md) lists the order for the six holdout commands. Android, API and portal source are under [clinic-system](../clinic-system/).

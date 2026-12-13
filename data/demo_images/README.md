# DentalSelfie demo images

These local-only images are example positives copied from the source **validation** partitions for an in-person UI walkthrough. They are not independent test examples, do not establish model accuracy, and should not be published as a test set. See `demo_manifest.csv` for the source, source annotation class and SHA-256 of each image. No `test` split was read. The app itself does not save uploaded images.

| File | Use in demo |
|---|---|
| `01_visible_caries.jpg` | Sâu răng |
| `02_gum_inflammation.jpg` | Viêm nướu theo nhãn nguồn |
| `03_calculus.jpg` | Cao răng |
| `04_crowding.jpg` | Răng chen chúc theo nhãn nguồn |
| `05_gap_or_spacing.jpg` | Khoảng thưa theo nhãn nguồn |
| `06_malposition.jpg` | Sai lệch vị trí theo nhãn nguồn |
| `07_midline_diastema.jpg` | Khe thưa đường giữa theo nhãn nguồn |

Start the UI with `python src/web_demo/server.py` from the repository root.

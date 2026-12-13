# IOP-Compass vs project validation: exact duplicate screen

- Compared **200** locally available IOP-Compass center images from the earlier exploratory sample against all **477** rows in the frozen project validation manifest.
- Comparison: SHA-256 of original file bytes.
- Exact cross-source matches: **0**.
- Project validation manifest SHA-256: `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`.

This excludes byte-identical reuse for this 200-image subset only. It does not rule out resized/re-encoded near-duplicates, establish patient independence, or cover the remaining IOP cohort. The IOP sample contains mixed source partitions; the check does not validate its reconstructed train membership. Do not use this result as evidence that all IOP can safely be added to training.

Machine-readable receipt: [`IOP_PROJECT_VALIDATION_EXACT_DUPLICATE_SCREEN_2026-11-23.json`](IOP_PROJECT_VALIDATION_EXACT_DUPLICATE_SCREEN_2026-11-23.json).

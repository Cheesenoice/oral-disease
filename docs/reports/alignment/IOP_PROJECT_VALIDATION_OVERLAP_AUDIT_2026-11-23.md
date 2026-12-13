# IOP-Compass vs Project Validation Overlap Audit

## Outcome

Kaggle CPU notebook 16.60 version 1 compared all 1,000 IOP-Compass center images with the 477 images in the frozen project validation manifest.

| Check | Result |
|---|---:|
| IOP images fingerprinted | 1,000 |
| Frozen validation images fingerprinted | 477 |
| Pairwise comparisons | 477,000 |
| Exact SHA-256 matches | 0 |
| Perceptual candidates | 0 |
| Strong SIFT/RANSAC candidates | 0 |
| Frozen manifest SHA-256 | `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b` |

## Method

1. Verify the project manifest SHA-256 and all 477 validation image bytes against their row-level SHA-256 values.
2. Fingerprint all IOP center photos and validation photos using SHA-256, horizontal-flip-aware 64-bit pHash and dHash, and aspect ratio.
3. Flag a perceptual candidate only when both hash distances are at most 6 bits and aspect ratio differs by at most 20% under a horizontal flip.
4. Apply SIFT matching and RANSAC only to candidates; this yields a review signal, not a duplicate verdict.

## Interpretation and limits

No exact or near-duplicate candidate was found under the declared image-level screening thresholds. Therefore the complete IOP center-image collection may proceed as **training-only anatomy-supervision material** for the proposed experiment, subject to valid tooth-mask conversion. This does not recover the IOP source split, restore source validation/test eligibility, establish patient identity independence, or rule out all transformed/rephotographed duplicates. No IOP source metrics may be reported. The spacing model's locked 477-image validation remains unchanged and is still a reused development set, not an independent external benchmark.

The two empty candidate CSVs contain no rows; their zero-byte/one-byte representation is an empty table, not a missing audit run. Machine summary and per-image fingerprints are preserved in `.venv/work/kaggle/iop_overlap_audit/output_v1/iop_project_validation_overlap/`.

## Decision

Proceed to the CPU-only YOLO26 segmentation-to-detection weight-transfer smoke (16.61). If transfer passes, the next data gate is deterministic conversion of valid FDI 11/21 masks with overlays and checksums. GPU training remains conditional on those gates and must compare matched control and anatomy-pretrained arms on the same locked spacing train manifest and validation.

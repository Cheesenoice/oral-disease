# Spacing detection - sliced inference research note

## Decision

Prepare one inference-only ablation after the clean-train YOLO26s checkpoint from notebook 16.40 is available. Compare standard full-image prediction with 320 px slices and 20% overlap on the same 477-image source validation. Record mAP50, mAP50-95, fixed-threshold recall, false positives, tile count and latency. Keep a 473-image sensitivity result that omits the four visually confirmed duplicate scenes. Do not choose the slice size from the validation score and do not call either cohort an independent test.

## Why this is a hypothesis

SAHI partitions an image into overlapping patches, rescales each patch to the model input, maps detections back to the source image and merges overlaps. Its 2022 ICIP paper reports AP gains up to 6.8 points from sliced inference on VisDrone/xView, but these are aerial datasets, not dental images. A 2026 preprint, *When Does Sliced Inference Pay Off?*, reports that much of the observed gain in high-resolution aerial imagery can be a resolution effect; in its experiments a higher-resolution full-image pass beat standard tile box fusion when the detector could use that resolution. These results motivate a local comparison, not an expected dental gain.

The spacing source images are 512 x 512 px. A 320 px tile enlarged to 640 presents a small target at a larger relative scale, while removing surrounding dental context. Full-image inference at `imgsz=960` is an additional control, but it only upsamples these 512 px source pixels. Measure all arms on the same images and checkpoint.

## Software compatibility

The project pins Ultralytics 8.4.183; its `Model.predict` and `Model.val` signatures do not have the newer native `tile` argument. Current Ultralytics documentation has deprecated its older SAHI guide in favor of native `tile` in newer releases. Keep the experiment environment pinned and use the independently versioned SAHI integration rather than silently upgrading Ultralytics. The installed local SAHI is 0.11.36; verify the Kaggle runtime before execution.

## References

- Akyon, Altinuc & Temizel. *Slicing Aided Hyper Inference and Fine-tuning for Small Object Detection*. IEEE ICIP 2022. [arXiv:2202.06934](https://arxiv.org/abs/2202.06934).
- Becker et al. *When Does Sliced Inference Pay Off? Resolution, Tiling and Dense Fusion for Small Object Detection*. arXiv preprint, 2026. [arXiv:2611.12657](https://arxiv.org/abs/2611.12657). Treat as a recent preprint, not an established dental result.
- [Ultralytics high-resolution tiling guide](https://docs.ultralytics.com/guides/high-resolution-tiling), current docs; the native `tile` argument is not present in the project's pinned 8.4.183 runtime.

No SAHI/tiling metric has been produced yet. This note does not change the selected model or validation manifest.

# 1. Sources and visual EDA

The fixed project benchmark uses the prepared [DentalSelfie Visible Alignment v2 dataset](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-visible-alignment-v2). The underlying source project is [Okasha Dental on Roboflow](https://universe.roboflow.com/okasha/dental-ktzqf). The later GHQWDO v2 data contributed training crops only. See the [source audit and box-size distribution](../../../docs/reports/alignment/SPACING_SOURCE_DATA_AUDIT_2026-11-21.md).

The project target is the source class gap_or_spacing. Midline diastema is one possible appearance within this broader target. Source labels do not measure the gap in millimetres. Photos include close-up mouth views, full faces and screenshots. Early Teeth Gap pilots and the later fixed project benchmark have different support.

![Source annotation example](../../../docs/reports/alignment/external_candidates_2026-11-18/dental_app_v8_spacing_train_focus.jpg)

Figure 1. Source audit examples with annotation overlays. Use these examples to explain what a region box covers.

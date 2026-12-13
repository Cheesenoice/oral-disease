# 2. Label preparation and split control

The source package has 15,034 train images and 477 validation images. Removing four overlapping train frames leaves 15,030 training images and 8,223 target boxes. The locked 477 include 150 positive images and 215 boxes. At 640 pixels the median validation box is about 16 pixels wide. Use the 473-image sensitivity view as a secondary check. Neither view establishes patient independence.

Preserve the unopened source test split. Repeated selection on development validation limits the interpretation of the final score.

[Experiment evidence](../../../docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md)

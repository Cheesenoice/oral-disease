# 2. Label preparation and split control

Duplicate grouping and label-conflict screening preceded the GigiKita lock. The training base has 5,516 images. Primary validation has 1,357. The extra FIPDZ training package contains 267 screened images and 451 target boxes. The base manifest starts with 44d39f85 and the add-on manifest with 31612fb7. Freeze the image paths and annotation policy when comparing checkpoints. A secondary quality cohort contains 765 of the validation images.

Preserve the unopened source test split. Repeated selection on development validation limits the interpretation of the final score.

[Experiment evidence](../../../docs/reports/alignment/CROWDING_FIPDZ_ADDON_DUAL_VALIDATION_2026-11-21.md)

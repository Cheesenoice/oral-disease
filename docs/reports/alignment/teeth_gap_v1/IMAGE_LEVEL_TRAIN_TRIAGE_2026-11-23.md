# Teeth-gap add-on: image-level train triage

## Scope and method

I reviewed all 119 images in the external source's **train** partition using filename-labelled contact sheets with the source bounding boxes overlaid. The frozen manifest SHA-256 is `9c413bc2f2e811c22fb3e31f46f7ce584840fca75c5d6b99372ce17f1cb94036`. The source validation and test partitions were not used in this triage. The exported record is keyed by image filename and includes the manifest image/label hashes.

This is an image/annotation compatibility screen for a research dataset. It is not a clinical diagnosis or expert annotation. No box was edited, no source item was deleted, and the current Kaggle experiment still uses all 119 train images exactly as published.

## First-pass result

| Disposition | Images | Meaning |
|---|---:|---|
| Exclude candidate | 26 | Obvious composites, promotional/educational graphics, distant portraits, or orthodontic/crowding images whose label intent is unclear for a spacing detector |
| Manual review | 84 | Single-view or ambiguous examples whose box/task alignment needs a closer second pass |
| Retain candidate | 9 | Single-view examples with visibly plausible spacing boxes; still not clinically adjudicated |
| **Total** | **119** | **216 boxes** |

The large review-needed group means this source is not ready to be called a clean-label training set. In particular, external source labels sometimes mark tooth/contact areas or panel-level spaces rather than a consistently defined gap region. Visual clusters are not patient identities, and the 57 earlier visual groups must not be described as 57 independent patients.

If a filtered train-only follow-up is justified after the current paired run, removing the 26 flagged items leaves 93 images / 165 boxes. Selecting one deterministic image per strict exact/hash/source component among those rows leaves 60 images / 104 boxes. This is a **screened, de-duplicated candidate**, not a clean set: 51 of those representatives remain in the manual-review category. The strict components indicate potential duplicate/variant imagery only and do not establish subject independence. Keep the base control and both fixed project validation views identical; compare the follow-up on these same cohorts.

## Artifacts

| Artifact | Purpose |
|---|---|
| `image_level_review_named/train_named_01_of_04.jpg` to `train_named_04_of_04.jpg` | All 119 images in manifest-name order with boxes and filenames |
| `image_level_review_named/train_image_triage_v1.csv` | Row-level provisional disposition, reason, source hashes and current-run-use flag |
| `image_level_review_named/triage_summary.json` | Counts, source-manifest fingerprint and caveats |
| `src/scripts/create_spacing_addon_image_review_atlases.py` | Rebuilds the named box-overlay contact sheets |
| `src/scripts/record_spacing_addon_visual_triage.py` | Rebuilds the provisional triage CSV and summary |

## How this affects the experiment

Do not filter the running version 16.67 or change its validation. It is the matched all-data add-on experiment. If it completes, compare its control and add-on arms on the exact locked 477-image primary and 473-image overlap-excluded sensitivity cohorts. A later clean-train ablation may remove only the predeclared `exclude_candidate` items and must retain a source-attributed manifest; the 84 manual-review items should remain out of a claimed “clean” subset until their box/task alignment is explicitly resolved. Any metric change must be reported against the same fixed evaluation cohorts, not achieved by selecting validation examples.

## Limitations

- Review was visual and performed by an AI agent without a dental specialist; labels were not clinically approved.
- There are no verified patient IDs, so independence is unknown.
- The source is small, positive-only, and visually heterogeneous; its validation cannot provide false-positive metrics.
- Because project validation has already been used repeatedly for model development, it is a fixed development benchmark, not an untouched test set.

# DentalSelfie defense slides

## Released decks

| Edition | Artifact | Source |
|---|---|---|
| Vietnamese, 92 slides | [PPTX](output/E11_Intro_IC2IT_2027.pptx) | [Vietnamese builder](code/intro20/build.ps1) |
| English, 92 slides | [PPTX](output/E11_Intro_IC2IT_2027_EN.pptx) | [English builder](code/english92/build.py) |
| Earlier Vietnamese RAG deck, 88 slides | [PPTX](output/DentalSelfie_Defense_VI_E11_RAG.pptx) | [Legacy builder](code/rag88/build.ps1) |

The English builder uses the frozen Vietnamese deck and a SHA-256 guard. Run `python defense_slides/code/english92/build.py` with lxml installed. If you change the base deck, regenerate the translation mapping and review the slides before changing the guard. The older names and counts below describe the builders' history.

## Builder history

Keep both editions. Close only the target presentation before rebuilding. Run either command from the repository root in Windows PowerShell 7.

| Edition | Command | File under defense_slides/output |
|---|---|---|
| Full RAG defense | ./defense_slides/code/rag88/build.ps1 | DentalSelfie_Defense_VI_E11_RAG.pptx |
| Introduction, manuscript and data | ./defense_slides/code/intro20/build.ps1 | E11_Intro_IC2IT_2027.pptx |

Both need the installed Codex Primary Runtime and presentation skill. Tested with runtime 26.1221 and skill 26.1221.11919. These supply Node, artifact-tool, sharp, Python, openpyxl and validators. No Kaggle or model weights are needed.

## Full defense

Edit rag88/code/vie.txt for base slides and stories.mjs for the E11 order, additional slides and RAG. Other modules cover mobile inference, transfer, features and diagrams. The builder combines build.mjs and export.mjs. The inputs directory freezes files read during export, including figures, metrics and model receipts. The 13 Excel sources in assets/legacy-chart-data supply editable chart data. If you change chart values, update the corresponding workbook too. Generated notes and validation receipts live in rag88/.build.

## Introduction

Edit intro20/code/vi.json for slide copy, table cells and notes. deck.mjs controls the layout, research.mjs generates slides 14 and 15 from manuscript Table 2, and diagram.mjs draws connectors. A future English edition needs en.json and -Language en. Both locales share the same output filename.

Git preserves sources and input data. PowerPoint files are generated locally. Check redistribution rights before sharing these materials.
The intro20 package now exports 33 slides. Edit code/va.vi.json for slides 24–33 and use va.en.json for a future translation. code/vietAnh.mjs handles layout. Bundled assets/va includes the chart, the archived comparison, predictions and activations. To regenerate the curve, run va_chart.py with Matplotlib. Optional va_examples.py uses the project root, original validation images, local YOLO checkpoints and the project Python environment. Neither script is necessary for a standard rebuild.
The intro20 package now exports 43 slides. Slides 34–43 use code/tai.vi.json and code/triTai.mjs. The assets/tai directory includes the loss history and all figures for a standard rebuild. Optional tai_chart.py reads that history. Run tai_example.py from the repository root with the project environment and local D2 validation data to regenerate the balanced detector example.
Current edition supersedes the ten-slide gum section with slides 34–37. Commit 9692ebbd retains the expanded material.
Current talk has 43 slides. Slides 38–43 cover alignment. Edit code/tri.vi.json and code/huuTri.mjs. Run code/tri_chart.py with Matplotlib to update the two training plots from the archived CSV files in assets/tri. The program uses bundled images for normal builds.
Current edition has 48 slides. The five feature probes appear on slides 27, 31, 39, 42 and 46. Edit features.vi.json and probe.mjs. Optional probe_features.py uses the repository root, five demo photographs and hash-checked PyTorch weights from the Android export manifest. Bundled assets/probes supports normal builds without PyTorch.
Current deck has 53 slides. Source diagrams for initialization and fine-tuning live in weights.mjs and weights.vi.json, keyed by the original speaker-section indices.
The 58-slide edition adds Android deployment on slides 54–58. Edit mobile.vi.json and mobile.mjs. Archived Android screenshots and preprocessing figures are in assets/mobile.
The 70-slide edition inserts 12 title-only dividers. Edit sections.vi.json using the original 58-slide indices. Page numbers and validation indices update during export.
The 77-slide edition adds RAG for Đinh Trí Tài on slides 71–77. Edit rag.vi.json and rag.mjs. Validate retrieval from web-demo with node --test tests/chat.test.ts.
The 80-slide edition expands RAG on slides 71–80. To refresh the illustration from the repository root, run `pdftoppm -f 3 -l 3 -singlefile -png -scale-to 1000 web-demo/public/readings/crowded.pdf defense_slides/code/intro20/assets/overview/crowded-p3` before rebuilding.
The 90-slide edition closes with slides 82–90. Edit closing.vi.json for the narration, table and chart inputs and sections.vi.json for the divider. The selected AP50 series reads from the results table. To refresh the example input, run closing_input.py with Pillow. Its generated PNG is included. The live demo and its presenter notes appear on slide 17, immediately after the application screenshots.

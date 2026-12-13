# Research current (through 2026) peer-reviewed methods for identifying dental cro

**Question:** Research current (through 2026) peer-reviewed methods for identifying dental crowding and spacing from standard intraoral photographs. Prioritize exact localization/detection or tooth-level geometry, external validation, and papers with reproducible/public data. For each method distinguish image-level classification, tooth segmentation/landmarks, and bounding-box detection; report dataset size, labels, metrics with metric definitions, validation design, data access/license and whether it can be reproduced on our current two-class/one-class YOLO-style crowding and spacing benchmarks. Explicitly recommend high-impact method/data blocks that could validly improve our metrics without cherry-picking validation; list where published metric targets are not comparable.

# **Crowding and Spacing Detection** from Intraoral Photographs: Methods, Validation, and Benchmark Fit

Peer-reviewed work through 2026 splits into three non-interchangeable task families — image-level classification, tooth segmentation/landmark geometry, and bounding-box detection — and only the last two produce outputs that map onto a YOLO-style crowding/spacing benchmark. Almost no study publishes data or code, and the metric targets in circulation are largely non-comparable across task families.

## Task Families and Representative Methods

The strongest tooth-level geometry work derives crowding from annotated contact points or keypoints rather than from a whole-image label. A CNN detecting tooth boundaries, contact points, and contact-point displacements on single occlusal photographs reached ICC 0.900 (MAD 0.36 mm) for anterior crowding and ICC 0.930 (MAD 0.74 mm) for the Little Irregularity Index, trained on 125 individuals with IOS-derived ground truth [[1.1]](https://consensus.app/papers/hertig-nistelrooij-quantitative-tooth-crowding-analysis-in-occlusal/w:84f82da3-850e-4548-a306-5856afffb57f/) [[1.2]](https://consensus.app/papers/hertig-nistelrooij-quantitative-tooth-crowding-analysis-in-occlusal/w:84f82da3-850e-4548-a306-5856afffb57f/). A separate contact-point model localized mandibular anterior landmarks with mean radial error 0.55 ± 0.22 mm and predicted LII with MAE 1.37 ± 0.89 mm, but Bland-Altman bias of 1.07 mm and limits of agreement −1.36 to 3.50 mm exceeded its own 2 mm equivalence threshold [[2.1]](https://consensus.app/papers/kanemeier-ergün-automated-measurement-of-little’s-irregularity/w:a50b31e3-4f02-478b-a752-b0b3144ebfec/) [[2.2]](https://consensus.app/papers/kanemeier-ergün-automated-measurement-of-little’s-irregularity/w:a50b31e3-4f02-478b-a752-b0b3144ebfec/) [[2.3]](https://consensus.app/papers/kanemeier-ergün-automated-measurement-of-little’s-irregularity/w:a50b31e3-4f02-478b-a752-b0b3144ebfec/). A two-stage keypoint-plus-depth-regression framework estimated mesiodistal crown width with MAE 0.34 mm (95% CI 0.33–0.34), RMSE 0.44 mm, R² 0.94 internally and MAE 0.33 mm on 2,328 external teeth [[3.1]](https://consensus.app/papers/li-shi-automatic-estimation-of-singletooth-width-from/w:06202209-857d-445f-93f2-c9b959bc992c/) [[3.2]](https://consensus.app/papers/li-shi-automatic-estimation-of-singletooth-width-from/w:06202209-857d-445f-93f2-c9b959bc992c/).

Bounding-box detection is the family closest to your benchmark. A YOLOv11 detector trained on 5,854 photographs with 17 IOTN-derived box classes reported 87.8% mAP50, 76.9% macro-precision, and 86.1% macro-recall, with per-class AP50 of 90.1% for crowding and 91.0% for spacing [[4.1]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) [[4.2]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) [[4.3]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/). A YOLOv8 Pose model on 832 training images performed tooth segmentation and point detection, then computed TSALD, achieving 90% overall accuracy and Pearson r > 0.92 against OrthoCAD manual analysis on 300 test images [[5.1]](https://consensus.app/papers/hatoum-talaat-maxillary-crowding-and-spacing-validation-of-an/w:5df1a62e-9ef8-4094-83b8-d11491d6b857/) [[5.2]](https://consensus.app/papers/hatoum-talaat-maxillary-crowding-and-spacing-validation-of-an/w:5df1a62e-9ef8-4094-83b8-d11491d6b857/) [[5.3]](https://consensus.app/papers/hatoum-talaat-maxillary-crowding-and-spacing-validation-of-an/w:5df1a62e-9ef8-4094-83b8-d11491d6b857/). SegmentAnyTooth pairs YOLO11-nano localization with Light HQ-SAM segmentation across five views, reporting Dice 0.983 ± 0.036 (upper occlusal) and 0.973 ± 0.060 (lower occlusal) on 5,000 photographs [[6.1]](https://consensus.app/papers/nguyen-hoang-segmentanytooth-an-opensource-deep-learning/w:d5d8ce65-1828-40e8-9508-c356993032e4/) [[6.2]](https://consensus.app/papers/nguyen-hoang-segmentanytooth-an-opensource-deep-learning/w:d5d8ce65-1828-40e8-9508-c356993032e4/).

Image-level classification is the weakest fit for a detection benchmark. VGG19 landmark detection fed an arch-length-discrepancy classifier reaching weighted kappa 0.73 for crowding categorization on 3,136 photographs [[7.1]](https://consensus.app/papers/ryu-kim-evaluation-of-artificial-intelligence-model-for/w:f1d65f96-0599-4bc8-b989-6703fbfe9e9d/) [[7.2]](https://consensus.app/papers/ryu-kim-evaluation-of-artificial-intelligence-model-for/w:f1d65f96-0599-4bc8-b989-6703fbfe9e9d/). DCC-Net's segmentation-extraction-categorization pipeline reported accuracy 0.7232 (maxilla) and 0.7352 (mandible) with F1 0.6962/0.7019 on 2,604 photographs plus 100 external [[8.1]](https://consensus.app/papers/wangrao-deng-dental-crowding-categorization-network-dccnet/w:e6f60f20-71c3-4221-964d-0d902a52ffd4/) [[8.2]](https://consensus.app/papers/wangrao-deng-dental-crowding-categorization-network-dccnet/w:e6f60f20-71c3-4221-964d-0d902a52ffd4/). General-purpose multimodal models perform poorly here: ChatGPT-4o mini, Copilot, and Claude 3.5 Sonnet classified crowding severity correctly in 44%, 34%, and 50% of 120 images [[9.1]](https://consensus.app/papers/wafaie-basyouni-diagnostic-accuracy-of-generative-large-language/w:1b107211-5c3f-4740-8ab6-007ed0a7d800/), and ChatGPT-5.5 reached ICC 0.463 for total ICON on photographs [[10.1]](https://consensus.app/papers/geçer-tabancalı-diagnostic-performance-of-a-multimodal-large/w:6c91e5e1-eaf7-4032-8fe9-eaea2987cd12/).

Overall flow diagram of the processes: the input photographs initially undergo ROI cropping and are then fed into the models for landmark detection, crowding categorization, and tooth extraction diagnosis. [[7]](https://consensus.app/papers/ryu-kim-evaluation-of-artificial-intelligence-model-for/w:f1d65f96-0599-4bc8-b989-6703fbfe9e9d/)

*How to read: Read left to right: input photographs are ROI-cropped, then passed to separate model heads for landmark detection, crowding categorization, and extraction diagnosis.*
**Figure 1:** Pipeline from occlusal photograph to landmark, crowding, and extraction outputs

## Method and Data Comparison

| Method (year) | Task type | Dataset / labels | Headline metric | External validation | Data access |
|---|---|---|---|---|---|
| Hertig CNN (2025) | Contact points → LII | 125 pts, IOS ground truth | ICC 0.900; MAD 0.36 mm [[1.1]](https://consensus.app/papers/hertig-nistelrooij-quantitative-tooth-crowding-analysis-in-occlusal/w:84f82da3-850e-4548-a306-5856afffb57f/) | No | Not public |
| YOLOv11 detector (2026) | Bounding boxes, 17 classes | 5,854 photos, IOTN boxes | mAP50 87.8% [[4.1]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) | Held-out only | Not public |
| YOLOv8 Pose TSALD (2026) | Segmentation + points | 832 train / 300 test | 90% accuracy; r > 0.92 [[5.2]](https://consensus.app/papers/hatoum-talaat-maxillary-crowding-and-spacing-validation-of-an/w:5df1a62e-9ef8-4094-83b8-d11491d6b857/) | No | Not public |
| SegmentAnyTooth (2025) | YOLO11 + HQ-SAM | 5,000 photos, FDI labels | Dice 0.983 upper occlusal [[6.2]](https://consensus.app/papers/nguyen-hoang-segmentanytooth-an-opensource-deep-learning/w:d5d8ce65-1828-40e8-9508-c356993032e4/) | No | Open-source |
| Li keypoint + depth (2026) | Keypoints → width | 14,403 teeth | MAE 0.34 mm; R² 0.94 [[3.1]](https://consensus.app/papers/li-shi-automatic-estimation-of-singletooth-width-from/w:06202209-857d-445f-93f2-c9b959bc992c/) | Yes (2,328 teeth) | Not public |
| DCC-Net (2025) | Segmentation + classify | 2,604 + 100 external | Accuracy 0.7232 maxilla [[8.1]](https://consensus.app/papers/wangrao-deng-dental-crowding-categorization-network-dccnet/w:e6f60f20-71c3-4221-964d-0d902a52ffd4/) | Yes (100 photos) | Not public |

**Figure 2:** Side-by-side comparison of crowding/spacing method families and validation designs

Only two of these report genuine external validation, and both are small or same-workflow: DCC-Net's 100-photo external set [[8.2]](https://consensus.app/papers/wangrao-deng-dental-crowding-categorization-network-dccnet/w:e6f60f20-71c3-4221-964d-0d902a52ffd4/) and Li's independent clinic cohort [[3.3]](https://consensus.app/papers/li-shi-automatic-estimation-of-singletooth-width-from/w:06202209-857d-445f-93f2-c9b959bc992c/). SegmentAnyTooth is the only openly released framework [[6.3]](https://consensus.app/papers/nguyen-hoang-segmentanytooth-an-opensource-deep-learning/w:d5d8ce65-1828-40e8-9508-c356993032e4/), and its authors explicitly note that lack of accessible source code has restricted replication elsewhere [[6.4]](https://consensus.app/papers/nguyen-hoang-segmentanytooth-an-opensource-deep-learning/w:d5d8ce65-1828-40e8-9508-c356993032e4/).

## High-Impact Blocks to Adopt

Three additions can raise your metrics without validation cherry-picking. First, adopt **contact-point or keypoint supervision** as an auxiliary head: it converts a coarse crowding box into a measurable displacement, and both the Hertig and Kanemeier models show sub-millimeter localization is achievable from a single occlusal view [[1.2]](https://consensus.app/papers/hertig-nistelrooij-quantitative-tooth-crowding-analysis-in-occlusal/w:84f82da3-850e-4548-a306-5856afffb57f/) [[2.1]](https://consensus.app/papers/kanemeier-ergün-automated-measurement-of-little’s-irregularity/w:a50b31e3-4f02-478b-a752-b0b3144ebfec/). Second, use **IOS-derived ground truth** rather than clinician labels for the crowding/spacing class boundary — ALD thresholds of −0.5/0.5/4/8 mm give a reproducible, continuous reference [[8.3]](https://consensus.app/papers/wangrao-deng-dental-crowding-categorization-network-dccnet/w:e6f60f20-71c3-4221-964d-0d902a52ffd4/), and photograph-based LII/TSALD measurement has been validated against plaster models with ICC 0.90–0.99 [[11.1]](https://consensus.app/papers/alrasheed-owayda-validity-and-reliability-of-intraoral-and-plaster/w:fd026750-2b7b-4b42-bb13-dd6c75bcd1aa/). Third, borrow **SegmentAnyTooth's YOLO-plus-SAM architecture and FDI labeling scheme** as a pretraining block, since it is the only reproducible, multi-view, tooth-level dataset pipeline in this literature [[6.1]](https://consensus.app/papers/nguyen-hoang-segmentanytooth-an-opensource-deep-learning/w:d5d8ce65-1828-40e8-9508-c356993032e4/) [[6.3]](https://consensus.app/papers/nguyen-hoang-segmentanytooth-an-opensource-deep-learning/w:d5d8ce65-1828-40e8-9508-c356993032e4/).

Two cautions on data blocks. Photographic assessment of spacing is intrinsically unreliable — human agreement for spacing was low (k = −0.039 to 0.237) versus substantial for crowding (k = 0.493–0.602) [[12.1]](https://consensus.app/papers/low-song-assessing-orthodontic-treatment-need-in-virtual/w:086a4826-5c0c-4d8f-bb20-0b331da0c7af/), so a one-class spacing benchmark inherits label noise that no architecture fixes. And CBCT-based AI detection of crowding/spacing showed sensitivity of only 28.8–42.0% for crowding and 10–25% for spacing [[13.1]](https://consensus.app/papers/kazimierczak-wanczura-accuracy-of-artificial-intelligencebased-detection/w:7838f447-5cbe-4c80-aa2d-0a61b472086b/) [[13.2]](https://consensus.app/papers/kazimierczak-wanczura-accuracy-of-artificial-intelligencebased-detection/w:7838f447-5cbe-4c80-aa2d-0a61b472086b/), so CBCT-derived labels are not a valid substitute reference for a photograph model.

## Where Published Targets Are Not Comparable

Most headline numbers cannot be transferred to your benchmark. **mAP50 on 17 IOTN classes** [[4.1]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) is not comparable to a two-class crowding/spacing mAP — class count, box definition, and IoU threshold all differ, and the same study excluded two classes for insufficient examples [[4.4]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/). **Dice coefficients** [[6.2]](https://consensus.app/papers/nguyen-hoang-segmentanytooth-an-opensource-deep-learning/w:d5d8ce65-1828-40e8-9508-c356993032e4/) measure segmentation overlap, not detection of a crowding event, and say nothing about your classification head. **ICC and MAD against IOS** [[1.1]](https://consensus.app/papers/hertig-nistelrooij-quantitative-tooth-crowding-analysis-in-occlusal/w:84f82da3-850e-4548-a306-5856afffb57f/) are continuous-agreement metrics, not detection metrics, and a model can score well on ICC while missing discrete crowded cases entirely. **Weighted kappa for three-level severity** [[7.2]](https://consensus.app/papers/ryu-kim-evaluation-of-artificial-intelligence-model-for/w:f1d65f96-0599-4bc8-b989-6703fbfe9e9d/) collapses to a different chance-correction under a binary label. Finally, several studies use balanced or enriched samples — 40 images per severity class [[9.2]](https://consensus.app/papers/wafaie-basyouni-diagnostic-accuracy-of-generative-large-language/w:1b107211-5c3f-4740-8ab6-007ed0a7d800/) — which inflates accuracy relative to natural prevalence and makes reported percentages non-transferable to an unselected test set.

The broader methodological gap is consistent: reviews converge on single-center cohorts, small samples, heterogeneous capture, and limited external validation [[4.5]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/), and the field still lacks a public, multi-center, tooth-level benchmark with matched IOS ground truth [[8.4]](https://consensus.app/papers/wangrao-deng-dental-crowding-categorization-network-dccnet/w:e6f60f20-71c3-4221-964d-0d902a52ffd4/). Until one exists, the defensible path is to report your two-class results alongside a contact-point or width-error metric so they can be compared to the geometry literature rather than to incomparable classification percentages.
 
_These search results were found and analyzed using Consensus, an AI-powered search engine for research. Try it at https://consensus.app. © 2026 Consensus NLP, Inc. Personal, non-commercial use only; redistribution requires copyright holders’ consent._
 
## References
 
`1.` Hertig G, Van Nistelrooij N, Schols JG, Xi T, Vinayahalingam S, Patcas R. Quantitative tooth crowding analysis in occlusal intra-oral photographs using a convolutional neural network.. *European journal of orthodontics.* 2025;47. doi:10.1093/ejo/cjaf025
 
> [1.1] Results: The model correlated well with the consensus measurement, and proved to be reliable (ICC = 0.900) and accurate (MAD = 0.36 mm) for anterior crowding assessment and Little Irregularity Index alike (ICC = 0.930; MAD = 0.74 mm). (Results)
 
> [1.2] The CNN was modeled to detect teeth boundaries, contact points and contact point displacements on photographs. (Methods)
 
`2.` Kanemeier M, Ergün T, Stamm T, Middelberg C, Schmid JQ. Automated measurement of Little’s Irregularity Index on intraoral photographs using a convolutional neural network. *BMC Oral Health.* 2026;26:1748. doi:10.1186/s12903-026-09870-7
 
> [2.1] Results: The model demonstrated precise localisation of contact points, with a mean radial error of 0.55 ± 0.22 mm. (Results)
 
> [2.2] For LII, Bland-Altman analysis revealed a significant bias of 1.07 mm, with limits of agreement ranging from -1.36 mm to 3.50 mm. (Results)
 
> [2.3] Since the limits of agreement were wider than the predefined equivalence threshold, the proposed model can currently only be recommended as a complementary tool. (Conclusion)
 
`3.` Li L, Shi Y, Wang D, et al. Automatic estimation of single-tooth width from standardized two-dimensional occlusal photographs using deep learning. *Head & Face Medicine.* 2026;22:41. doi:10.1186/s13005-026-00605-1
 
> [3.1] RESULTS: The deep learning model demonstrated high accuracy across 12,079 teeth: MAE = 0.34 mm (95% confidence interval [CI]: 0.33–0.34); RMSE = 0.44 mm; R² = 0.94. (Results)
 
> [3.2] External validation on 2,328 independent teeth demonstrated consistent performance (MAE = 0.33 mm, RMSE = 0.42 mm). (Results)
 
> [3.3] Following the screening process, the final study cohort comprised 506 eligible patients (193 males, 313 females; mean age 20.0±7.9 years) from the Main Department, forming the internal dataset, and 97 qualified patients (38 males, 59 females; mean age 20.3±8.0 years) from the Secondary Treatment Center, forming the independent external test set. (Methods)
 
`4.` Nebiaj A, Mühling M, Freisleben B, Sayahpour B. Multi-Class Malocclusion Detection on Standardized Intraoral Photographs Using YOLOv11. *Dentistry Journal.* 2026;14:60-60. doi:10.3390/dj14010060
 
> [4.1] Results: Across 15 analyzed classes, the model achieved 87.8% mAP50, 76.9% macro-P, and 86.1% macro-R. (Results)
 
> [4.2] The highest per-class AP50 was observed for Deep bite (98.8%), Diastema (97.9%), Angle Class II canine (97.5%), Anterior open bite (92.8%), Midline shift (91.8%), Angle Class II molar (91.1%), Spacing (91%), and Crowding (90.1%). (Results)
 
> [4.3] Methods: An anonymized dataset of 5854 intraoral photographs (frontal occlusion; right/left buccal; maxillary/mandibular occlusal) was labeled according to standardized instructions derived from the Index of Orthodontic Treatment Need (IOTN) A total of 17 clinically relevant classes were annotated with bounding boxes. (Methods)
 
> [4.4] Due to an insufficient number of examples, two malocclusions (transposition and non-occlusion) were excluded from our quantitative analysis. (Methods)
 
> [4.5] Despite this momentum, reviews converge on persistent methodological gaps: predominantly single-center cohorts; small sample sizes; heterogeneous lighting, retraction, and magnification; limited external validation; and incomplete transparency around labeling rules and failure analyses [10,11]. (Introduction)
 
`5.` Hatoum H, Talaat WM, Kaboudan A, et al. Maxillary crowding and spacing: validation of an artificial intelligence model vs. digitally assisted human observer. *Journal of Orofacial Orthopedics / Fortschritte der Kieferorthopädie.* 2026. doi:10.1007/s00056-025-00634-6
 
> [5.1] The YOLO (You Only Look Once) 8 Pose Model was generated using a training and validation dataset (832 images). (Methods)
 
> [5.2] Results: The model achieved an overall accuracy of 90%. (Results)
 
> [5.3] A strong correlation (> 0.92) between manual and AI TSALD measurements indicated high reliability and potential interchangeability. (Results)
 
`6.` Nguyen KD, Hoang HT, Doan HT, Dao KQ, Wang D, Hsu M. SegmentAnyTooth: An open-source deep learning framework for tooth enumeration and segmentation in intraoral photos. *Journal of Dental Sciences.* 2025;20:1110-1117. doi:10.1016/j.jds.2025.01.003
 
> [6.1] You Only Look Once 11 (YOLO11) nano models were trained for tooth localization and enumeration, followed by Light Segment Anything in High Quality (Light HQ-SAM) for segmentation using an active learning approach. (Methods)
 
> [6.2] Results: SegmentAnyTooth demonstrated high segmentation accuracy, with mean Dice similarity coefficients (DSC) of 0.983 ± 0.036 for upper occlusal, 0.973 ± 0.060 for lower occlusal, and 0.920 ± 0.063 for frontal views. (Results)
 
> [6.3] To address these limitations, we developed SegmentAnyTooth, an open-source deep learning framework for accurate tooth segmentation and enumeration across five standard intraoral views. (Methods)
 
> [6.4] Furthermore, the lack of accessible source code significantly restricts broader adoption and replication in subsequent studies. (Introduction)
 
`7.` Ryu J, Kim Y, Kim T, Jung S. Evaluation of artificial intelligence model for crowding categorization and extraction diagnosis using intraoral photographs. *Scientific Reports.* 2023;13:5177-5177. doi:10.1038/s41598-023-32514-7
 
> [7.1] The maxillary and mandibular VGG19 models showed minimum mean errors of 0.84mm and 1.06mm for teeth landmark detection, respectively. (Results)
 
> [7.2] Analysis of Cohen’s weighted kappa coefficient indicated that crowding categorization performance was best in VGG19 (0.73), decreasing in the order of VGG16, ResNet101, and ResNet50. (Results)
 
`8.` Wangrao K, Deng Y, Cheng F, et al. Dental Crowding Categorization Network (DCC-Net): Explainable deep learning system for automatic categorization of dental crowding on intraoral photographs. *The Korean Journal of Orthodontics.* 2025;56:57-68. doi:10.4041/kjod25.078
 
> [8.1] Results: For the maxilla, the categorization accuracy, precision, recall, and F1-score were 0.7232, 0.7447, 0.6793, and 0.6962, respectively, whereas the corresponding values for categorization in the mandible were 0.7352, 0.7506, 0.6723, and 0.7019, respectively. (Results)
 
> [8.2] A multicenter dataset including 1,351 maxillary and 1,253 mandibular intraoral photographs was divided in an 8:2 ratio for model training and internal testing, and an additional 100 photographs were collected for external testing. (Methods)
 
> [8.3] The ALD was calculated as follows: The crowding level was classified into five categories as follows: “spacing” for ALD values below –0.5, “normal” for –0.5 to 0.5, “mild crowding” for 0.5 to 4, “moderate crowding” for 4 to 8, and “severe crowding” for values over 8 (all in “mm”).20 (Methods)
 
> [8.4] Moreover, further studies should aim to expand the dataset or establish a larger public dataset of intraoral photographs with matched IOS data for further research. (Discussion)
 
`9.` Wafaie K, Basyouni ME, Bhattacharjee T, Prasad S, Daraqel B, Mohammed H. Diagnostic accuracy of generative large language artificial intelligence models for the assessment of dental crowding. *BMC Oral Health.* 2025;25:1558-1558. doi:10.1186/s12903-025-06960-w
 
> [9.1] Results: Claude 3.5 Sonnet successfully classified the severity of dental crowding in 50% of the images, followed by ChatGPT-4o mini (44%), and Copilot (34%). (Results)
 
> [9.2] If a disagreement occurred, the image in question was excluded and replaced with a subsequent one until 120 images representing balanced groups of 40 mild, moderate, and severe dental crowding were reached. (Methods)
 
`10.` Geçer RB, Tabancalı A, Hasgül Ç, Komar Eİ, Sarıoğlu ES, Dursun D. Diagnostic performance of a multimodal large language model in assessing the index of complexity, outcome, and need: comparison with orthodontist evaluation. *BMC Oral Health.* 2026;26:1775. doi:10.1186/s12903-026-09094-9
 
> [10.1] ICC values for the total ICON score were 0.463 for photographs (moderate reliability) and 0.154 for models (poor reliability). (Results)
 
`11.` Alrasheed WA, Owayda AM, Hajeer MY, Khattab TZ, Murad RM, Almahdi WH. Validity and Reliability of Intraoral and Plaster Models’ Photographs in the Assessment of Little's Irregularity Index, Tooth Size-Arch Length Discrepancy, and Bolton's Analysis. *Cureus.* 2022;14:e23067-e23067. doi:10.7759/cureus.23067
 
> [11.1] Results The intraclass correlation coefficients (ICCs) of measurements made on intraoral photographs and photographs of plaster models were high (ranging from 0.90 to 0.99 and from 0.88 to 0.99, respectively), indicating a high level of agreement with the gold standard measurements. (Results)
 
`12.` Low Y, Song YL, Yow M, Wong HC, Tan ELY. Assessing orthodontic treatment need in virtual consultations: A comparative analysis of photographic evaluations and clinical grading. *APOS Trends in Orthodontics.* 2025;16:39-45. doi:10.25259/apos_222_2024
 
> [12.1] Across all groups, agreement was substantial for photographs depicting crowding (k = 0.493–0.602) and low for spacing (k = −0.039–0.237). (Results)
 
`13.` Kazimierczak N, Wanczura Ł, Kulczyk T, et al. Accuracy of artificial intelligence-based detection of dental crowding and spacing on cone-beam computed tomography. *BMC Oral Health.* 2026;26:2074. doi:10.1186/s12903-026-09405-0
 
> [13.1] Results: At the tooth-pair level, sensitivity for crowding ranged from 28.8% to 42.0%, whereas specificity remained high (81.9-88.9%). (Results)
 
> [13.2] Spacing detection was poor (sensitivity 10-25%). (Results)


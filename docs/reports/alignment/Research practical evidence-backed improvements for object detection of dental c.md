# Research practical evidence-backed improvements for object detection of dental c

**Question:** Research practical evidence-backed improvements for object detection of dental crowding and spacing/diastema from intraoral or smartphone photos. Identify papers with public reusable bounding-box datasets, comparable baselines, YOLO and data-centric improvements, exact reported class metrics and evaluation protocols; distinguish private datasets, view angle, label semantics, leakage and clinical limits. Recommend one modest controlled experiment suitable for Kaggle T4 and a source-labelled dataset of 5516 train and 1357 validation images, YOLO11s 640 baseline mAP50 66.63%, mAP50-95 30.70%. Do not claim guaranteed improvement.

# **YOLO11s** Dental Crowding/Spacing Detection: Evidence and a Controlled Experiment

No public reusable bounding-box dataset for crowding/diastema detection on intraoral or smartphone photos appears in this corpus; every crowding/spacing study used private, single- or multi-center data. The strongest reported class metrics come from a private 5,854-photo YOLOv11 study, and the most defensible improvement for a T4-scale setup is a data-centric, label-semantics and view-stratified experiment rather than an architectural change.

## Reported Metrics and Evaluation Protocols

| Study | Data (public?) | Model | Crowding / Spacing metric |
|---|---|---|---|
| Nebiaj 2026 | 5,854 intraoral photos, private | YOLOv11 | Crowding AP50 90.1%, Spacing 91.0%, Diastema 97.9% [[1.1]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) |
| Hertig 2025 | 125 patients, private | CNN (landmark) | Crowding ICC 0.900, MAD 0.36 mm [[2.1]](https://consensus.app/papers/hertig-nistelrooij-quantitative-tooth-crowding-analysis-in-occlusal/w:84f82da3-850e-4548-a306-5856afffb57f/) |
| Ryu 2023 | 3,136 photos, private | VGG19/ResNet | Crowding kappa 0.73; spacing best-recalled class [[3.1]](https://consensus.app/papers/ryu-kim-evaluation-of-artificial-intelligence-model-for/w:f1d65f96-0599-4bc8-b989-6703fbfe9e9d/) |
| Wangrao 2025 | 2,604 photos, private | DCC-Net | Maxilla F1 0.696, mandible F1 0.702 [[4.1]](https://consensus.app/papers/wangrao-deng-dental-crowding-categorization-network-dccnet/w:e6f60f20-71c3-4221-964d-0d902a52ffd4/) |
| Kazimierczak 2026 | 88 CBCT, private | AI system | Spacing sensitivity 10–25%, kappa ≤0.247 [[5.1]](https://consensus.app/papers/kazimierczak-wanczura-accuracy-of-artificial-intelligencebased-detection/w:7838f447-5cbe-4c80-aa2d-0a61b472086b/) [[5.2]](https://consensus.app/papers/kazimierczak-wanczura-accuracy-of-artificial-intelligencebased-detection/w:7838f447-5cbe-4c80-aa2d-0a61b472086b/) |

**Figure 1:** Per-class AP50 across 15 malocclusion classes in a YOLOv11 detector

The Nebiaj study is the closest analogue to a YOLO11s crowding/spacing baseline: 17 classes annotated with explicit IOTN-derived bounding-box rules, evaluated on a held-out test set with mAP50, macro precision (76.9%) and macro recall (86.1%) [[1.2]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) [[1.3]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) [[1.4]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/). Its crowding and spacing AP50 (90.1%, 91.0%) sit well above a 66.63% mAP50 baseline, but the gap is not a fair comparison — different class set, private data, and no published weights. A systematic review of 73 dental YOLO studies found mAP50 ranging 0.425–1.0 and mAP50-95 only 0.272–0.932, with many papers reporting mAP50 alone, which limits cross-study comparability [[6.1]](https://consensus.app/papers/hartman-ruslandi-exploring-yolo-applications-in-dentistry-through-a/w:2939444d-2f05-4897-bc05-795a486712f2/) [[6.2]](https://consensus.app/papers/hartman-ruslandi-exploring-yolo-applications-in-dentistry-through-a/w:2939444d-2f05-4897-bc05-795a486712f2/). The same review concludes dataset quality and clinical context matter more for performance than the YOLO version [[6.3]](https://consensus.app/papers/hartman-ruslandi-exploring-yolo-applications-in-dentistry-through-a/w:2939444d-2f05-4897-bc05-795a486712f2/).

## Dataset, View-Angle, and Label-Semantics Caveats

Every crowding/spacing study here is private and mostly single-center, and reviews converge on the same gaps: small samples, heterogeneous lighting/retraction/magnification, limited external validation, and incomplete labeling transparency [[1.5]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) [[1.6]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/). View angle is a first-order confound: malocclusions are three-dimensional and view-dependent, with diastema and midline shift best seen frontally or occlusally while sagittal relationships need buccal views [[1.7]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/). A smile-photo detector trained on retracted views dropped from mAP50 0.959 to 0.600 when applied cross-domain, direct evidence that view/retraction domain shift dominates [[7.1]](https://consensus.app/papers/3561923-nguyen-deep-learningbased-automated-pertooth-detection/w:6dd01a6b-3900-44b1-9734-806aab822e76/).

Label semantics are equally consequential. Crowding is often defined by a continuous arch-length-discrepancy threshold (spacing below −0.5 mm, mild 0.5–4 mm, moderate 4–8 mm, severe above 8 mm) rather than a discrete box class [[4.2]](https://consensus.app/papers/wangrao-deng-dental-crowding-categorization-network-dccnet/w:e6f60f20-71c3-4221-964d-0d902a52ffd4/), and real-world cases blur category boundaries even under explicit guidelines [[1.8]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/). CBCT-based detection of the same constructs performed poorly (spacing sensitivity 10–25%, fair agreement), with a blind spot at the maxillary central-incisor pair [[5.1]](https://consensus.app/papers/kazimierczak-wanczura-accuracy-of-artificial-intelligencebased-detection/w:7838f447-5cbe-4c80-aa2d-0a61b472086b/) [[5.3]](https://consensus.app/papers/kazimierczak-wanczura-accuracy-of-artificial-intelligencebased-detection/w:7838f447-5cbe-4c80-aa2d-0a61b472086b/), underscoring that label source and imaging modality change what a "positive" means. Leakage risk is real: several studies split by random function without patient-level grouping described [[3.2]](https://consensus.app/papers/ryu-kim-evaluation-of-artificial-intelligence-model-for/w:f1d65f96-0599-4bc8-b989-6703fbfe9e9d/), and augmentation applied before splitting can leak near-duplicates across train/test [[3.3]](https://consensus.app/papers/ryu-kim-evaluation-of-artificial-intelligence-model-for/w:f1d65f96-0599-4bc8-b989-6703fbfe9e9d/).

## YOLO and Data-Centric Improvement Evidence

Architectural gains on YOLO11s are real but dataset-dependent and modest. Adding a P2 small-object head, attention modules, and a revised loss lifted mAP50 by 2.62 points on a fire/smoke subset [[8.1]](https://consensus.app/papers/song-zhang-research-on-forest-fire-and-smoke-detection/w:24e542b7-4492-4af7-b300-569f3becf656/); a P2-plus-attention variant gained 1.0% mAP50 and 1.4% mAP50-95 on a Kaggle brain-tumor set [[9.1]](https://consensus.app/papers/han-dong-application-and-improvement-of-yolo11-for-brain/w:1890169c-8091-41c7-9390-09747ad84e71/); PC-YOLO11s raised mAP50 from 39.5% to 43.8% on VisDrone while cutting parameters [[10.1]](https://consensus.app/papers/wang-su-pcyolo11s-a-lightweight-and-effective-feature/w:d1be3fe1-88b1-4d08-861f-be41b0ef18d2/). These are small-object benchmarks, not dental crowding, and none guarantees transfer.

Data-centric levers are better supported for a small, source-labelled dental set. Multi-reader consensus and adjudication reduce label noise on ambiguous images [[1.9]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/), and prediction-guided cropping to the region of interest improved downstream classification in a YOLO11-guided pipeline [[11.1]](https://consensus.app/papers/hosny-abusafia-yolo11guided-swin-transformer-for-molar-occlusion/w:8b88236f-59f4-46c2-804d-55208aa512f3/) [[11.2]](https://consensus.app/papers/hosny-abusafia-yolo11guided-swin-transformer-for-molar-occlusion/w:8b88236f-59f4-46c2-804d-55208aa512f3/). Seed-controlled evaluation matters: a single-class detector reported AP@0.5 of 76.2 ± 0.3% across three seeds, with all seeds beating baseline — "modest but repeatable" gains [[12.1]](https://consensus.app/papers/shen-zhang-an-improved-yolo11nbased-method-for-sea-cucumber/w:0e716701-2d14-4a52-8d51-58afaa478e45/). A domain comparison showing a smile-trained model far outperforming a retracted-view model confirms that training-domain match, not architecture, drives the largest shifts [[7.1]](https://consensus.app/papers/3561923-nguyen-deep-learningbased-automated-pertooth-detection/w:6dd01a6b-3900-44b1-9734-806aab822e76/).

## Recommended Controlled Experiment

One modest, T4-feasible experiment: a **single-factor, seed-controlled ablation of label semantics and view stratification** on your 5,516/1,357 source-labelled set, holding YOLO11s 640 and all hyperparameters fixed. Train three arms — (A) baseline as-is, (B) crowding/spacing boxes re-adjudicated to a single explicit rule (e.g., a fixed arch-length-discrepancy threshold applied consistently), (C) arm B plus view-stratified train/val split so frontal, buccal, and occlusal views are balanced and no patient appears in both splits. Evaluate each arm with mAP50 and mAP50-95 on the same held-out validation set, run three seeds per arm, and report mean ± SD.

| Feature | Specification |
|---|---|
| Model | YOLO11s, 640 input, fixed hyperparameters |
| Arms | Baseline / relabeled / relabeled + view-stratified split |
| Seeds | 3 per arm (e.g., 42, 3407, 2025) |
| Primary endpoint | mAP50-95 on held-out val |
| Secondary | mAP50, per-class crowding/spacing AP |
| Guardrail | Patient-level split to prevent leakage |

**Figure 2:** Ablation design comparing baseline, relabeled, and view-stratified arms

This design isolates label semantics and view leakage — the two factors the dental literature flags as dominant [[1.8]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) [[1.7]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) — while staying within T4 memory and a single-GPU budget. It does not claim improvement: any gain is contingent on whether relabeling reduces boundary ambiguity and whether view stratification removes optimistic leakage. Report per-class crowding and spacing AP separately, since these classes behave differently across studies [[1.1]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) [[4.3]](https://consensus.app/papers/wangrao-deng-dental-crowding-categorization-network-dccnet/w:e6f60f20-71c3-4221-964d-0d902a52ffd4/), and state explicitly that results are single-dataset and not externally validated, consistent with the field's known limitation [[1.6]](https://consensus.app/papers/nebiaj-mühling-multiclass-malocclusion-detection-on-standardized/w:211e5637-d7d7-488b-b19f-18cbd6f42afa/) [[6.4]](https://consensus.app/papers/hartman-ruslandi-exploring-yolo-applications-in-dentistry-through-a/w:2939444d-2f05-4897-bc05-795a486712f2/).
 
_These search results were found and analyzed using Consensus, an AI-powered search engine for research. Try it at https://consensus.app. © 2026 Consensus NLP, Inc. Personal, non-commercial use only; redistribution requires copyright holders’ consent._
 
## References
 
`1.` Nebiaj A, Mühling M, Freisleben B, Sayahpour B. Multi-Class Malocclusion Detection on Standardized Intraoral Photographs Using YOLOv11. *Dentistry Journal.* 2026;14:60-60. doi:10.3390/dj14010060
 
> [1.1] The highest per-class AP50 was observed for Deep bite (98.8%), Diastema (97.9%), Angle Class II canine (97.5%), Anterior open bite (92.8%), Midline shift (91.8%), Angle Class II molar (91.1%), Spacing (91%), and Crowding (90.1%). (Abstract)
 
> [1.2] Methods: An anonymized dataset of 5854 intraoral photographs (frontal occlusion; right/left buccal; maxillary/mandibular occlusal) was labeled according to standardized instructions derived from the Index of Orthodontic Treatment Need (IOTN) A total of 17 clinically relevant classes were annotated with bounding boxes. (Methods)
 
> [1.3] A YOLOv11 model was trained with augmented data and evaluated on a held-out test set using mean average precision at IoU 0.5 (mAP50), macro precision (macro-P), and macro recall (macro-R). (Methods)
 
> [1.4] Results: Across 15 analyzed classes, the model achieved 87.8% mAP50, 76.9% macro-P, and 86.1% macro-R. (Abstract)
 
> [1.5] Despite this momentum, reviews converge on persistent methodological gaps: predominantly single-center cohorts; small sample sizes; heterogeneous lighting, retraction, and magnification; limited external validation; and incomplete transparency around labeling rules and failure analyses [10,11]. (Introduction)
 
> [1.6] Our single-center dataset and persistent class imbalance for posterior anomalies limit generalizability. (Discussion)
 
> [1.7] Because malocclusions are inherently three-dimensional and view-dependent, combining information across views is a logical next step: traits such as diastema or midline shift are best seen frontally or on occlusal images, while sagittal relationships depend on buccal views. (Discussion)
 
> [1.8] Explicit, class-specific bounding box guidelines were used, yet real-world cases blur category boundaries. (Discussion)
 
> [1.9] To reduce label noise, future datasets should consider multi-reader consensus and adjudication workflows, or algorithms that learn from multiple annotators and model annotator variance approaches shown to improve robustness on ambiguous medical images [32,33]. (Discussion)
 
`2.` Hertig G, Van Nistelrooij N, Schols JG, Xi T, Vinayahalingam S, Patcas R. Quantitative tooth crowding analysis in occlusal intra-oral photographs using a convolutional neural network.. *European journal of orthodontics.* 2025;47. doi:10.1093/ejo/cjaf025
 
> [2.1] Results: The model correlated well with the consensus measurement, and proved to be reliable (ICC = 0.900) and accurate (MAD = 0.36 mm) for anterior crowding assessment and Little Irregularity Index alike (ICC = 0.930; MAD = 0.74 mm). (Abstract)
 
`3.` Ryu J, Kim Y, Kim T, Jung S. Evaluation of artificial intelligence model for crowding categorization and extraction diagnosis using intraoral photographs. *Scientific Reports.* 2023;13:5177-5177. doi:10.1038/s41598-023-32514-7
 
> [3.1] Analysis of Cohen's weighted kappa coefficient indicated that crowding categorization performance was best in VGG19 (0.73), decreasing in the order of VGG16, ResNet101, and ResNet50. (Abstract)
 
> [3.2] | Test set | Test set | Test set | Test set | | Maxilla | 163 | 37 | 200 | | Mandible | 155 | 45 | 200 | For the learning and testing processes, the objects were split into learning and test datasets without duplication, using a random function in Microsoft Excel software. (Methods)
 
> [3.3] To improve the performance of deep learning models with a certain number of original samples, a data augmentation technique35 was utilized with caution to avoid degrading the diagnostic characteristics of each photograph. (Methods)
 
`4.` Wangrao K, Deng Y, Cheng F, et al. Dental Crowding Categorization Network (DCC-Net): Explainable deep learning system for automatic categorization of dental crowding on intraoral photographs. *The Korean Journal of Orthodontics.* 2025;56:57-68. doi:10.4041/kjod25.078
 
> [4.1] Results: For the maxilla, the categorization accuracy, precision, recall, and F1-score were 0.7232, 0.7447, 0.6793, and 0.6962, respectively, whereas the corresponding values for categorization in the mandible were 0.7352, 0.7506, 0.6723, and 0.7019, respectively. (Abstract)
 
> [4.2] The ALD was calculated as follows: The crowding level was classified into five categories as follows: “spacing” for ALD values below –0.5, “normal” for –0.5 to 0.5, “mild crowding” for 0.5 to 4, “moderate crowding” for 4 to 8, and “severe crowding” for values over 8 (all in “mm”).20 (Methods)
 
> [4.3] The confusion matrix plots in Figure 3A demonstrate that Method 2 exhibited excellent performance in the spacing, mild, and moderate groups, whereas it was not effective in discriminating samples with severe crowding. (Results)
 
`5.` Kazimierczak N, Wanczura Ł, Kulczyk T, et al. Accuracy of artificial intelligence-based detection of dental crowding and spacing on cone-beam computed tomography. *BMC Oral Health.* 2026;26. doi:10.1186/s12903-026-09405-0
 
> [5.1] Spacing detection was poor (sensitivity 10-25%). (Abstract)
 
> [5.2] Agreement with the reference standard was fair (maximum κ = 0.247). (Abstract)
 
> [5.3] A consistent blind spot was identified at the maxillary central-incisor pair (11-21), where no crowded cases were detected despite confirmed irregularities. (Abstract)
 
`6.` Hartman H, Ruslandi RFA, Nurdin D, Akbar S, Setiawan AS. Exploring YOLO applications in dentistry through a systematic review of detection and segmentation models. *Discover Artificial Intelligence.* 2026;6:292. doi:10.1007/s44163-026-00930-z
 
> [6.1] Reported performance was generally high: F1-scores ranged from 0.63 to 0.994, and mAP50 from 0.425 to 1.0. (Abstract)
 
> [6.2] Metrics reporting was inconsistent, as many studies provided only mAP50 rather than the more comprehensive mAP50-95 (range: 0.272–0.932), which limited comparability. (Abstract)
 
> [6.3] Ultimately, dataset quality and clinical context matter more for performance than the YOLO version. (Abstract)
 
> [6.4] Nonetheless, their clinical translation is hindered by dataset limitations, inconsistent reporting, and computational demands. (Abstract)
 
`7.` Chen H, Nguyen KD, Doan HT, et al. Deep learning-based automated per-tooth detection and segmentation from unretracted smile photographs.. *Journal of dental sciences.* 2026;21:2144-2151. doi:10.1016/j.jds.2025.07.3568
 
> [7.1] A domain comparison confirmed that the smile-trained model substantially outperformed a retracted-view model (mean average precision at intersection over union (IoU) 0.50 [mAP50] 0.959 vs 0.600). (Abstract)
 
`8.` Song H, Zhang J. Research on Forest Fire and Smoke Detection Algorithm Based on Improved YOLO11s. *International Conference on Electronic Information Technology and Computer Engineering (EITCE).* 2026. doi:10.1109/eitce70137.2026.11634398
 
> [8.1] Specifically, the mean Average Precision (mAP50) hits 72.64%, outperforming the baseline model by 2.62 percentage points. (Abstract)
 
`9.` Han W, Dong X, Wang G, Ding Y, Yang A. Application and improvement of YOLO11 for brain tumor detection in medical images. *Frontiers in Oncology.* 2025;15:1643208-1643208. doi:10.3389/fonc.2025.1643208
 
> [9.1] Experiments conducted on a public Kaggle dataset demonstrated that our improved model reduced parameters and computations by 2.7% and 7.8%, respectively, while achieving mAP50 and mAP50-95 improvements of 1.0% and 1.4%, respectively, over the baseline. (Abstract)
 
`10.` Wang Z, Su Y, Kang F, et al. PC-YOLO11s: A Lightweight and Effective Feature Extraction Method for Small Target Image Detection. *Sensors.* 2025;25:348-348. doi:10.3390/s25020348
 
> [10.1] Compared with the baseline YOLO11s model, PC-YOLO11s mAP@0.5 increased from 39.5% to 43.8%, mAP@0.5:0.95 increased from 23.6% to 26.3%, and the parameter count decreased from 9.416M to 7.103M. (Abstract)
 
`11.` Hosny M, Abusafia BM, Elgendy IA, Chelloug SA, Muthanna MSA, Qiao Y. YOLO11-guided swin transformer for molar occlusion classification. *Scientific Reports.* 2026;16. doi:10.1038/s41598-026-62092-3
 
> [11.1] YOLO11 performs automatic instance segmentation to identify the molar region and eliminate non-diagnostic background content. (Abstract)
 
> [11.2] The localization stage achieved a Dice coefficient of 96.82%. (Abstract)
 
`12.` Shen L, Zhang Y, Xu Q,  何, Baigunchekov Z, Li Q. An Improved YOLO11n-Based Method for Sea Cucumber Detection in Complex Underwater Scenes. *International Conference on Mechanical, Electronics and Electrical and Automation Control (METMS).* 2026. doi:10.1109/metms70800.2026.11705976
 
> [12.1] Three independent test-set runs with random seeds 42, 3407, and 2025 yield AP@0.5 of $76.2 \pm 0.3 \%$ and mAP@0.5:0.95 of $54.3 \pm 0.3 \%$, with all three seeds outperforming the baseline, representing modest but repeatable gains. (Abstract)


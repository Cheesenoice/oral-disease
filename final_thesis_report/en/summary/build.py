"""Build the English Form 11 defense handout from project evidence."""
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
from PIL import Image
import csv,json
O=Path(__file__).resolve().parent
R=O.parents[2]
A=R/'defense_slides/code/intro20/assets'
D=Document()
s=D.sections[0]
s.page_width=Cm(21); s.page_height=Cm(29.7)
s.left_margin=Cm(3);s.right_margin=s.top_margin=s.bottom_margin=Cm(2)
s.header_distance=s.footer_distance=Cm(1)
navy='000000';teal='000000';gray='383838'
for style in ['Normal','Heading 1','Heading 2','Heading 3']:
 st=D.styles[style];st.font.name='Times New Roman';st.font.size=Pt(12 if style=='Normal' else 15 if style=='Heading 1' else 13)
 st.font.color.rgb=RGBColor.from_string('000000' if style=='Normal' else navy)
 st.paragraph_format.space_before=Pt(3);st.paragraph_format.space_after=Pt(3);st.paragraph_format.line_spacing=1.12
 for node in st.element.xpath('.//w:rFonts'):
  for k in list(node.attrib):
   if 'theme' in k.lower():del node.attrib[k]
def run(p,t,size=12,b=False,c='000000',it=False):
 r=p.add_run(t);r.font.name='Times New Roman';r.font.size=Pt(size);r.bold=b;r.italic=it;r.font.color.rgb=RGBColor.from_string(c);return r
def field(p,code):
 e=OxmlElement('w:fldSimple');e.set(qn('w:instr'),code);p._p.append(e)
for head,p in [(1,s.header.paragraphs[0]),(0,s.footer.paragraphs[0])]:
 p.style=D.styles["Normal"]
 p.paragraph_format.tab_stops.add_tab_stop(Cm(15.95),WD_TAB_ALIGNMENT.RIGHT)
 run(p,'PTIT    Graduation Project Summary' if head else 'Group E11',10,True,teal)
 run(p,'\tDentalSelfie    2026' if head else '\t',10,False,gray)
 if not head:field(p,'PAGE');run(p,'  /  ',10);field(p,'NUMPAGES')
def para(t,b=''):
 p=D.add_paragraph();p.alignment=3
 if b:run(p,b+'  ',12,True,teal)
 run(p,t)
def h(t,level=2,new=False):
 p=D.add_heading(t,level);p.paragraph_format.page_break_before=new;p.paragraph_format.space_before=Pt(0 if new else 8)
 if level==2 and new:p.runs[0].font.size=Pt(15)
 if level==3:p.runs[0].font.color.rgb=RGBColor.from_string(teal)
def page(t):h(t,2,True)
def sub(t):h(t,3)
def note(t):
 p=D.add_paragraph();run(p,t,10.5,False,gray,True)
def table(widths,rows,nums=(),size=11,flow=False):
 t=D.add_table(rows=0,cols=len(widths));t.autofit=False
 for c,w in zip(t.columns,widths):c.width=Cm(w)
 for i,row in enumerate(rows):
  assert len(row)==len(widths)
  r=t.add_row();pr=r._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  if i==0:pr.append(OxmlElement('w:tblHeader'))
  for j,(c,v,w) in enumerate(zip(r.cells,row,widths)):
   c.width=Cm(w);c.vertical_alignment=1
   bg=('FFFFFF' if j%2 else 'E8E8E8') if flow else (navy if not i else ('ECECEC' if i%2 else 'F8F8F8'))
   e=OxmlElement('w:shd');e.set(qn('w:fill'),bg);c._tc.get_or_add_tcPr().append(e)
   p=c.paragraphs[0];p.alignment=1 if flow else 2 if j in nums else 0
   f=p.paragraph_format;f.space_before=f.space_after=Pt(5);f.line_spacing=1.03
   run(p,str(v),size,flow or i==0 or j==0,teal if flow else 'FFFFFF' if i==0 else navy)
def flow(*steps):
 row=[]
 for a in steps:row.extend([a,'→'])
 table([(16-.96*(len(steps)-1))/len(steps) if i%2==0 else .96 for i in range(len(row)-1)],[row[:-1]],size=11,flow=True)
def pic(names,height,cap):
 paths=[A/(n+'.png') if isinstance(n,str) else n for n in names]
 ratios=[Image.open(n).width/Image.open(n).height for n in paths]
 height=min(height,(15.78-.32*(len(paths)-1))/sum(ratios))
 p=D.add_paragraph();p.alignment=1;p.paragraph_format.line_spacing=1;p.paragraph_format.keep_with_next=True
 for i,n in enumerate(paths):
  if i:run(p,'   ',10)
  p.add_run().add_picture(str(n),height=Cm(height))
 note(cap)
def ref(t):note('Project evidence. '+t)
def pct(v):return v+'%'
p=D.add_paragraph();p.alignment=1;run(p,'GRADUATION PROJECT SUMMARY REPORT',16,True,navy)
h('1. Graduation project title',1)
para('Development of an AI-Integrated Mobile Application for Oral Disease Screening and Health Monitoring')
h('2. Student team',1)
table([4.2,7.1,4.7],[['Student ID','Full name','Class'],['N22DCCN188','Huỳnh Hữu Trí','E22CQCN02-N'],['N22DCAT004','Nguyễn Việt Anh','E22CQCN02-N'],['N22DCDK078','Đinh Trí Tài','E22CQCN02-N']],size=12)
h('3. Supervisor',1)
para('Nguyễn Minh Tuấn, Ph.D., Posts and Telecommunications Institute of Technology, Ho Chi Minh City.')
h('4. Project objectives',1)
para('DentalSelfie helps a patient show a dentist where a concern appears in a photograph. The patient chooses dental health or smile alignment. The app marks regions on the image, saves the scan and lets the patient share a question with a dentist.')
para('We set three objectives. First, locate five visible findings without requiring users to name a condition. Second, run the detectors offline on Android. Third, let a dentist inspect the original image and let patients check the sources behind an explanation.')
sub('Scope of the evidence')
para('The prototype localizes possible findings. A box does not establish a diagnosis, and an image without boxes cannot rule out disease. Monitoring consists of dated photographs, review and follow-up records. We did not validate a measure of disease progression.')
sub('Guide to the defense')
table([12.9,3.1],[['Question','Pages'],['How did the team divide the work and prepare the data?','2–3'],['Which experiments changed each detector?','4–9'],['What happened on the source tests and on Android?','10–11'],['How do review, evidence retrieval and appointments work?','12–14'],['What can the team conclude?','15']],(1,))
h('5. Results achieved',1,True)
h('5.1  From a photograph to a reviewable case')
para('A patient may recognize a problem without knowing which model to run. We therefore let the patient choose a purpose. The app runs the relevant detectors in sequence and draws their predictions on a single photograph.')
pic(['intro/home','intro/health','intro/smile'],8.4,'Figure 1. The Android home screen and results for Dental health and Smile alignment, from left to right. Each mode can display more than one type of finding.')
flow('Capture or import','Choose a mode','Run 3 or 2 models','Save and review')
sub('Individual responsibilities')
table([3.6,6.2,6.2],[['Student','Research responsibility','Application and defense'],['Huỳnh Hữu Trí','Crowding, spacing, multiscale training and transfer from tooth masks.','Camera, gallery, preview and mode selection. Presents the system and test results.'],['Nguyễn Việt Anh','Caries and calculus, image quality and comparisons across views.','ONNX inference, coordinate mapping and scan history. Presents mobile optimization.'],['Đinh Trí Tài','Gingival regions, crop classification and healthy-image controls.','Case sharing, replies and scheduling. Presents retrieval and evidence review.']])
para('All three students reviewed image batches, checked label conversions and split assignments, compared training records and tested the integrated workflow.','Shared work.')
ref('English thesis, Team Work Plan. Group E11 assignment form. Application feature guide, sections 1–2.')
page('5.2  Data sources and annotation rules')
para('The source datasets label different findings. A photograph annotated for decay may also show calculus that the annotator never marked. We trained separate detectors so that a missing cross-dataset label would not automatically become a negative example.')
flow('Inspect source labels','Check geometry','Group related images','Lock the splits')
sub('Training and validation cohorts')
table([3.15,5.05,3.9,3.9],[['Target','Source','Train images / boxes','Val. images / boxes'],['Caries','Zenodo D1, 14827784','1,522 / 4,651','327 / 1,054'],['Gingival regions','Mendeley D2, 3253gj88rr v1','747 / 8,759','160 / 1,871'],['Calculus, close','Oral Hygiene Detection 2','156 / 156','127 / 127'],['Calculus, full','Singh868','97 / 1,073','26 / 291'],['Calculus, extra','Dental App and GigiKita','34 / 115','Training only'],['Crowding','GigiKita and FIPDZ','5,783 / 4,616','1,357 / 1,093'],['Spacing','Dental v1, normalized v2','15,030 / 8,223','477 / 215']],(2,3))
note('Counts refer to source boxes before sampling repeats. D2 excludes the additional weak labels from MIO. The same photograph can contribute to more than one task.')
sub('How a source label becomes a training target')
para('D1 already contains rectangles in LabelMe JSON. We converted the two corners to a center, width and height. Dividing horizontal values by image width and vertical values by height gives a YOLO row. Each row represents one region.')
para('Crowding and spacing required class filtering. Only 571 of 1,357 GigiKita validation images and 150 of 477 Dental v1 images had a target box. Empty target files mean that the source marked no such region. They do not certify a healthy mouth.')
sub('How we count regions')
para('A photograph can have several reference boxes. We match predictions to individual boxes, so one correct prediction on an image with three marked regions still leaves two regions undetected.')
sub('Controls against leakage')
para('We kept crops with their parent images, grouped observable duplicates and removed four Dental v1 training images close to validation counterparts. We used validation for model selection. Page 10 reports the later test audit and its limits.')
ref('Dataset overview notebook 00, preparation notebooks 01–02 and alignment manifests. No patient identifiers were inferred from filenames.')
page('5.3  Caries detection and image quality')
para('A dark area can be a shadow, a stain or an annotated lesion. The training target was the location of each source-marked region. We compared two compact detectors on the same 327 validation photographs containing 1,054 reference boxes.')
pic(['va/original','va/blur','va/caries'],4.45,'Figure 2. Original image, synthetic blur and an example detector overlay. The blur experiment changed the input while retaining the reference boxes.')
sub('A higher AP can coincide with more missed regions')
table([3.6,2.35,2.7,2.65,2.3,2.4],[['Model','AP50','AP50–95','Precision','Recall','Misses'],['YOLOv8n','93.54%','72.73%','78.71%','95.07%','52'],['YOLO26n','94.12%','73.01%','87.62%','85.96%','148']],(1,2,3,4,5))
para('Average precision (AP) summarizes the precision–recall curve. AP50 accepts a match when intersection over union (IoU) reaches 0.50. AP50–95 averages AP over ten thresholds from 0.50 to 0.95, so it rewards tighter boxes.')
para('At a fixed confidence cutoff of 0.25, YOLO26n made a larger share of correct predictions but missed 96 more reference regions than YOLOv8n. We selected YOLO26n for the prototype and retained a review control for lower-scoring regions.')
sub('Stress tests on the same images')
table([8,4,4],[['YOLO26n input','AP50','AP50–95'],['Original','94.12%','73.01%'],['Gaussian blur, radius 1.5','93.74%','72.69%'],['Brightness reduced to 65%','94.09%','71.90%'],['JPEG quality 35','93.91%','72.98%']],(1,2))
para('Blur caused 61 additional misses at the fixed cutoff even though AP50 fell by only 0.38 percentage points. A practical next step is to test a retake prompt on blurred phone photos.')
ref('Notebooks 03, 04 and 10.2. Matched CPU audit on D1. Precision, recall and misses use the fixed-cutoff comparison, unlike AP.')
page('5.4  Gingival regions and false alerts')
para('We first asked whether a model could grade an annotated gum region. A second experiment asked where to draw a box on the full photograph. These tasks have different inputs, labels and evaluation measures.')
pic(['tai/technical_01_bbox_crop'],5.35,'Figure 3. A D2 reference rectangle identifies the region used for the 224 × 224 classification crop. Providing this location makes classification a different task from detection.')
sub('Why overall accuracy was misleading')
table([7.1,2.65,2.9,3.35],[['Three-grade crop classifier','Accuracy','Macro-F1','Rare grade found'],['Custom CNN','71.61%','48.32%','0 of 49'],['ResNet18 from scratch','69.79%','55.42%','10 of 49'],['ResNet18 with class weighting, R2','69.11%','57.40%','20 of 49']],(1,2,3))
para('The custom CNN missed every example of the rare no-visible-sign grade. Macro-F1 gives the three grades equal weight and exposed this failure. The weighted model recovered 20 examples despite lower overall accuracy.')
sub('Full-image detection with weak supervision')
para('For screening, we merged mild and marked regions into one target and removed no-sign boxes. The first YOLOv8n reached 95.45% AP50 on D2, yet it flagged all 47 healthy images in an additional MIO evaluation at a 0.25 cutoff.')
flow('D2 boxes','Add MIO teacher boxes','Repeat healthy examples','Train YOLOv8n')
para('A teacher supplied 1,231 provisional boxes on 247 MIO training photographs. We sampled each healthy training image four times. The new detector reached 96.00% AP50 on D2. It flagged 59 of 65 positive and 31 of 47 healthy MIO images. False alerts remain frequent.')
ref('Notebooks 05–09 and 15.1–15.13. MIO provides image labels. Teacher boxes are model predictions, not expert annotations.')

page('5.5  Calculus across camera distances')
para('A close-up often contains one large annotated deposit. A full-mouth photograph can contain many small deposits along several teeth. We asked whether training on close-ups alone would transfer to the wider view.')
pic(['va/calc','probes/calculus_boxes'],5.95,'Figure 4. Close and wider views with detector overlays. The number and scale of candidates change with the field of view. The boxes are predictions.')
sub('Two validation views, one architecture')
table([7.8,4,4.2],[['YOLO26s training data','Close AP50','Full-view AP50'],['Close-ups only','75.54%','0.31%'],['Close-ups and full views','76.49%','54.50%'],['Extra data, continued training','79.83%','48.24%'],['Extra data, COCO initialization','81.11%','52.26%']],(1,2))
para('Adding full views raised full-view AP50 by 54.19 percentage points. This change mattered more than the later choice of initialization. The final training set contained 156 close-ups, 97 wider photographs and 34 additional images, with 89 repeat presentations for balance.')
sub('Why we kept the views separate')
para('The 127 close-up validation images represent only 12 visual groups. The wider cohort contains 26 photographs. Both contain marked calculus and may share related scenes. Neither estimates the false-alert rate in patients without calculus.')
para('The COCO-initialized model performed best on close-ups. The mixed model retained the highest full-view AP50. We deployed the former and report both views so that readers can see the trade-off. A new series of independently labeled full-mouth photographs is the priority for this detector.')
ref('Calculus notebooks 14.42–14.48. Oral Hygiene Detection 2, Singh868, Dental App and GigiKita. See page 10 for source-test overlap.')
page('5.6  Crowding and the scale of the dental arch')
para('A tooth can appear straight in isolation yet overlap its neighbor in the photograph. We retained the surrounding teeth so the detector could use orientation, alignment, partial occlusion and relative position. The labels identify crowded regions rather than individual angles.')
pic(['probes/crowding_input','probes/crowding_boxes','probes/crowding_altered'],3.75,'Figure 5. Input, original predictions and a half-size view with padding. At 0.25 confidence the count fell from three to one. Padding also changed.')
sub('Architecture and data')
para('We removed 265 repeated GigiKita images and five groups with conflicting labels. On 5,516 training images, switching from YOLO11s to YOLO26s raised validation AP50 from 67.26% to 68.75%. Adding 267 FIPDZ training images raised it to 69.76%, while precision fell from 71.04% to 68.46%.')
sub('A separate controlled comparison')
para('Both YOLO26s runs started from the same COCO weights and learned from 5,783 images for 35 epochs. One used a fixed size. The other varied input size between batches by up to 25% around 640 pixels. Both used the same 1,357 validation images.')
table([6,3.5,3,3.5],[['Training','Evaluation','AP50','AP50–95'],['Fixed size','640 px','68.31%','32.04%'],['Multiscale','640 px','69.80%','32.92%'],['Same multiscale weights','576 px','70.53%','32.55%']],(1,2,3))
pic(['tri/crowding'],5.1,'Figure 6. Validation AP50 during the paired runs at 640 px. The 576 px evaluation reused the multiscale weights.')
para('At 640 px, multiscale training gained 1.49 points. The Android configuration uses 576 px for 19% fewer input pixels, with a 0.37-point drop in AP50–95 relative to 640 px.')
ref('Alignment notebooks 16.21, 16.33, 16.42, 16.54 and 16.55. ')
page('5.7  Spacing and transfer from tooth masks')
para('A gap is defined by two adjacent tooth boundaries. We tested whether a detector could locate narrow gaps more reliably after learning tooth contours. Dental v1 covers spacing across the arch, while the intermediate task focuses on the two upper central incisors.')
pic([O/'tooth_masks_en.png'],8.8,'Figure 7. The IOP-Compass example shows the original view and masks for teeth 11 and 21. The Dental v1 box comes from a different photograph and marks the target gap.')
sub('How the two networks share information')
flow('COCO weights for YOLO26s-seg','Learn incisor masks','Copy 468 tensors','Train a gap detector')
para('Of 1,000 frontal IOP-Compass photographs inspected, 968 had both masks. The team trained YOLO26s-seg for 25 epochs. Each mask identifies the pixels belonging to one tooth. Dental v1 instead provides rectangular coordinates for visible gaps.')
para('We initialized a separate YOLO26s detector from COCO. We copied 468 compatible parameter and state arrays from the segmentation backbone and neck by matching their names and dimensions. The backbone extracts visual features and the neck combines features at several scales. The detector retained its own prediction head.')
sub('What changed after transfer?')
para('Direct training on Dental v1 gave 52.64% AP50. With the transferred initialization, AP50 reached 57.09% and precision rose from 55.76% to 66.14%. Recall fell from 55.81% to 53.02%. This trade-off motivated a separate comparison of box losses.')
ref('IOP-Compass preparation and alignment notebooks 16.62–16.64. The phone runs only the final detector, with no segmentation pass.')
page('5.8  A localization loss for narrow gaps')
para('Consider two equal boxes shifted horizontally by two pixels. For a width of 100 pixels, IoU is 98/102, or 96.08%. For a width of six pixels, it is 4/8, or 50%. The same absolute error can therefore make a small gap much harder to match.')
sub('Paired loss experiment')
para('Complete IoU (CIoU) accounts for overlap, center distance and aspect ratio. Normalized Wasserstein Distance (NWD) compares Gaussian representations of box centers and sizes. We combined the two penalties in the localization term and kept the remaining losses unchanged.')
p=D.add_paragraph();p.alignment=1;run(p,'Hybrid box penalty = 0.5 × CIoU loss + 0.5 × (1 − NWD)',13,True,teal)
para('The NWD scale was 17.79 pixels, the median square root of box area across 8,223 training boxes. M1 and M2 started independently from the same transferred weights.')
table([5.1,1.9,3,3,3],[['Dental v1, 477 images','Epochs','AP50','AP50–95','Recall'],['M0  Direct COCO','26','52.64%','22.40%','55.81%'],['M1  Transfer, CIoU','36','57.09%','22.42%','53.02%'],['M2  Transfer, hybrid','59','60.68%','24.29%','59.53%']],(1,2,3,4))
pic(['tri/spacing'],5.7,'Figure 8. Validation AP50 for CIoU and the hybrid. Both runs reached epoch 36. The hybrid continued to epoch 59.')
para('M2 gained 3.59 AP50 points and 6.51 recall points over M1 at the chosen checkpoints. At epoch 36, hybrid AP50 was higher (59.18% versus 56.83%), but recall was lower (56.28% versus 58.85%). The recall gain depends on checkpoint timing.','Interpretation.')
para('Adding 536 external crops raised AP50 to 62.29% but cut recall by 1.86 points. This exceeded our preset 1.50-point limit. We kept M2. Its loss adds no inference layers.')
ref('Spacing manuscript, paired comparison and training histories. Wang et al., A Normalized Gaussian Wasserstein Distance for Tiny Object Detection, arXiv:2110.13389.')
page('5.9  Source tests after model selection')
para('We froze all five checkpoints before opening the source tests. Evaluation used PyTorch on a computer at 640 pixels, except for crowding at 576 pixels. Validation guided model selection. Test results below measure performance on the original source splits.')
data={r['Cohort']:r for r in csv.DictReader((R/'docs/reports/heldout/comparison.csv').open(encoding='utf-8-sig'))}
targets=[('Caries, D1','caries'),('Gingiva, D2','gingiva'),('Crowding, GigiKita','crowding_gigi'),('Spacing, Dental v1','spacing_dental'),('Calculus, close','calculus_close'),('Calculus, full','calculus_full')]
tab=[['Target','Test images','Val. AP50','Test AP50','Val. AP50–95','Test AP50–95']]
for name,key in targets:
 r=data[key];tab.append([name,r['Images']]+[pct(r[k]) for k in ['Val50','AP50','Val50–95','AP50–95']])
table([4.1,1.8,2.35,2.35,2.7,2.7],tab,(1,2,3,4,5))
note('Calculus uses only target-positive images, 18 of 47 from Oral Hygiene and 122 of 867 from Singh868. All 160 D2 test images contain marked regions. These cohorts cannot estimate specificity on healthy mouths.')
sub('How much does suspected overlap matter?')
para('We compared test images against development records using available group identifiers, file hashes, source names and perceptual similarity, including reflections. For calculus we also matched local image features with SIFT and checked geometric consistency. These conservative rules can flag unrelated images or miss duplicates.')
tab=[['Source test','Flagged','Remaining','AP50 after screening','AP50–95 after screening']]
for name,key in targets:
 r=data[key+'_screen'];tab.append([name,str(int(data[key]['Images'])-int(r['Images'])),r['Images']]+([pct(r['AP50']),pct(r['AP50–95'])] if int(r['Images'])>5 else ['Too few','Too few']))
table([4.1,2.05,2.5,3.55,3.8],tab,(1,2,3,4))
para('Crowding dropped 2.97 AP50 points after screening. Spacing changed by only 0.04 points. The close-up calculus score of 97.93% rests on just 18 photographs, 17 of which triggered an overlap warning. We cannot infer reliable performance for new patients from this result.')
para('The second table is a sensitivity analysis. Patient independence remains unverified. Future model selection must keep these opened tests out of the tuning loop.')
ref('Frozen evaluation archive, docs/reports/heldout/comparison.csv. Each cohort has a score record, checkpoint digest, image manifest and screening flags.')
page('5.10  Android deployment and inference cost')
flow('Verify weights','Export ONNX','Compare boxes','Run offline')
para('The Android app uses ONNX Runtime to execute the relevant detectors one at a time on a background thread. It closes the previous session before loading the next. This limits simultaneous sessions but introduces loading work when the model changes.')
pic(['mobile/letterbox'],5.7,'Figure 9. Letterboxing preserves tooth proportions. The app resizes the longer side, adds gray padding and divides RGB values by 255 before inference.')
para('For a 1,280 × 960 image, scaling by 0.5 gives 640 × 480. Adding 80 pixels at the top and bottom makes a square. A model point (400, 240) maps back to (800, 320) after removing the padding and dividing by 0.5. On 25 model–image pairs, FP32 export changed coordinates by less than 0.00013 pixels.')
sub('Why the APK uses FP32')
m=json.loads((A.parent/'code/mobile.vi.json').read_text(encoding='utf8'))
table([4,3,3,3,3],[['Detector','FP32 MB','INT8 MB','FP32 ms','INT8 ms']]+[[n]+[v.replace(',','.') for v in r[1:5]] for n,r in zip(['Caries','Gingiva','Calculus','Crowding','Spacing'],m['bench'][1:])],(1,2,3,4))
note('Development CPU, ONNX Runtime 1.24.4. Median of 15 timed runs after three warm-ups, excluding image preparation. These are model times, not phone response times.')
para('Static INT8 quantization used 119–128 training images per model for MinMax calibration. Total storage fell from 136.49 to 37.39 MB. Four models ran slower, and box counts changed in seven of 25 comparisons. We retained FP32 pending device tests.')
para('With the network disabled on an Android 15 emulator, Dental health took 935 ms and Smile alignment took 1,178 ms. Each used a different photo once. They establish offline execution but do not rank the modes or predict ARM64 latency.','Offline check.')
ref('Android export manifest, quantization receipt and emulator captures. No physical-phone timing or peak RAM claim.')

page('5.11  Dentist review and the confidence threshold')
para('The dentist can compare a saved scan with a temporary review of the same photograph. This distinction matters when a patient asks why a second region appears during review.')
pic(['intro/saved','intro/lower'],9.65,'Figure 10. Saved result on the left and AI review on the right. The lower cutoff reveals an additional candidate. The original result remains available.')
flow('Open saved JPEG','Run one detector','Filter candidates','Inspect the region')
sub('What changes when the slider moves?')
table([4.15,3.05,3.1,5.7],[['Display cutoff','Region R1','Region R2','Visible result'],['25%','87.3%','Hidden','One candidate'],['7%','87.3%','11.8%','Two candidates']],(1,2))
para('AI review reruns the selected detector at a low threshold and temporarily stores its candidates. Moving the slider filters this list. It never retrains the model, changes a region’s score or overwrites the patient’s saved result.')
para('The control spans 5% to 100% in one-point steps. The plus and minus buttons move five points. A lower cutoff exposes weaker candidates and may increase false alerts. A higher cutoff can hide genuine findings. The dentist can zoom in and switch off the overlays to inspect the original pixels.')
para('An 11.8% score does not establish a second lesion. It identifies a candidate for human review. AI chat uses the saved context rather than the temporary review boxes.')
ref('Application feature guide, section 4.2. Android AI review and the web interface threshold control.')
page('5.12  RAG and traceable dental references')
para('The assistant uses retrieval-augmented generation (RAG). The phone filters and ranks 33 bilingual passages from 14 references. An online large language model (LLM) receives selected evidence and case context. The phone checks returned source IDs and displays up to three cited excerpts.')
flow('Question and case','Filter by topic','Select up to 6 passages','LLM answer and sources')
pic(['overview/ask','overview/ranking','overview/reader'],7.6,'Figure 11. The user can move from an answer to ranked evidence and a local PDF summary. The original publisher link opens separately.')
sub('Example query: “Does tooth decay need a filling?”')
para('In the recorded Vietnamese query, the term for caries selects seven eligible passages. The word “trám” matches a tag for fillings. After normalization, that one-word match earns three points on top of one topic point. The passage scores four. Six passages from three sources enter the evidence set.')
table([6.6,6.5,2.9],[['Source in this example','Reason for ranking','Score'],['Delphi consensus, 2019','Topic plus one matched word','4'],['NIDCR, Tooth Decay','Topic match only','1'],['ADA guideline, 2018','Topic match only','1']],(2,))
para('A document takes the highest score among its retrieved passages. Evidence bars express relative relevance, not clinical confidence. A priority rule gives an urgent card 100 points when warning terms match. The current method uses weighted phrases and topic rules, with no embedding index.')
para('The library covers decay, calculus, gum appearance, crowding, spacing and urgent concerns. It draws on NIDCR, NHS and Cleveland Clinic pages, guidelines, reviews and consensus reports. Checking a citation ID does not verify every claim in a generated answer.')
ref('RAG technical report, sections 4–6 and the 14-source register. Example references include PubMed 31444695 and 30261951.')
page('5.13  Clinic workflow and follow-up')
para('The prototype demonstrates four roles on one device. A local scan enters the clinic workflow when the patient confirms sharing. The dentist can then inspect the original image, record a private note and send a separate patient-facing reply.')
pic(['intro/calendar','intro/reception','intro/manager'],7.8,'Figure 12. The weekly calendar, reception work list and clinic overview use the same local appointment records.')
flow('Patient shares','Dentist replies','Reception offers a slot','Patient confirms')
sub('Who can change the case?')
table([3.3,7.1,5.6],[['Role','Action','Result to check'],['Patient','Select a scan, send a question and confirm or request a different time.','The case and visit status appear in My cases.'],['Dentist','Compare the saved image and AI review, then write a reply.','The patient sees the reply separately from internal notes.'],['Reception','Offer an available slot, mark attendance and record a callback.','The calendar and follow-up list reflect the change.'],['Manager','Review the workload, assign staff and open or close slots.','Staff can check availability in the shared calendar.']])
sub('Local storage and network boundary')
para('The user can review stored scans and read local PDF summaries offline. Generating a new answer or requesting online image interpretation requires connectivity. Staff record callbacks manually.')
para('Switching roles demonstrates the workflow on one installation. A clinic deployment would require separate authenticated accounts, controlled synchronization and tested access boundaries across devices.')
ref('Application feature guide, sections 1–8.')
h('6. Conclusions and future development',1,True)
para('DentalSelfie connects five on-device detectors to a review workflow. The patient can photograph a concern, save the marked image and submit a question. The dentist can inspect the original pixels and adjust the review threshold without changing what the patient saved.')
sub('What the experiments established')
para('The best choice depended on the task. In the paired crowding experiment, multiscale training gained 1.49 AP50 points at the same resolution. In spacing, transfer and the hybrid loss together raised validation AP50 from 52.64% to 60.68% without adding a second inference model.')
para('Source-test AP50 remained above 90% for caries and gingival regions. This does not establish safety on patient photographs. The gum detector still raised many alerts on healthy MIO images, and too few independent-looking calculus photographs remained after screening.')
sub('Next studies in order of priority')
table([4.2,6.45,5.35],[['Question','Proposed study','Evidence to collect'],['Will it generalize?','Recruit new participants, obtain consent and separate patients before training. Prioritize full-mouth calculus and healthy controls.','Dentist-reviewed boxes, missed regions and false alerts by view.'],['Can phones sustain it?','Repeat identical images on ARM64 devices. Separate cold starts from repeated scans.','Median and 95th-percentile latency, peak RAM and battery use.'],['Are answers supported?','Have dentists grade bilingual questions, citations and responses with insufficient evidence.','Retrieval coverage, citation support and unsafe omissions.'],['Can clinics share safely?','Test permission checks and concurrent booking on separate devices.','Access logs, consent withdrawal and scheduling conflicts.']])
sub('Where to verify the results')
para('Notebook 00 inventories the datasets. Notebooks 01–12 cover preparation, baseline models and error analysis. Tracks 14, 15 and 16 cover calculus, gingival regions and alignment. The source-test archive records image lists, model hashes and evaluator settings.')
note('Primary records: DentalSelfie English thesis, chapters 2–7. Group E11 spacing manuscript and experiment logs. Frozen tests in docs/reports/heldout. Android model manifest and the technical guides in report/07 and report/08.')
D.core_properties.title='DentalSelfie: Graduation Project Summary Report'
D.core_properties.author='Huỳnh Hữu Trí, Nguyễn Việt Anh and Đinh Trí Tài'
D.save(O/'DentalSelfie_E11_Form11_EN.docx')


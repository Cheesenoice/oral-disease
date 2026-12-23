import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
const dir=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'), root=path.join(dir,'inputs'), tmp=path.join(dir,'.build');
const req=createRequire(path.resolve(process.env.RUNTIME_NODE_MODULES,'..','main.js'));
const {Presentation,PresentationFile}=await import(pathToFileURL(req.resolve('@oai/artifact-tool')).href);
const sharp=req('sharp');
const deck=Presentation.create({slideSize:{width:1280,height:720}});
const ink='#112F3A',teal='#006D62',gray='#395461',orange='#AE492A',paper='#FFFFFF',mint='#96E2CD',font='Calibri';
const f='final_thesis_report/figure/', app=f+'emulator_vietnamese/', tech='report/figure/', vi='final_thesis_report/vie/report_vi', metrics='docs/FINAL_METRIC_SELECTION_2026-11-24.md',align='docs/reports/alignment/', spacing=align+'SPACING_CIOU_NWD_RESULTS_2026-11-23.md', crops=align+'SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md', android='clinic-system/android-app/models/exports.json', roi='data/runs/ROI_09_2_v1/dentalselfie-09-2-imbalance-ablation/full/R2_raw_CBCE/';
let s,n=0,all=[],tables=[],charts=[];
const vn=process.env.DECK_LANG==='vi';
const stories=process.env.STORY_DEFENSE==='1'?await import('../code/stories.mjs'):null;
const team=stories??(process.env.TEAM_TALK==='1'?await import('../code/team.mjs'):null);
const translation=vn?fs.readFileSync(path.join(dir,'code/vie.txt'),'utf8').trim().replaceAll('\r','').split(/^# /m).slice(1).map((block,i)=>{
 const [heading,notes,...lines]=block.trim().split('\n');
 if(!heading.startsWith((i+1)+' ')) throw Error(heading);
 return {title:heading.slice(heading.indexOf(' ')+1),notes,body:lines.filter(t=>!t.startsWith('|')).map(t=>t.replaceAll('\\n','\n')),rows:lines.filter(t=>t.startsWith('|')).map(t=>t.slice(1))};
}):[];
const mobile=process.env.MOBILE_DEFENSE==='1'?await import('../code/mobile.mjs'):null;
const sources={},chartSources={};
if(mobile)mobile.revise(translation,root,sources);
const flows=process.env.FLOW_DEFENSE==='1'?await import('../code/flows.mjs'):null;
if(flows)flows.setup(translation,sources);
function diagram(){flows.draw(n,s,txt)}
const features=process.env.FEATURE_DEFENSE==='1'?await import('../code/features.mjs'):null;
if(features)features.setup(translation);
const transfer=process.env.TRANSFER_DEFENSE==='1'?await import('../code/transfer.mjs'):null;
if(transfer)transfer.setup(translation);
if(stories)stories.setup(translation,sources);
const ptGrid=v=>Math.round(v*1.5)/1.5;
function completePage(){
 if(vn && n && (translation[n-1].body.length || translation[n-1].rows.length))throw Error('Unused translation '+n);
}
function txt(str,x,y,w,h,size,bold=false,color=ink,align='left',literal=false){
 if(vn&&!literal){
  if(x!==1190 && !(x===54 && y===24)){
   const original=str;
   str=translation[n-1].body.shift();
   if(str===undefined) throw Error('Missing text '+n);
   if(n===41 && x===53)str=original;
   if(str.includes('{error}'))str=str.replace('{error}',original.match(/\d+\.\d+/)[0].replace('.',','));
  }
  if(y===24)size=str.length>48?41:46;
  else if(size<37)size-=1;
  else if(n===8 || n===25 || n===1 && size===39)size-=4;
 }
 const role=x===54&&y===24||n===1&&str==='DentalSelfie'?'Title':h===40&&bold?'Panel heading':null;
 if(role&&str.endsWith('.'))throw Error(str);
 size=ptGrid(size);
 let sh=s.shapes.add({name:role||str.slice(0,52),geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0,style:'solid'}});
 sh.text=str;sh.text.style={typeface:font,fontSize:size,color,bold,alignment:align,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}};
}
function page(title,notes,source,dark=false){
 completePage();
 if(vn){
  ({title,notes}=translation[n]);
  source=source.replaceAll(' and ',' và ').replaceAll('chapters','chương').replaceAll('chapter','chương').replaceAll('sections','mục').replaceAll('section','mục').replaceAll('Appendices','Phụ lục').replaceAll('Appendix','Phụ lục').replace('the PTIT report cover','bìa đồ án PTIT').replace('the archived Android emulator screenshots','ảnh chụp giả lập Android').replace('15-item team work plan','bảng phân công 15 đầu việc').replace('equations for D và C','công thức D và C').replace('references 1–4, 16, 19 và 21–24. See paper/ic2it2027/Spacing_IC2IT.tex for the prior hybrid objective và docs/FINAL_METRIC_SELECTION_2026-11-24.md for all run links.', 'tài liệu 1–4, 16, 19 và 21–24. Xem paper/ic2it2027/Spacing_IC2IT.tex và docs/FINAL_METRIC_SELECTION_2026-11-24.md.');
 }
 s=deck.slides.add();n++;s.background.fill=dark?ink:paper;
 all.push({title,notes,source,files:sources[n]||[]});
 if(n===1)return;
 txt(title,54,24,1130,82,title.length>53?43:48,true,dark?paper:ink);
 const index=team?team.order.findIndex(v=>v.id===n):n-1;
 if(team && index<(stories?30:25))txt(team.order[index].who,970,4,257,27,19,true,dark?mint:teal,'right',true);
 txt(String(index+1).padStart(2,'0'),1190,43,40,40,21,true,dark?mint:teal,'right');
}
function end(str,dark=false){txt(str,56,611,1168,83,26,true,dark?mint:teal)}
function section(x,y,w,title,detail,dark=false){txt(title,x,y,w,40,29,true,dark?mint:teal);txt(detail,x,y+43,w,95,25,false,dark?paper:gray)}
function trio(x,y,w,a,dark=false,step=155){
 if(flows&&[2,4,21,24].includes(n)){diagram();return}
 a.forEach(([t,d],i)=>section(x,y+step*i,w,t,d,dark))
}
async function img(file,x,y,w,h,alt,crop){
 let obj=sharp(fs.readFileSync(path.join(root,file))),m=await obj.metadata();
 if(crop){const [a,b,c,d]=crop;obj=obj.extract({left:Math.floor(a*m.width),top:Math.floor(b*m.height),width:Math.floor(c*m.width),height:Math.floor(d*m.height)})}
 const {data,info}=await obj.resize({width:Math.round(w*2),height:Math.round(h*2),fit:'inside',withoutEnlargement:true}).png().toBuffer({resolveWithObject:true});
 const k=Math.min(w/info.width,h/info.height),ww=k*info.width,hh=k*info.height;
 s.images.add({blob:data,contentType:'image/png',alt,position:{left:x+(w-ww)/2,top:y+(h-hh)/2,width:ww,height:hh}});
 all.at(-1).files.push(file)
}
function table(rows,widths,{y=164,h=60,x=55,sz=25,highlight=-1}={}){
 if(vn){
  rows=translation[n-1].rows.splice(0,mobile&&n===26?translation[n-1].rows.length:rows.length);
  if(mobile&&n===26){y=166;h=stories?49:features?45:flows?49:55;sz=23}
  sz-=1;
  if(n===10)widths=[161,418,175,153,263];
  if(n===15)widths=[334,203,193,210,230];
 }
 sz=ptGrid(sz);
 let values=rows.map(r=>r.split('|'));if(values.some(r=>r.length!==widths.length))throw Error('table '+n);
 let t=s.tables.add({rows:values.length,columns:widths.length,left:x,top:y,width:widths.reduce((a,b)=>a+b),height:h*values.length,columnWidths:widths,values});
 t.styleOptions={headerRow:false,bandedRows:false,firstColumn:false};t.borders.assign({fill:'#FFFFFF',width:2,style:'solid'});
 for(let i=0;i<values.length;i++){
 t.rows[i].height=h;
 for(let j=0;j<widths.length;j++){
 let c=t.getCell(i,j);c.fill=i===0?ink:i===highlight?'#C9EEE3':i%2?'#EEF4F4':'#F7F9F9';
 c.margins={top:3,bottom:3,left:13,right:10};c.anchor='center';
 c.text.style={typeface:font,fontSize:sz,bold:i===0||j===0||i===highlight,color:i===0?paper:ink,alignment:'left',verticalAlignment:'middle'};
 }} tables.push(n);
}
function label(str){txt(str,56,103,1168,60,25,false,gray)}
function chart(fileA,fileB,keyA,keyB,names,title,lo=0,hi=1,x=55,y=142,w=1140,h=427,pct=true){
 if(vn){
  title=n===16?'AP50 của khe thưa trong 36 epoch đầu':pct?'Chỉ số trên tập đánh giá':n===38?'Mất mát entropy chéo':'Mất mát hồi quy khung';
  names=names.map(t=>({'CIoU and NWD':'CIoU và NWD',Training:'Huấn luyện',Validation:'Đánh giá',Accuracy:'Độ chính xác'}[t]??t));
 }
 chartSources['ppt/slides/charts/chart'+(charts.length+1)+'.xml']=[fileA+' (epoch, '+keyA+')',fileB+' (epoch, '+keyB+')'].join(' / ');
 let paths=[fileA,fileB];let rows=paths.map(fp=>{let [hdr,...a]=fs.readFileSync(path.join(root,fp),'utf8').trim().split(/\r?\n/);let keys=hdr.split(',').map(s=>s.trim());return a.map(r=>Object.fromEntries(r.split(',').map((z,i)=>[keys[i],Number(z)])))});
 let len=Math.min(...rows.map(a=>a.length)),cats=rows[0].slice(0,len).map(r=>String(r.epoch)),ts={fontSize:18,typeface:font,fill:ink};
 let series=names.map((name,i)=>{let values=rows[i].slice(0,len).map(r=>Number(r[i?keyB:keyA].toFixed(9)));if(values.some(v=>!Number.isFinite(v)))throw Error(paths[i]);let color=[teal,orange][i];return {name,categories:cats,values,fill:color,line:{fill:color,width:3,style:'solid'},marker:{symbol:'none'}}});
 const ch=s.charts.add('line',{title,titleTextStyle:{...ts,bold:true,fontSize:ptGrid(23)},position:{left:x,top:y,width:w,height:h},categories:cats,series,hasLegend:true,legend:{position:'bottom',textStyle:ts},lineOptions:{smooth:false},xAxis:{textStyle:{...ts,fontSize:ptGrid(15)},tickLabelInterval:Math.ceil(len/12),numberFormatCode:'0',title:'Epoch',titleTextStyle:ts},yAxis:{min:lo,max:hi,numberFormatCode:pct?'0%':'0.0',textStyle:ts,majorGridlines:{fill:'#D1DEDF',width:1,style:'solid'}}});ch.xAxis.title.textStyle.typeface=font;ch.xAxis.title.textStyle.fontSize=ptGrid(17);charts.push(n);all.at(-1).files.push(...new Set(paths));
}
const ap='metrics/mAP50(B)',strict='metrics/mAP50-95(B)',ctrl='spacing_nwd/ciou_control_results.csv',hyb='spacing_nwd/ciou_nwd_results.csv';
page('DentalSelfie','Good morning. We built an Android prototype that highlights visible regions in oral photographs. I will show how we selected five detectors, why we stopped short of grading gum disease, and what our offline demonstration actually establishes.','final_thesis_report/report_config.json and the PTIT report cover');
await img('final_thesis_report/references/ptit-logo.png',56,44,89,89,'PTIT logo');
txt('Posts and Telecommunications Institute of Technology\nHo Chi Minh City Campus',164,45,720,82,24,true,ink);
txt('DentalSelfie',50,179,827,124,98,true,teal);
txt('Development of an AI-Integrated Mobile Application for Oral Disease Screening and Health Monitoring',56,306,763,160,39,true);
txt('Graduation project defense, 2026     /     Team E11',56,508,790,45,26,true,teal);
txt('Huynh Huu Tri, Nguyen Viet Anh and Dinh Tri Tai\nSupervisor   Nguyen Minh Tuan, Ph.D.',56,567,790,86,26,false,gray);
await img(app+'03_health.png',866,24,350,672,'Android health result with two marked regions');
page('What can a phone photo tell us?','The user chooses a purpose and supplies one RGB image. The three health models or the two alignment models process it locally. Several findings can coexist. A box means the model found a pattern similar to a training label. An empty output cannot rule anything out. We leave interpretation to a dentist.',vi+'.md, introduction and chapters 5–6');
await img(app+'01_home.png',57,115,280,480,'Patient home screen');
trio(393,131,810,[['Dental health','Three detectors look for visible caries, calculus and gingival regions that may warrant review.'],['Smile alignment','Two detectors mark crowding and gaps between teeth. They do not measure the gap in millimeters.'],['Follow-up','The patient can reopen the photo, inspect a marked area and ask a dentist to review it.']]);
end('How reliably can each model locate its target in a photograph?');
page('Why use five separate detectors?','The sources differ in what annotators were asked to mark. An image labeled for decay might contain calculus with no calculus annotations. Treating that absence as a negative would teach the wrong signal. Separate training keeps those assumptions apart, at the cost of multiple forward passes. A jointly annotated cohort would allow a fair comparison with one multi-label model.',vi+'.md, chapter 2 and Appendix B');
label('Each dataset defines a different target. A missing label can mean the annotator never looked for it.');
table(['Target|Main source|What the annotation identifies','Caries|Zenodo 14827784|Visible caries region','Gingival region|Mendeley 3253gj88rr v1|Region with a mild or marked sign','Calculus|Singh868 D3 and Oral Hygiene|Deposit in a full image or close-up','Crowding|GigiKita v1 and FIPDZ v1|Area containing crowded teeth','Spacing|Visible Alignment v2|Gap between adjacent teeth'],[237,433,500],{y:189,h:62,sz:24});
end('Separate training preserves each source’s label rules. The app runs two or three models per scan.');
page('How we kept repeated images together','We checked image decoding, box dimensions, label IDs and duplicate candidates before preparing manifests. A hash detects identical files. Near duplicates can survive a resize, crop or exposure change, so we inspected candidate pairs. A group represents a likely shared scene, not a verified patient. We kept the source test sets reserved where available.',vi+'.md, sections 2.2–2.3 and docs/reports/calculus_grouped/RESULTS.md');
await img(f+'15_candidate_pairs.png',44,115,535,478,'Candidate calculus scene matches across source folders',[0,0,1,.743]);
trio(618,121,600,[['1. Check the source','Pair images with annotations and flag invalid boxes, class conflicts and missing files.'],['2. Review likely duplicates','Check hashes and visually compare similar scenes, including changes in exposure.'],['3. Freeze the split','Keep related views together and record file IDs and split membership in a manifest.']]);
end('The calculus audit found repeated scenes across splits. We retired the earlier 78.03% result.');
page('From an annotation to a training example','For a normalized YOLO label, convert the horizontal center and width into pixel boundaries using image width times center plus or minus half the box width. Apply the same transform to every box as to its image. The ROI experiment instead starts with a known source box. Both the local and context crops inherit the same parent split.',vi+'_technical.md, sections 2.3–2.6 and notebook 05');
await img(tech+'technical_01_bbox_crop.png',55,145,722,360,'Gingival source annotation and the 224-pixel training crop');
trio(820,115,411,[['Geometry','YOLO uses a class ID, normalized center coordinates, width and height.'],['Detector input','Resize the image and transform every box with the same scale and padding.'],['Classifier input','Crop the reference region and resize it to 224 × 224 pixels.']]);
end('The crop classifier starts with a known location. A detector has to find that location first.');
page('How a detector finds and scores regions','The detector is initialized with pretrained weights. During training the prediction head learns to localize boxes and distinguish the target. Gradients update the weights after each batch. Validation uses a forward pass without weight updates. We ran the YOLO references first, then investigated why grading the gum regions was harder.',vi+'_technical.md, chapters 1 and 3');
await img('progress_report_02/figure/06_caries_demo.png',55,153,1170,292,'Source caries annotation and predictions from two clean-image runs');
if(flows)diagram();else{
txt('Backbone',55,467,345,39,28,true,teal);txt('Convolutions extract edges, textures and larger structures.',55,510,343,93,24);
txt('Feature fusion',445,467,350,39,28,true,teal);txt('The network combines fine spatial detail with broader context.',445,510,350,93,24);
txt('Detection head',841,467,378,39,28,true,teal);txt('The head predicts a box and score for each candidate.',841,510,378,93,24);
}
end('The left image shows the source annotation. The other two show predictions on the same photograph.');
page('What counts as a correct detection?','Intersection over union is the area shared by two boxes divided by their union. With one class, AP50 and mAP50 refer to the same class result at IoU 0.50. Precision counts how many predictions match. Recall counts how many annotated targets we recover. F1 is their harmonic mean. For the three-class ROI study we average class F1 values equally.',vi+'_technical.md, section 1 and notebook 10.2',true);
txt('0.50',55,148,445,150,112,true,mint);
txt('Minimum intersection over union (IoU)',60,310,429,104,35,true,paper);
txt('IoU divides the shared area by the union of both boxes. Each reference box can match only once.',60,436,442,146,27,false,paper);
trio(570,119,645,[['AP50','Rank detections by score and summarize precision and recall at an IoU threshold of 0.50.'],['AP50–95','Average AP across ten IoU thresholds from 0.50 to 0.95. Tighter box placement matters more.'],['Recall at a fixed score','Count matched reference boxes and divide by all reference boxes at the chosen cutoff.']],true);
end('A high AP50 can coexist with missed targets at the score cutoff used in the app.',true);

page('Caries detection trades recall for precision','The clean CPU audit used the same 327 images and 1,054 boxes for both detectors. At confidence 0.25, the newer model recovered 906 targets versus 1,002 for YOLOv8n. It also produced fewer unmatched predictions. The final choice depends on the cost of false alerts and misses. Neither cost has been established for patient use.',metrics+' and docs/reports/post09/FINDINGS_2026-10-22.md');
label('Zenodo D1 validation includes 327 photographs and 1,054 annotated boxes.');
table(['Model|AP50|AP50–95|Precision|Recall|Misses','YOLOv8n|93.54%|72.73%|78.71%|95.07%|52','YOLO26n|94.12%|73.01%|87.62%|85.96%|148'],[232,175,196,202,180,185],{y:180,h:72,highlight:2,sz:27});
txt('96 more misses',56,428,526,75,56,true,orange);
txt('At confidence 0.25 and IoU 0.50, precision rose by 8.91 percentage points and recall fell by 9.11 points.',585,409,628,165,27);
end('The 0.58-point AP50 gain alone cannot justify a screening threshold.');
page('Gum localization and grading are different tasks','We first tried to classify the appearance of a region whose coordinates came from the dataset. Later we trained a binary detector for the union of mild and marked signs. The original validation has 1,920 regions. Removing 49 no-visible regions leaves 1,871 positive labels, and the detector loader removes one duplicate. The resulting 1,870 boxes explain the different denominators.',vi+'_technical.md, sections 2.4 and 4.9, docs/reports/gingivitis_binary/BASELINE_RESULTS.md');
await img(tech+'technical_02_context.png',55,139,1160,301,'Parent image, local view and wider context for the same gingival annotation');
section(56,456,559,'Where is the region?','The binary detector scored 95.45% AP50 on 1,870 positive boxes across 160 photos.');
section(650,456,570,'What does the region look like?','The three-class model scored 57.40% macro-F1 on 1,920 reference crops.');
end('All 160 photos contained a positive region, so image-level specificity remains unknown.');
page('What helped the gum classifier?','The custom CNN missed all 49 examples with no visible sign, despite its 71.61% accuracy. Residual learning improved macro-F1 by 7.10 points. ImageNet initialization added only 0.34 points in the paired architecture comparison. R2 used class-balanced cross-entropy on raw-source crops. The 0.14-point difference from R1 is too small to claim a robust advantage.',vi+'_technical.md, section 4.8 and '+roi+'metrics.json');
label('We kept the validation regions fixed and compared architectures, initialization and crop quality.');
table(['Experiment|Model and input|Accuracy|Macro-F1|No-sign recall','6.1|Custom CNN from scratch|71.61%|48.32%|0.00%','6.2|ResNet18 from scratch|69.79%|55.42%|20.41%','6.3|ResNet18 with ImageNet weights|69.58%|55.76%|22.45%','09.1 R1|Original image crops|68.70%|57.26%|36.73%','09.2 R2|Original crops and class weighting|69.11%|57.40%|40.82%'],[166,442,174,166,222],{y:180,h:65,highlight:5,sz:24});
end('The CNN had the highest accuracy in this comparison, yet it missed all 49 regions with no visible sign.');
page('Calculus scores depend on the field of view','The first two rows use the same YOLO26s extra-COCO checkpoint. The 26 full images are a small secondary view. The 239-image grouped result uses a different model and cohort. Neither difference isolates a causal effect of cropping. Selecting the checkpoint on close-ups favors that view. The Android app can receive a whole image, so users may not see crop-level performance.',metrics+' and data/runs/calculus_extra-coco-26_v1/summary.json');
label('The same YOLO26s checkpoint scored 81.11% on close-ups and 52.26% on a small full-image set.');
table(['Evaluation view|Detector|Images|AP50|AP50–95','Close-up crops|YOLO26s extra-COCO|127|81.11%|33.80%','Full images|YOLO26s extra-COCO|26|52.26%|24.93%','Grouped full images|YOLOv8s|239|49.33%|22.15%'],[320,320,145,168,217],{y:186,h:71,highlight:1});
txt('Why the difference matters',56,498,462,76,33,true,teal);
txt('Close-ups give deposits more pixels. The cohorts also differ, so this comparison cannot isolate the effect of zoom.',543,474,676,136,26);
end('For full photographs, the larger grouped benchmark provides the more relevant reference.');
page('Extra training images helped crowding detection','We added 267 screened FIPDZ training photos with 451 boxes to 5,516 GigiKita images. YOLO26s used a 640-pixel input, seed 42 and 35 epochs. Precision dropped from 71.04% to 68.46%, while recall went from 65.52% to 65.87%. A local evaluation reproduced the Kaggle metrics. These are development results.',align+'CROWDING_FIPDZ_ADDON_DUAL_VALIDATION_2026-11-21.md');
label('We added 267 FIPDZ photos to training and kept all 1,357 GigiKita validation images fixed.');
await img(f+'16_crowded_teeth_fipdz_v1_train_overlay.jpg',45,194,520,325,'Crowding annotations on FIPDZ training images',[.351,.218,.313,.099]);
table(['YOLO26s|AP50|AP50–95','Base training|68.75%|31.33%','With FIPDZ|69.76%|32.76%'],[272,167,178],{x:606,y:215,h:70,highlight:2});
txt('AP50 rose by 1.01 percentage points. Precision fell by 2.58 points.',610,454,608,103,28,true,teal);
end('We set aside the 72.57% FIPDZ score because 78 of 147 images may overlap training.');
page('Why are narrow gaps difficult to localize?','Consider two equal-height boxes of width w, offset by four pixels horizontally. Their IoU is (w − 4) / (w + 4). With the same geometric error, the narrow box fails the 0.50 matching rule. This example motivates a distance term. It does not prove that narrow gaps account for the full observed gain.',vi+'_technical.md, section 4.12 and paper/REVIEW_AUDIT.md');
label('A four-pixel horizontal shift can turn a correct match into a miss.');
await img(f+'17_dental_app_v8_spacing_train_focus.jpg',55,193,514,350,'Example training photo with narrow spacing annotations',[.01,.037,.312,.111]);
table(['Box width|Overlap / union|IoU','16 pixels|12 / 20|0.60','8 pixels|4 / 12|0.33'],[181,230,160],{x:651,y:201,h:69});
txt('Both examples assume equal box heights and no vertical offset. Only the wider box passes IoU 0.50.',653,435,558,141,26);
end('We tested a distance term that remains informative even when two boxes barely overlap.');
page('The spacing experiment changed one loss term','Complete IoU measures overlap, center separation and aspect ratio. The normalized Wasserstein term compares box centers and half-sizes in pixel space. Its loss is one minus an exponential similarity. We retained the native assignment, classification and L1 terms. Chen and colleagues used a similar 50/50 combination for UAV detection. Our contribution is a controlled dental adaptation, with one run per arm.',spacing+'\nZheng et al., AAAI 2020, doi.org/10.1609/aaai.v34i07.6999. Wang et al., arxiv.org/abs/2110.13389. Chen et al., doi.org/10.3390/drones10080624.',true);
if(flows)diagram();else{
txt('50% CIoU + 50% NWD loss',53,134,1170,88,67,true,mint);
txt('We compared complete IoU (CIoU) with a hybrid that adds normalized Wasserstein distance (NWD).',56,241,1152,105,34,false,paper);
section(55,390,542,'What changed','The hybrid loss adds a distance penalty based on box centers and sizes. We estimated its 17.79 px scale from 8,223 training boxes.',true);
section(657,390,562,'What stayed fixed','Both YOLO26s runs used the same initial weights, data, seed, assignment, schedule and evaluator. Each ran on one T4 GPU.',true);
}
end('The regression loss changes training. The Android app still runs a single spacing detector.',true);
page('The hybrid loss raised spacing AP50 by 3.59 points','The evaluator chose the precision and recall operating point for each model. It can differ from the app cutoff of 0.25. The selected checkpoints improved both AP measures on the primary and sensitivity views. The 473 images form an overlapping subset, so this is a sensitivity check. The runs ended after different numbers of epochs. The next slide compares the common training window before interpreting recall.',spacing);
label('We evaluated both models on the same 477 photos. The table reports each run’s selected checkpoint.');
table(['Regression loss|Precision|Recall|AP50|AP50–95','CIoU|66.14%|53.02%|57.09%|22.42%','CIoU and NWD|66.34%|59.53%|60.68%|24.29%','Change in points|+0.20|+6.51|+3.59|+1.87'],[310,214,206,210,230],{y:177,h:70,highlight:2,sz:27});
txt('Sensitivity check',56,487,383,80,36,true,teal);
txt('On 473 of the same images, AP50 rose from 56.81% to 60.33%. These images do not form a second independent cohort.',460,467,753,123,26);
end('We ran each condition once. More seeds are needed to estimate how much the gain varies.');
page('What happens at the same training epoch?','Both curves stop at epoch 36, when the control ended. The hybrid run continued to epoch 59. At epoch 36 the hybrid leads on AP50 by 2.35 points but trails on recall by 2.57 points. The recall improvement therefore depends on the selected checkpoints. We cannot attribute it solely to the loss at a fixed training budget.',spacing+' and '+vi+'_technical.md, section 4.14');
chart(ctrl,hyb,ap,ap,['CIoU','CIoU and NWD'],'Spacing AP50 over the first 36 epochs',0,.7,48,138,744,420);
section(838,158,377,'AP50 at epoch 36','The hybrid reached 59.18%, compared with 56.83% for CIoU.');
section(838,366,377,'Recall at epoch 36','The hybrid reached 56.28%, below the control’s 58.85%.');
end('The control ran for 36 epochs and the hybrid for 59. The AP50 advantage holds at epoch 36, but the recall advantage does not.');
page('Both spacing models still miss visible gaps','The archive contains paired predictions with identical display crops. Green marks the reference and orange marks accepted predictions. At confidence 0.25 and IoU 0.50, the hybrid alone matched the first case, CIoU alone matched the second and both missed the third. These cases illustrate errors. They do not estimate their frequency.','paper/REVIEW_AUDIT.md and paper/figures/paired_examples.png');
await img('paper/figures/paired_examples.png',48,112,568,565,'Three matched spacing cases with reference, native CIoU and hybrid outputs');
trio(663,146,555,[['Top row','Only the hybrid located this gap. Its box reached IoU 0.81.'],['Middle row','Only the original CIoU model found a match. Its box reached IoU 0.76.'],['Bottom row','Both missed the annotated gap at a score cutoff of 0.25.']],false,166);
page('Why we kept the 60.68% spacing model','We excluded 13 partial targets and 23 duplicate copies from 572 training-only GHQWDO images. This left 536 scale-preserving crops with 662 boxes. Each 320-pixel crop was centered on a 640-pixel canvas. The predeclared rule allowed recall to fall by at most 1.5 percentage points. The sensitivity subset also failed, with a 1.87-point loss.',crops);
label('We added 536 training crops centered on gaps and evaluated both models on the same 477 images.');
table(['Training set|Precision|Recall|AP50|AP50–95','Project data|66.34%|59.53%|60.68%|24.29%','With extra crops|70.82%|57.67%|62.29%|24.75%'],[312,215,195,205,243],{y:184,h:69,highlight:1,sz:27});
txt('1.86 points',55,419,422,97,62,true,orange);
txt('Drop in recall',59,514,420,52,30,true);
txt('We had set a maximum drop of 1.50 points. The crop model gained 1.61 points in AP50 but missed too many additional targets under that rule.',515,413,699,159,28);
end('We retained the CIoU and NWD model trained on the original project data.');

page('Five detectors on their own validation sets','This table summarizes the selected research results. AP50 is the area under a precision-recall curve at one overlap threshold. AP50–95 rewards tighter localization. Each row uses one target class. Differences in view, annotation density and negative coverage make an average across the five rows misleading. None of these values estimates the accuracy of a phone selfie.',metrics);
label('Each row has a different source or image view. The scores describe development data.');
table(['Target|Research model|Validation images|AP50|AP50–95','Caries|YOLO26n|327 clean photos|94.12%|73.01%','Gingival region|YOLOv8n|160 positive photos|95.45%|55.78%','Calculus|YOLO26s extra-COCO|127 close-ups|81.11%|33.80%','Crowding|YOLO26s with FIPDZ|1,357 GigiKita photos|69.76%|32.76%','Spacing|YOLO26s with CIoU and NWD|477 primary photos|60.68%|24.29%'],[205,345,276,158,186],{y:179,h:68,sz:23});
end('The stricter scores show that precise box placement remains difficult, especially for gaps.');
page('Which checkpoints actually run on Android?','This distinction matters because the research table and the deployment inventory answer different questions. Export receipts identify a weak-label balanced model for gingival regions and a multiscale model for crowding. The spacing export comes from the control of the crop study, which uses the hybrid loss. We cannot transfer an AP figure to a different checkpoint without evaluating it.',android+' and '+vi+'_technical.md, Appendix B.5');
label('Three exports use the selected research approach. Two use different training variants.');
table(['Target|Research selection|Android FP32 export|Input side','Caries|YOLO26n|E1 caries, seed 42|640 px','Gingival region|YOLOv8n binary|Weak-label balancing|640 px','Calculus|Extra-COCO|Extra-COCO|640 px','Crowding|FIPDZ training addition|Multiscale training|576 px','Spacing|CIoU and NWD|Crop study control|640 px'],[229,358,370,213],{y:171,h:67});
end('We need a separate evaluation of the packaged gum and crowding models before quoting their app scores.');
page('From the camera to an on-screen box','The Android WebView sends the captured image and selected mode to Kotlin. The app freezes the frame and preserves the orientation of the selfie preview. A letterboxed RGB tensor passes through ONNX Runtime. The app removes padding and rescales coordinates to the photo. The color pattern on the left is a virtual camera feed, so it gives no evidence about real optics.',vi+'_technical.md, sections 5.4–5.8 and '+android);
await img(app+'02_camera.png',56,110,301,557,'Emulated camera with a synthetic preview');
trio(400,125,809,[['1. Capture or import','The user chooses a mode. The app freezes the frame and preserves the mirrored front-camera view.'],['2. Run the selected models','Kotlin scales RGB values to 0–1, pads the image to a square and runs two or three ONNX models locally.'],['3. Restore the coordinates','The app removes the padding, rescales the boxes and saves the photo, regions and scores on the device.']],false,173);
page('Why the Android build uses FP32','We evaluated quantization on the development CPU. The five graphs shrink from about 136.5 MB to 37.4 MB, based on the rounded per-model values. Four median latencies rise. Calculus produces a different detection count on four of five demonstration images. This does not tell us whether the new detections are correct. We would require fresh AP measurements and target hardware timing before switching.',vi+'.md, chapter 5 and '+vi+'_technical.md, section 5.9');
label('INT8 reduced file sizes by about 73% overall. On the development CPU, four models ran more slowly.');
table(['Target|FP32 size|INT8 size|FP32 time|INT8 time|Count changed','Caries|9.84 MB|3.07 MB|16.0 ms|39.2 ms|0 of 5','Gingival region|12.27 MB|3.50 MB|32.9 ms|51.5 ms|0 of 5','Calculus|38.14 MB|10.28 MB|51.1 ms|89.5 ms|4 of 5','Crowding|38.11 MB|10.25 MB|72.5 ms|72.4 ms|2 of 5','Spacing|38.14 MB|10.28 MB|68.0 ms|108.0 ms|1 of 5'],[221,176,167,183,178,245],{y:180,h:65,sz:24,highlight:3});
end('Times are medians. The last column counts demo photos where quantization changed the number of boxes.');
page('Two offline scans on Android 15','We enabled airplane mode and disabled Wi-Fi on the emulator. We imported 01_visible_caries.jpg and 07_midline_diastema.jpg. These are repository examples, not unseen phone photos. The displayed 87%, 31% and 34% are model scores. They do not establish that these labels are clinically correct. The observed times refer to these two runs only.',vi+'_technical.md, chapter 6 and the archived Android emulator screenshots');
await img(app+'pair_results.jpg',52,115,485,536,'Two emulator runs showing the marked caries, calculus and spacing regions');
trio(592,122,630,[['Dental health, 935 ms','The app drew two boxes. It scored one caries region at 87% and one calculus region at 31%.'],['Smile alignment, 1,178 ms','The app marked one gap with a model score of 34%.'],['What this verifies','With Wi-Fi off, the emulator loaded the models, drew the boxes and saved both scans.']],false,174);
page('What happens after a patient shares a case?','The APK supports a same-device workflow. The separate network demo sends a consented image to the API, where SQLite stores a case record and the portal supports staff actions. The service re-encodes JPEGs to strip EXIF metadata. A patient can accept or decline a proposed slot. This is a trusted-network prototype. We did not show a production clinic deployment.', 'clinic-system/README.md, clinic-system/clinic-api/README.md and '+vi+'_technical.md, section 6');
await img(app+'pair_history_dentist.jpg',55,122,462,480,'Local photo history and on-device dentist review queue');
trio(582,122,639,[['Patient','Review a saved scan, choose the photo and confirm sharing before requesting feedback.'],['Dentist','Inspect the marked region, reply, request another view or recommend a visit.'],['Reception','Propose a time. The patient can accept or decline the appointment.']]);
end('These screens share one device. The separate clinic portal uses a local API and SQLite.');
page('What the project establishes','Our strongest controlled result is the spacing loss comparison. The prototype also shows that five detectors can be packaged for local inference. The immediate next study should lock the exact ONNX files, enroll consenting participants, group by patient and obtain reference boxes from dental reviewers. We would report performance by capture view and measure real hardware latency. I welcome questions on the experiments or the implementation.',metrics+' and '+vi+'_technical.md, chapter 7',true);
txt('The app can highlight regions offline. Its accuracy on new phone photos remains an open question.',55,128,1156,163,47,true,paper);
section(55,346,552,'What we measured','The hybrid spacing loss gained 3.59 AP50 points. Five FP32 models ran across two offline modes on an Android emulator.',true);
section(666,346,545,'What comes next','Freeze the exported models and thresholds. Collect independent phone photos with expert labels and measure latency on real devices.',true);
txt('Questions and discussion',55,590,1142,78,40,true,mint);
page('Technical appendix','The following material supports questions about source data, class imbalance, the loss function, training dynamics and the deployment boundary. Each slide includes the corresponding repository evidence in the presenter notes.',vi+'.md, Appendices A–B');
label('Questions the supporting experiments can answer');
table(['Slides|Topic|Question','27–29|Data and preprocessing|How did we split images and restore box coordinates?','30–32|Gingival appearance|Why did accuracy and macro-F1 disagree?','33–38|Training histories|How did loss and validation scores change by epoch?','39–40|Alignment experiments|How did we control for scale and evaluator changes?','41–42|Deployment|What did we verify before sharing a scan?','43–45|Research record|Who did what, and how can we reproduce it?'],[131,328,711],{y:180,h:62,sz:24});
page('How many photos and regions did we use?','The caries source has more images than scene groups. The gum source contains many ROIs per photo. We split before generating crops and keep both views of a region together. The 1,920 validation regions come from only 160 parent photos. Neither an image group nor a separate photo proves patient independence. Source test counts come from the manifest.',vi+'.md, chapter 2 and notebooks 01–02b, 05');
label('The split manifest counts photographs, related image groups and original annotations separately.');
table(['Source|Split|Photos|Groups|Boxes','Caries D1|Training|1,522|887|4,651','Caries D1|Validation|327|189|1,054','Caries D1|Reserved test|326|188|952','Gingival D2|Training|747|747|8,969','Gingival D2|Validation|160|160|1,920','Gingival D2|Reserved test|160|160|1,920'],[270,260,211,208,221],{y:180,h:57,sz:25});
end('The 10,889 gum regions yielded 21,778 views. Multiple views share the same source image.');
page('Which image transforms belong in training?','These are illustrative transformations of the same training ROI. A horizontal flip or small rotation can change geometry while preserving an appearance label. In detector training we must transform the boxes as well. For classification we normalize channels according to the model recipe. A deterministic validation pipeline keeps the comparison tied to the model rather than random image changes.',vi+'_technical.md, sections 2.4–2.6 and notebooks 05–07');
await img(tech+'technical_04_augmentation.png',52,136,655,435,'Illustrative rotations and intensity changes on one gingival crop');
trio(758,128,464,[['Training','Flip, rotate or adjust intensity within the experiment’s augmentation policy.'],['Validation','Apply the fixed resize and normalization. Keep blur and JPEG stress tests separate.'],['Model inputs','ROI classifiers use channel normalization. The Android detector uses RGB divided by 255.']]);
end('For detection, the same geometric transform must move both the photograph and its boxes.');
page('How does a box return to the original image?','The numerical example is illustrative. Actual code uses the rounded resized dimensions for each axis. After inverse mapping, clip coordinates to the source boundaries, reject empty boxes and normalize by source width and height. This permits the UI to resize the photo without changing the target location.',vi+'_technical.md, section 5.8 and clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/DentalDetector.kt');
label('Worked example for a 1,280 × 960 photo and a 640 × 640 detector input');
await img('docs/reports/three_label_technical/figures/04_preprocessing_letterbox.png',48,184,678,366,'RGB input, proportional resizing with padding and normalized tensor',[0,.112,1,.813]);
trio(757,171,456,[['Scale','The image becomes 640 × 480. Add 80 px above and below.'],['Model box','The detector returns corners at (300, 230) and (356, 300).'],['Source box','Subtract 80 from y, then divide both axes by 0.5. The corners become (600, 300) and (712, 440).']],false,146);
end('The app stores normalized coordinates so the same box stays aligned on different screen sizes.');
page('What did the team build from scratch?','Our four-stage convolutional baseline used 3 × 3 filters, batch normalization, ReLU, max pooling, adaptive average pooling and a dropout rate of 0.25. The manually implemented ResNet18 uses four stages with two basic blocks each and a shortcut. A 1 × 1 projection aligns mismatched dimensions. We separately loaded ImageNet weights into the corresponding architecture.',vi+'_technical.md, sections 3.4–3.5, notebooks 6.1–6.3. He et al., CVPR 2016, arxiv.org/abs/1512.03385.');
label('The scratch experiments classify gingival crops. The five full-image detectors use transfer learning.');
table(['Custom CNN stage|Operation|Output','Input|Resize the RGB crop|3 × 224 × 224','Block 1|Convolution, normalization, ReLU and pooling|32 × 112 × 112','Blocks 2 and 3|Double channels and halve each spatial dimension|64 × 56 × 56, then 128 × 28 × 28','Block 4|Repeat the convolution and pooling sequence|256 × 14 × 14','Classifier|Global average pooling, dropout and linear layer|256 features, then 3 logits'],[222,560,388],{y:173,h:68,sz:23});
end('ImageNet initialization added 0.34 macro-F1 points over the same ResNet18 trained from scratch.');
page('Where did the gum classifier make mistakes?','The confusion matrix has reference rows and prediction columns. The diagonal contains 1,327 correct out of 1,920. The model missed 29 of 49 no-sign examples. Per-class F1 values were approximately 31.75%, 66.78% and 73.66%. Their unweighted mean is 57.40%, while accuracy weights every crop equally. We cannot use these numbers as an end-to-end score.',roi+'metrics.json');
label('R2 confusion matrix for 1,920 reference regions. Rows show the source label and columns show predictions.');
table(['Source label|No sign|Mild|Marked|Total|Recall','No visible sign|20|26|3|49|40.82%','Mild|55|591|286|932|63.41%','Marked|2|221|716|939|76.25%'],[274,183,173,185,150,205],{y:184,h:71,highlight:1,sz:26});
txt('69.11% accuracy',55,500,530,70,43,true,ink);txt('57.40% macro-F1',630,500,580,70,43,true,teal);
end('Only 49 regions had no visible sign. The classifier recognized 20 of them.');
page('Did a larger feature extractor solve grading?','DINOv3 ViT-S/16 maps each 16-pixel patch to a 384-dimensional token. The CLS probe scores 47.83% macro-F1. Combining the CLS token and mean patch features improves the readout to 52.21%. Updating the last two blocks raises the frozen CE baseline from 44.16% to 47.64% but still misses the entire no-sign class. These are distinct experimental settings.',vi+'_technical.md, sections 4.6–4.9, notebooks 09.3 v3 and 11.x v8. Siméoni et al., arxiv.org/abs/2508.10104.');
await img(tech+'technical_06_patches.png',55,164,521,315,'A 224-pixel gingival crop split into 196 ViT patches');
table(['DINOv3 variant|Macro-F1','CLS token only|47.83%','CLS and mean patch features|52.21%','Frozen encoder with CE|44.16%','Last two blocks trainable|47.64%'],[425,175],{x:626,y:160,h:67,sz:24});
txt('The encoder reads 196 patches per crop. Each patch spans 16 × 16 pixels.',55,490,529,100,25,false,gray);
end('Both encoder training variants missed all 49 no-sign regions. ResNet18 led with 57.40% macro-F1.');

const histories=[
['Caries','YOLO26n, 21 epochs','data/runs/E1_full_v4/experiments/E1_caries_seed42/results.csv','The Kaggle run reached 94.16% AP50 on revalidation. The clean CPU audit of the checkpoint gave 94.12%.','Small evaluator differences can change the last decimals. Keep the training record separate from the CPU audit. At a fixed 0.25 cutoff, synthetic blur reduced the number of matched boxes from 906 to 845.'],
['Gingival regions','YOLOv8n, 60 epochs','data/runs/gum_binary_v8n_v4/runs/gum_binary_v8n/results.csv','The selected epoch was 50. The larger YOLOv8s gained 0.55 points on AP50–95 but used a 22.50 MB checkpoint versus 6.23 MB.','The gap between loose and strict localization persists across training. The smaller model led on AP50. Neither run measures false positives on entirely negative images.'],
['Calculus','YOLO26s extra-COCO, 80 epochs','data/runs/calculus_extra-coco-26_v1/runs/calculus_dual_yolo26s/results.csv','The validation curves use 127 close-ups. We measured full-image performance separately after selecting the checkpoint.','The alternative extra-transfer run scored 79.83% AP50 and 35.39% AP50–95. It did better on stricter overlap thresholds but worse on AP50. The preferred model therefore depends on the target measure.'],
['Crowding','YOLO26s with FIPDZ, 35 epochs','data/runs/crowding_fipdz_addon_yolo26s_20261121/results.csv','On 1,357 GigiKita images, the local CPU evaluation reproduced the Kaggle result of 69.76% AP50 and 32.76% AP50–95.','The quality subset of 765 images scored 68.45% AP50 and 33.82% AP50–95. We retained the full set for the main comparison.'],
['Spacing','YOLO26s with CIoU and NWD, 59 epochs',hyb,'This chart includes the full hybrid run. Only the first 36 epochs have a matching epoch in the control history.','Loss scales differ across objectives. A smaller absolute training loss for one objective cannot establish superior localization. Use the same validation evaluator to compare the two models.'],
['Gingival appearance','ResNet18 with class weighting, 13 epochs',roi+'history.csv','Macro-F1 peaked at epoch 5. By epoch 13 the training loss had fallen to 0.40 while validation loss had risen to 0.98.','We selected epoch 5 by macro-F1. At that epoch the training loss was 0.646 and validation loss was 0.733. Training longer continued to reduce the training loss while validation performance worsened.']
];
for(let [i,[topic,model,file,take,notes]] of histories.entries()){
 const rc=i===5,lkey=rc?'train_loss':'train/box_loss',vkey=rc?'val_loss':'val/box_loss';
 const [head,...lines]=fs.readFileSync(path.join(root,file),'utf8').trim().split(/\r?\n/),fields=head.split(',').map(x=>x.trim());
 let ymax=Math.max(...lines.flatMap(line=>[lkey,vkey].map(k=>Number(line.split(',')[fields.indexOf(k)]))));
 page(topic+' training history',notes+' Each data point is one logged epoch. The final evaluation may reload an earlier checkpoint.',vi+'_technical.md, sections 4.13–4.16 and '+metrics);
 label(model);
 chart(file,file,lkey,vkey,['Training','Validation'],rc?'Cross-entropy loss':'Box regression loss',0,Math.ceil(ymax*1.05*2)/2,47,180,570,398,false);
 chart(file,file,rc?'accuracy':ap,rc?'macro_f1':strict,rc?['Accuracy','Macro-F1']:['AP50','AP50–95'],'Validation metrics',0,1,649,180,570,398);
 end(take);
}
page('Would more pixels or more models help?','The earlier 640-pixel run stopped after 25 epochs. We repeated the comparison with 37 epochs and a matched learning-rate schedule. The second pair compares a single detector with weighted boxes fusion under the same COCO evaluator. That evaluator differs from the historical Ultralytics report, so the 68.69% row is the appropriate comparison for fusion.',vi+'_technical.md, sections 4.10–4.11 and '+align+'CROWDING_CURRENT_WBF_RESULTS_2026-11-22_V2.md');
label('Two controlled comparisons for crowding. Each pair uses its own evaluation protocol.');
table(['Experiment|Setting|AP50|AP50–95','Matched 37 epochs|640 px input|66.63%|30.70%','Matched 37 epochs|960 px input|65.95%|30.69%','Same COCO evaluator|Single detector|68.69%|32.87%','Same COCO evaluator|Weighted boxes fusion|69.73%|31.31%'],[354,376,215,225],{y:182,h:69});
txt('Higher resolution did not improve either score. Fusion gained 1.04 AP50 points and lost 1.56 points under stricter overlap thresholds.',55,550,1160,108,28,true,teal);
page('How the distance penalty works','At a nominal width of 640 pixels, the median validation gap width is about 15.6 pixels. We express predicted and reference boxes in pixels before computing distance. The implementation adds 10 to the power of minus nine inside the square root. The scale is the median square root of training box area, not the median validation width. Earlier work already combined the two losses. Our contribution is the dental comparison and its selection rule.','paper/ic2it2027/Spacing_IC2IT.tex, equations for D and C, and '+spacing);
label('The spacing validation set contains 215 annotated gaps in 477 images. Median gap width is about 15.6 px at a width of 640 px.');
txt('D² = Δx² + Δy² + (Δw² + Δh²) / 4 + ε',54,209,1167,75,48,true,teal);
txt('The center offsets contribute directly. The width and height differences enter at half scale before squaring.',56,294,1167,75,26);
txt('NWD loss = 1 − exp(−D / C)',54,399,1167,75,48,true,teal);
txt('We set C to the median of √(width × height) over 8,223 training boxes. The resulting scale was 17.79 pixels.',56,486,1163,85,26);
end('We averaged this penalty with the CIoU loss and left the detector’s assignment rule unchanged.');
page('How closely did ONNX match the source models?','The exports file records every graph hash, source hash and sample-level coordinate difference. The parity check compares output counts and coordinates for the same five approved images per model. Agreement can occur on an incorrect prediction or an empty output. Deployment performance needs a separate labeled evaluation of the exact runtime and weights.',android+' and clinic-system/android-app/models/manifest.json');
const exportsData=Object.values(JSON.parse(fs.readFileSync(path.join(root,android),'utf8')));
const pairs=exportsData.flatMap(v=>v.parity.approved_demo_images);
txt(String(pairs.length),53,164,433,135,110,true,teal);
txt('model and image pairs',59,311,455,73,35,true);
txt('Across five models and five demo images, the largest absolute coordinate difference was below '+(Math.ceil(Math.max(...pairs.map(z=>z.max_abs_box_error_px))*100000)/100000)+' pixels.',58,392,451,151,26);
trio(567,133,633,[['Source identity','Record the checkpoint SHA-256 and a separate hash for the exported FP32 graph.'],['Output format','Each row contains four corner coordinates, a score and a class ID. The maximum is 300 rows.'],['Filtering','The export uses a 0.25 confidence cutoff and a 0.70 overlap setting for duplicate suppression.']]);
end('Output agreement checks the conversion. Measuring detection accuracy requires labeled images.');
page('What information leaves the device?','The local record includes the image and its detections. The demo API has a separate consented submission endpoint and accepts an idempotency key. The follow-up route returns patient-facing status, reply and appointment details without the original photo. Before external use, the project would need a security review, authentication, access controls and a retention policy.','clinic-system/clinic-api/README.md and '+vi+'_technical.md, chapter 6');
await img(app+'pair_clinic.jpg',64,125,431,479,'Reception and management screens from the on-device workflow');
trio(551,122,668,[['Local scan','The APK stores the image, timestamp, model identifiers, scores and boxes in local app storage.'],['Consented network demo','The API limits uploads to 8 MB, corrects orientation and re-encodes the JPEG to remove EXIF and GPS data.'],['Follow-up','The patient receives the case status, dentist’s reply and appointment details without downloading the full case.']]);
end('The network service runs on a trusted local network. The team has not evaluated production security.');
page('How to trace a result back to its training run','First look up the task in the final metric selection register. Retrieve the exact input version and manifest. Verify the checkpoint hash and the evaluator settings, then compare the recorded JSON before retraining. The calculus checkpoint and summary are available locally, but the team has not verified its original Kaggle run URL and version. Changing the input view or evaluator changes the claim.',metrics+' and '+vi+'.md, Appendices A and B');
table(['Task|Notebook or run|Evidence to match','Caries|04 v4 and 10.2|Clean CPU audit on 327 photos','Gingival regions|15.2n v4|Binary detector metrics on 1,870 boxes','Calculus|14.47|Local checkpoint hash and both image views','Crowding|16.42 and 16.44|Full GigiKita evaluation with FIPDZ in training','Spacing|16.64 v2 and 16.70 v1|Paired loss and crop comparisons','Gum grading|09.2 R2 v1|ROI IDs, class counts and confusion matrix'],[238,317,615],{y:134,h:63,sz:24});
end('Check the dataset version, split manifest, checkpoint hash and evaluator settings before comparing results.');
page('How the team divided the work','All three members shared data checks, verification of run evidence and emulator demonstrations. Each person also owned a specific modeling path and application feature area. The work plan in the submission identifies the individual tasks.','final_thesis_report/vie/report_vi.md, 15-item team work plan');
label('All three members reviewed source labels, checked results and prepared the emulator demonstration.');
table(['Team member|Data and modeling|Application work','Huynh Huu Tri|Crowding, spacing, training additions and the CIoU and NWD comparison|Camera controls, photo import and mode selection','Nguyen Viet Anh|Caries and calculus detection, threshold analysis and close-up evaluation|Offline inference, coordinate mapping and photo history','Dinh Tri Tai|Gingival localization, classification, class weighting and DINOv3|Consent, dentist feedback and appointment workflow'],[239,510,421],{y:183,h:99,sz:24});
end('The team cross-checked the label definitions, model checkpoints and evaluation records.');
page('Research and data sources','The references describe methods and source datasets used in the project. The empirical findings in this presentation come from our own archived runs. In particular, the loss mixture has prior work in another image domain. We make no claim to have invented the objective or reproduced a clinical benchmark.',vi+'.md, references 1–4, 16, 19 and 21–24. See paper/ic2it2027/Spacing_IC2IT.tex for the prior hybrid objective and docs/FINAL_METRIC_SELECTION_2026-11-24.md for all run links.');
table(['Topic|Primary reference or record','Oral photographs|Ahmed et al., Zenodo 14827784. Bao, Mendeley 3253gj88rr v1.','Alignment and calculus|GigiKita v1, FIPDZ v1, Visible Alignment v2, GHQWDO v2 and Singh868 D3.','Residual learning|He et al. (2016). Deep Residual Learning for Image Recognition.','Class weighting|Cui et al. (2019). Class-Balanced Loss Based on Effective Number of Samples.','Representation learning|Siméoni et al. (2025). DINOv3. arXiv 2508.10104.','Box regression|Zheng et al. (2020), AAAI, DOI 10.1609/aaai.v34i07.6999. Wang et al. (2021), arXiv 2110.13389.'],[302,868],{y:118,h:69,sz:23});
txt('Project archive     github.com/Cheesenoice/oral-disease',55,628,1160,55,27,true,teal);












import fs from 'node:fs';import {pathToFileURL} from 'node:url';import {draw} from './diagram.mjs';import {createRequire} from 'node:module';
const folder=process.cwd().replaceAll('\\','/')+'/',d=process.env.BUNDLE_ROOT,sk=process.env.SK;
const req=createRequire(d+'/node/test.js');const {Presentation,PresentationFile}=await import(pathToFileURL(req.resolve('@oai/artifact-tool')).href);
const p=Presentation.create({slideSize:{width:1280,height:720}})
function img(s,{path,...o}){s.images.add({...o,blob:fs.readFileSync(path),contentType:'image/png'})}
const lang=process.argv[2]||'vi'
if(!/^[a-z]{2}$/.test(lang))throw Error('Language code required')
const content=JSON.parse(fs.readFileSync(new URL('./'+lang+'.json',import.meta.url),'utf8'))
const {app,datasets,cover,common,research}=content
if(app.length!==12||datasets.length!==5)throw Error('Check localized content')
const stage=process.env.DECK_STAGE.replaceAll('\\','/')+'/'
var introBuild=async (p,begin,end)=>{
const ink='#102F36',green='#006D60',pale='#EDF7F4',paper='#FFFFFF',body='#27444A', mint='#9DE6CC';
let s;
function txt(name,t,x,y,w,h,z=27,b=false,color=ink,align='left'){
const a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',width:0,fill:'none'}})
a.text=t;a.text.style={fontSize:Math.round(z*1.5)/1.5,typeface:'Calibri',color,bold:b,alignment:align,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}};return a}
function picture(k,x,y,w,h){
let web=['ranking','reader','ask'].includes(k);img(s,{path:folder+(web?'assets/overview/':'assets/intro/')+k+'.png',alt:k,position:{left:x,top:y,width:w,height:h},fit:'contain'})}
for(let i=begin;i<=end;i++){
s=p.slides.items[i-1]??p.slides.add()
s.shapes.deleteAll()
for(let pic of [...s.images.items])pic.delete()
if(i===1){
s.background.fill='#FFFFFF'
img(s,{path:folder+'assets/intro/ptit.png',position:{left:56,top:44,width:89,height:89},alt:'PTIT'})
txt('School',cover.school,164,45,720,82,23.33,true,'#112F3A')
txt('Title',cover.title,50,179,554,124,98,true,'#006D62')
picture('logo',613,196,90,90)
txt('Project',cover.project,56,306,763,160,35.33,true,'#112F3A')
txt('Team',cover.team,56,508,790,45,25.33,true,'#006D62')
txt('Supervisor',cover.supervisor,56,567,790,86,25.33,false,'#395461')
img(s,{path:folder+'assets/intro/cover.png',position:{left:889.8,top:24,width:302.45,height:672},alt:'DentalSelfie Android'})
s.speakerNotes.text=cover.notes+'\n\n'+common.sources+'\n'+cover.school+'\nweb-demo/public/dentalselfie.png'
continue}
const {image:key,section,title,lead,steps,topic,detail,notes:note}=app[i-2];
const web=['ranking','reader','ask'].includes(key)
s.background.fill='#F5F9F7'
txt('Section',section,56,35,785,38,22,true,green)
txt('Title',title,55,87,802,136,i===13?44:48,true)
txt('Lead',lead,57,231,790,104,29,false,body)
const {box,line}=draw(s)
line(...steps.map((word,j)=>box(word,57+j*278,373,234,94,j===0?'start':j===2?'end':'accent',24)))
txt('Panel heading',topic,57,505,798,47,28,true,green)
txt('Details',detail,57,558,797,102,26,false,body)
txt('Page',String(i).padStart(2,'0'),1214,24,46,39,20,true,green,'center')
const w=web?301:288
picture(key,1041-w/2,40,w,640)
s.speakerNotes.text=[note,'',common.sources,'report/08_TINH_NANG_DENTALSELFIE_VI.md',...(i>=5&&i<=8?['report/07_RAG_DENTALSELFIE_VI.md']:[]),web?common.web:common.android,key+'.png'].join('\n')
}
}
var makeAtlas=async(p)=>{
if(p.slides.items.length!==15)throw Error('count')
for(const [i,{title,source,lead,image:key,caption:cap,rows,method,notes,ref:src}] of datasets.entries()){
const s=p.slides.add(),ink='#102F36',teal='#006D60';s.background.fill='#F5F9F7';
function txt(name,t,x,y,w,h,z,b=false,color=ink,alignment='left'){let a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',width:0,fill:'none'}});a.text=t;a.text.style={typeface:'Calibri',fontSize:Math.round(z*1.5)/1.5,bold:b,color,alignment,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}}
txt('Section',common.dataset,56,25,600,34,22,true,teal)
txt('Page',String(i+16),1210,25,45,35,20,true,teal)
txt('Title',title,54,62,1020,68,50,true)
txt('Source',common.from+source,56,134,1170,44,25,true,teal)
const w=key>=5?420:536,h=key>=5?420:key===4?252:key===1?400:358;
img(s,{path:folder+'assets/'+(key===4?'atlas':'sample')+key+'.png',position:{left:321-w/2,top:400-h/2,width:w,height:h},fit:'contain',alt:cap})
txt('Caption',cap,45,405+h/2,552,70,21.33,false,'#38525B','center')
txt('Lead',lead,626,185,602,110,26)
let vals=rows,rh=rows.length===5?44:rows.length===4?50:60,y=key===4?333:312
if(key===4)txt('Units',common.units,626,290,600,36,22,true,teal)
let t=s.tables.add({rows:rows.length,columns:3,left:626,top:y,width:598,height:rh*rows.length,columnWidths:[240,170,188],values:vals})
t.styleOptions={headerRow:false,bandedRows:false,firstColumn:false};t.borders.assign({fill:'#FFFFFF',width:2,style:'solid'})
for(let r=0;r<rows.length;r++){t.rows[r].height=rh;for(let j=0;j<3;j++){let c=t.getCell(r,j);c.fill=r===0?ink:r===3&&key===5?'#BEEBDD':r%2?'#DAEEEA':'#E9F2F0';c.margins={top:1,bottom:1,left:14,right:14};c.anchor='center';c.text.style={typeface:'Calibri',fontSize:24,bold:r===0||j===0||r===3&&key===5,color:r?ink:'#FFFFFF',alignment:j?'right':'left',verticalAlignment:'middle'}}}
txt('Processing',method,626,y+rh*rows.length+14,607,682-y-rh*rows.length,24,false,ink)
s.speakerNotes.text=[notes,'',common.sources,'notebooks/00_dataset_atlas.ipynb',src].join('\n')
}};
await introBuild(p,1,13)
const {addResearch}=await import('./research.mjs')
addResearch(p,content,lang,folder,img)
await makeAtlas(p)
const {statistics}=await import('./statistics.mjs')
statistics(p,content,lang)
const {vietAnh}=await import('./vietAnh.mjs')
vietAnh(p,lang,folder,img)
const {triTai}=await import('./triTai.mjs')
triTai(p,lang,folder,img)
const {huuTri}=await import('./huuTri.mjs')
huuTri(p,lang,folder,img)
const {mobile}=await import('./mobile.mjs')
mobile(p,lang,folder,img)
const {rag}=await import('./rag.mjs')
rag(p,lang,folder,img)
const {closing}=await import('./closing.mjs')
closing(p,lang,folder,img)
if(p.slides.items.length!==76)throw Error('Unexpected slide count')
const {addSections}=await import('./sections.mjs')
const numbered=addSections(p,lang)
// Keep the demo and its presenter notes together immediately before the research divider.
const demoPage=numbered(74)
const insertAt=numbered(14)-1
p.slides.items[demoPage-1].moveTo(insertAt-1)
const page=n=>n===74?insertAt:numbered(n)+Number(n>=14&&n<74)
const candidatePath=stage+'draft.pptx';await(await PresentationFile.exportPptx(p)).save(candidatePath);
(await import('node:child_process')).execFileSync(d+'/python/python.exe',[folder+'code/paper_workbook.py',candidatePath]);
const {finalizePresentation}=await import(pathToFileURL(sk+'/container_tools/artifact_tool_utils.mjs').href)
await finalizePresentation({workspaceDir:folder,candidatePath:stage+'draft.fixed.pptx',finalPath:stage+'final/E11_Intro_IC2IT_2027.pptx',pythonExecutable:d+'/python/python.exe',integrityValidatorPath:sk+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:sk+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:[...[15,16,17,18,19,20,21,23,29,30,33,34,36,37,39,43,44,47,49,52,53,55,56,57,60,61,64,65,66,67,71,72,75].map(page).flatMap(x=>['--require-native-table-slide',String(x)]),'--expected-slide-size-emu','12192000,6858000'],fontPolicy:{basis:'design',families:['Calibri']},requiredNativeTableOwnerSlides:[15,16,17,18,19,20,21,23,29,30,33,34,36,37,39,43,44,47,49,52,53,55,56,57,60,61,64,65,66,67,71,72,75].map(page),requiredNativeChartOwnerSlides:[15,22,70].map(page),verifyArtifactToolImport:true,receiptPath:stage+'validation.json'})



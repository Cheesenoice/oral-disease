import fs from 'node:fs'
import {draw} from './diagram.mjs'
export function triTai(p,lang,folder,img){
 const r=JSON.parse(fs.readFileSync(new URL('./tai.'+lang+'.json',import.meta.url),'utf8'))
 const ink='#102F36',teal='#006D60',body='#27444A'
 const refs=['42, 43','7, 42','7','9','8, 43','9, 46','46, 66','47','10, 42','10, 68']
 for(const [i,[section,title,lead,v,main,detail,note]] of r.pages.entries()){
  const s=p.slides.add(),n=34+i
  s.background.fill='#F5F9F7'
  const {box,arrow,line}=draw(s)
  function text(name,value,left,top,width,height,size=24,bold=false,color=ink,alignment='left'){
   const a=s.shapes.add({name,geometry:'textbox',position:{left,top,width,height},fill:'none',line:{width:0,fill:'none',style:'solid'}})
   a.text=value;a.text.style={fontSize:Math.round(size*1.5)/1.5,typeface:'Calibri',color,bold,alignment,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}
  }
  function photo(key,x,y,w,h,ratio=4/3){
   const W=Math.min(w,h*ratio),H=W/ratio
   img(s,{path:folder+'assets/'+'tai/'+key+'.png',alt:key,fit:'contain',position:{left:x+(w-W)/2,top:y+(h-H)/2,width:W,height:H}})
  }
  function table(rows,y,h,widths,hi=-1,x=56){
   const t=s.tables.add({rows:rows.length,columns:widths.length,left:x,top:y,width:widths.reduce((a,b)=>a+b),height:h*rows.length,columnWidths:widths,values:rows})
   t.styleOptions={headerRow:false,bandedRows:false,firstColumn:false}
   t.borders.assign({fill:'#FFFFFF',width:2,style:'solid'})
   rows.forEach((row,k)=>{
    t.rows[k].height=h
    row.forEach((_,j)=>{
     const c=t.getCell(k,j)
     c.fill=!k?ink:k===hi?'#BDEADB':k%2?'#DEEEEB':'#EAF3EF'
     c.margins={top:0,bottom:0,left:12,right:12};c.anchor='center'
     c.text.style={typeface:'Calibri',fontSize:n===40||n===41?22:24,bold:!k||!j||k===hi,color:k?ink:'#FFFFFF',alignment:j?'right':'left',verticalAlignment:'middle'}
    })
   })
  }
  function flow(y,h,plus=false){
   const gap=plus?56:44,w=(1168-(v.length-1)*gap)/v.length
   const a=v.map((t,k)=>box(t,56+k*(w+gap),y,w,h,k===0?'start':k===v.length-1?'end':'accent',24))
   if(plus){text('Plus','+',56+w,y,gap,h,50,true,teal,'center');line(...a.slice(1))}
   else line(...a)
  }
  text('Section',section+'     /     '+r.author,56,19,1100,36,21,true,teal)
  text('Page',String(n),1200,19,48,36,20,true,teal,'center')
  text('Title',title,54,57,1176,66,title.length>51?40:45,true)
  text('Lead',lead,56,123,1168,65,24,false,body)
  function stat(label,val,x,y,w,accent=teal){
   text('Value '+label,val,x,y,w,82,62,true,accent)
   text('Metric '+label,label,x,y+84,w,48,24,true,ink)
  }
  if(n===34){
   photo('technical_01_bbox_crop',56,190,1168,288,1891/833)
   flow(490,72)
  }
  if(n===35){
   table(v,208,61,[392,198,235,343],1)
  }
  if(n===36){
   flow(189,78)
   photo('technical_04_augmentation',56,282,425,282,1751/1174)
   stat(r.cnn[0],'71,61%',530,290,325)
   stat(r.cnn[1],'48,32%',895,290,300)
   text('Rare','0 / 49',530,443,198,100,54,true,'#953921')
   text('Rare recall',r.cnn[2]+'    0,00%',736,451,475,87,32,true,'#953921')
  }
  if(n===37){
   const a=box(v[0],56,199,198,78,'start')
   const b=box(v[1],330,199,256,78,'accent')
   const c=box(v[2],674,199,266,78,'end')
   const d=box(v[3],1011,199,213,78,'start')
   line(a,b,c,d);arrow(a,c,'bottom','bottom','elbow')
   table(r.baseline,341,54,[370,174,172,222,230],2)
  }
  if(n===38){
   photo('technical_02_context',56,194,1168,261,2334/770)
   flow(476,90,true)
  }
  if(n===39){
   flow(201,79)
   table(r.crop,316,59,[360,174,175,229,230],3)
  }
  if(n===40){
   text('Loss',r.loss,56,197,545,48,23,true,teal)
   photo('loss',56,253,530,290,7/3.8)
   text('Confusion',r.cm,620,197,604,48,23,true,teal)
   table(v,262,65,[201,116,91,85,111],1,620)
  }
  if(n===41){
   photo('technical_06_patches',56,240,497,280,1516/748)
   table(v,235,73,[441,191],3,592)
  }
  if(n===42){
   flow(191,74)
   photo('detection',56,284,443,250,1280/854)
   text('Example',r.pred,56,536,484,39,20,true,body)
   stat(r.base,'95,45% AP50',547,278,672)
   stat(r.healthy,'47 / 47',547,422,670,'#953921')
  }
  if(n===43){
   flow(191,85,true)
   table(r.alerts,300,52,[555,301,312],3)
  }
  text('Result',main,56,579,1172,55,main.length>83?24:27,true,teal)
  text('Limits',detail,56,636,1168,66,22,false,body)
  s.speakerNotes.text=[r.author,'',note,'','DentalSelfie RAG 88 · '+refs[i],n<42?'Notebooks 05–11 · docs/reports/training/ROI_09_COMBINED_FINDINGS_2026-10-22.md':'docs/reports/gingivitis_binary/BASELINE_RESULTS.md · data/runs/gum_weak_balanced_v1/summary.json','tai_example.py · tai_chart.py'].join('\n')
 }
}

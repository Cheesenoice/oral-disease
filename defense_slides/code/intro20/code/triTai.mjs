import {weights} from './weights.mjs'
import {probe} from './probe.mjs'
import fs from 'node:fs'
import {draw} from './diagram.mjs'
export function triTai(p,lang,folder,img){
 const r=JSON.parse(fs.readFileSync(new URL('./tai.'+lang+'.json',import.meta.url),'utf8'))
 const ink='#102F36',teal='#006D60',body='#27444A'
 const refs=['7, 42','9, 46','10, 42','10, 68']
 for(const [i,[section,title,lead,v,main,detail,note]] of r.pages.entries()){
  const n=34+i
  weights(p,n,lang,r.author)
  probe(p,n,lang,folder,img,r.author)
  const s=p.slides.add()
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
     c.text.style={typeface:'Calibri',fontSize:24,bold:!k||!j||k===hi,color:k?ink:'#FFFFFF',alignment:j?'right':'left',verticalAlignment:'middle'}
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
  text('Page',String(p.slides.items.length),1200,19,48,36,20,true,teal,'center')
  text('Title',title,54,57,1176,66,title.length>51?40:45,true)
  text('Lead',lead,56,123,1168,65,24,false,body)
  function stat(label,val,x,y,w,accent=teal){
   text('Value '+label,val,x,y,w,82,62,true,accent)
   text('Metric '+label,label,x,y+84,w,48,24,true,ink)
  }
  if(n===34){
   flow(196,70)
   photo('technical_01_bbox_crop',56,284,660,283,1891/833)
   stat('Macro-F1','48,32%',776,277,436)
   stat(r.rare,'0 / 49',776,420,436,'#953921')
  }
  if(n===35){
   flow(201,77)
   table(r.compare,306,60,[362,170,170,234,232],3)
  }
  if(n===36){
   flow(191,74)
   photo('detection',56,284,443,250,1280/854)
   text('Example',r.pred,56,536,484,39,20,true,body)
   stat(r.base,'95,45% AP50',547,278,672)
   stat(r.healthy,'47 / 47',547,422,670,'#953921')
  }
  if(n===37){
   flow(191,85,true)
   table(r.alerts,300,52,[555,301,312],3)
  }
  text('Result',main,56,579,1172,55,main.length>97?21.33:main.length>83?23.33:27,true,teal)
  text('Limits',detail,56,636,1168,66,22,false,body)
  s.speakerNotes.text=[r.author,'',note,'','DentalSelfie RAG 88 · '+refs[i],n<36?'Notebooks 05–11 · docs/reports/training/ROI_09_COMBINED_FINDINGS_2026-10-22.md':'docs/reports/gingivitis_binary/BASELINE_RESULTS.md · data/runs/gum_weak_balanced_v1/summary.json','tai_example.py · tai_chart.py'].join('\n')
 }
}

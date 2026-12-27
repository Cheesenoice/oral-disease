import {weights} from './weights.mjs'
import {probe} from './probe.mjs'
import fs from 'node:fs'
import {draw} from './diagram.mjs'
export function huuTri(p,lang,folder,img){
 const r=JSON.parse(fs.readFileSync(new URL('./tri.'+lang+'.json',import.meta.url),'utf8'))
 const ink='#102F36',teal='#006D60',body='#27444A'
 const refs=['11–12','13','15','16, 18','17–18','19–20']
 for(const [i,[section,title,lead,v,main,detail,note]] of r.pages.entries()){
  const n=38+i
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
   img(s,{path:folder+'assets/'+(key.startsWith('sample')?'':'tri/')+key+'.png',alt:key,fit:'contain',position:{left:x+(w-W)/2,top:y+(h-H)/2,width:W,height:H}})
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
     c.text.style={typeface:'Calibri',fontSize:22,bold:!k||!j||k===hi,color:k?ink:'#FFFFFF',alignment:j?'right':'left',verticalAlignment:'middle'}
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
  if(n!==40)text('Lead',lead,56,123,1168,65,24,false,body)
  if(n===38){
   photo('sample5',56,196,407,333,1)
   text('Caption',r.crowdCaption,45,535,446,38,19,true,body,'center')
   const a=box(r.crowdFlow[0],495,217,207,69,'start',21)
   text('Plus','+',703,220,50,59,42,true,teal,'center')
   const b=box(r.crowdFlow[1],756,217,193,69,'accent',21)
   arrow(b,box(r.crowdFlow[2],1001,217,222,69,'end',22))
   table(v,318,56,[234,150,140,203],3,496)
  }
  if(n===39){
   photo('crowding',46,209,522,296,7/4)
   text('Caption',r.epochs,56,507,502,48,21,true,body,'center')
   table(v,240,57,[177,140,148,170],3,588)
   text('Note',r.same,589,481,634,55,24,true,teal)
  }
  if(n===40){
   img(s,{path:folder+'../../../report/figure/IOP_Dental_compare.png',alt:title,fit:'contain',position:{left:38,top:128,width:651,height:566.32}})
   text('Lead',lead,725,134,490,114,25,false,body)
   const steps=v.map((label,j)=>box(label,725,267+j*113,484,77,['start','accent','end'][j],23.33))
   arrow(steps[0],steps[1],'bottom','top')
   arrow(steps[1],steps[2],'bottom','top')
   text('Ground truth',main,725,586,490,101,23,true,teal)
  }
  if(n===41){
   const rows=[0,1].map(k=>v.slice(3*k,3*k+3).map((x,j)=>box(x,56+412*j,192+k*135,344,70,['start','accent','end'][j],25)))
   rows.forEach(row=>line(...row))
   arrow(rows[0][1],rows[1][1],'bottom','top')
   text('Transfer',r.transfer,669,268,338,52,24,true,teal)
   table(r.before,418,49,[397,257,257,257],2)
  }
  if(n===42){
   flow(192,67,true)
   photo('spacing',48,279,451,272,7/4)
   table(r.progress,300,58,[207,91,132,155,122],3,517)
  }
  if(n===43){
   photo('paired',64,182,407,391,1080/1150)
   text('Paired',r.paired,520,197,703,42,27,true,teal)
   text('Explanation',r.caseText,520,243,703,83,24,false,body)
   text('Crop',r.crop,520,333,703,45,25,true)
   table(v,390,53,[354,174,175],1,520)
  }
  if(n!==40)text('Result',main,56,578,1172,55,main.length>85?24:26,true,teal)
  if(n!==40)text('Limits',detail,56,635,1168,67,22,false,body)
  s.speakerNotes.text=[r.author,'',note,'','DentalSelfie RAG 88 · '+refs[i],'docs/reports/EXPERIMENT_REPRODUCTION_INDEX.md',n<40?'Notebooks 16.54, 16.55 · CROWDING_FIPDZ_ADDON_DUAL_VALIDATION_2026-11-21.md':'Notebooks 16.62, 16.64 · paper/ic2it2027/Spacing_IC2IT.pdf · Table 2'].join('\n')
 }
}

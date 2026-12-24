import fs from 'node:fs'
import {draw} from './diagram.mjs'
export function mobile(p,lang,folder,img){
 const r=JSON.parse(fs.readFileSync(new URL('./mobile.'+lang+'.json',import.meta.url),'utf8'))
 const ink='#102F36',teal='#006D60',body='#27444A'
 for(const [i,[section,title,lead,v,main,detail,note]] of r.pages.entries()){
  const n=54+i
  const s=p.slides.add()
  s.background.fill='#F5F9F7'
  const {box,arrow,line}=draw(s)
  function text(name,value,left,top,width,height,size=24,bold=false,color=ink,alignment='left'){
   const a=s.shapes.add({name,geometry:'textbox',position:{left,top,width,height},fill:'none',line:{width:0,fill:'none',style:'solid'}})
   a.text=value;a.text.style={fontSize:Math.round(size*1.5)/1.5,typeface:'Calibri',color,bold,alignment,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}
  }
  function photo(key,x,y,w,h,ratio=4/3){
   const W=Math.min(w,h*ratio),H=W/ratio
   img(s,{path:folder+'assets/'+'mobile/'+key+'.png',alt:key,fit:'contain',position:{left:x+(w-W)/2,top:y+(h-H)/2,width:W,height:H}})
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
  if(n===54){
   const nodes=v.map((t,i)=>box(t,[56,470,884,884,470,56][i],i<3?218:422,340,106,i===0?'start':i===5?'end':'accent',26))
   line(...nodes.slice(0,3))
   arrow(nodes[2],nodes[3],'bottom','top')
   for(const i of [3,4])arrow(nodes[i],nodes[i+1],'left','right')
  }
  if(n===55){
   flow(198,70)
   photo('letterbox',49,306,570,237,2462/943)
   table(r.input,327,61,[218,133,225],1,648)
  }
  if(n===56){
   const root=box(v[0],56,262,194,78,'start')
   const end=box(v[5],1021,262,201,78,'end')
   for(let k=0;k<2;k++){
    const a=box(v[1+k],308,203+115*k,220,76,'accent',23.333)
    const b=box(v[3+k],580,203+115*k,380,76,'other',22)
    arrow(root,a,'right','left','elbow');line(a,b);arrow(b,end,'right','left','elbow')
   }
   table(r.routing,419,48,[465,313,390])
  }
  if(n===57){
   flow(188,75)
   table(r.bench,283,42,[205,166,166,179,179,273],4)
   text('Timing',r.time,56,538,1160,34,20,false,body)
  }
  if(n===58){
   photo('results',50,193,455,488,2208/2400)
   stat(v[0],'935 ms',565,195,640)
   stat(v[1],'1.178 ms',565,335,640)
   text('Offline',main,565,481,652,77,25.333,true,teal)
   text('Limit',detail,565,562,652,68,21.333,false,body)
   text('Archive',r.old,565,633,652,67,19.333,false,body)
  }else{
   text('Result',main,56,576,1168,54,27,true,teal)
   text('Scope',detail,56,633,1168,67,22,false,body)
  }
  s.speakerNotes.text=[r.author,note,'DentalSelfie RAG 88 · 27–29, 68, 71–77','clinic-system/android-app/models/exports.json','DentalDetector.kt','docs/reports/android/INT8_QDQ_SCREEN_2026-11-25.md','docs/reports/android/ANDROID_EMULATOR_E2E_2026-11-25.md'].join('\n\n')
 }
}

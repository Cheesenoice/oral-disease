import fs from 'node:fs'
import {draw} from './diagram.mjs'
export function rag(p,lang,folder,img){
 const r=JSON.parse(fs.readFileSync(new URL('./rag.'+lang+'.json',import.meta.url),'utf8'))
 const ink='#102F36',teal='#006D60',body='#27444A'
 for(const [i,[section,title,lead,v,main,detail,note]] of r.pages.entries()){
 const n=r.layouts[i]
  const s=p.slides.add()
  s.background.fill='#F5F9F7'
  const {box,arrow,line}=draw(s)
  function text(name,value,left,top,width,height,size=24,bold=false,color=ink,alignment='left'){
   const a=s.shapes.add({name,geometry:'textbox',position:{left,top,width,height},fill:'none',line:{width:0,fill:'none',style:'solid'}})
   a.text=value;a.text.style={fontSize:Math.round(size*1.5)/1.5,typeface:'Calibri',color,bold,alignment,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}
  }
  function photo(key,x,y,w,h,ratio=4/3){
   const W=Math.min(w,h*ratio),H=W/ratio
   img(s,{path:folder+'assets/'+(key==='chat'?'intro/':'overview/')+key+'.png',alt:key,fit:'contain',position:{left:x+(w-W)/2,top:y+(h-H)/2,width:W,height:H}})
  }
  function table(rows,y,h,widths,hi=-1,x=56,align=[],fontSize=24){
   const t=s.tables.add({rows:rows.length,columns:widths.length,left:x,top:y,width:widths.reduce((a,b)=>a+b),height:h*rows.length,columnWidths:widths,values:rows})
   t.styleOptions={headerRow:false,bandedRows:false,firstColumn:false}
   t.borders.assign({fill:'#FFFFFF',width:2,style:'solid'})
   rows.forEach((row,k)=>{
    t.rows[k].height=h
    row.forEach((_,j)=>{
     const c=t.getCell(k,j)
     c.fill=!k?ink:k===hi?'#BDEADB':k%2?'#DEEEEB':'#EAF3EF'
     c.margins={top:0,bottom:0,left:12,right:12};c.anchor='center'
     c.text.style={typeface:'Calibri',fontSize,bold:!k||!j||k===hi,color:k?ink:'#FFFFFF',alignment:align[j]??(j?'right':'left'),verticalAlignment:'middle'}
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
  if(n==='coverage'){
   table(v,192,52,[178,411,94,90,395],-1,56,['left','left','center','center','left'],22.6667)
  }
  if(n==='evidence'){
   photo('crowded-p3',56,190,318,496,340/530)
   table(v,198,78,[227,600],-1,397,['left','left'],22.6667)
   text('Result',main,397,522,827,82,26,true,teal)
   text('Scope',detail,397,610,827,82,22,false,body)
  }
  if(n==='publishing'){
   const a=box(v[0],56,205,305,98,'start',24)
   const b=box(v[1],432,205,340,98,'accent',24)
   const c=box(v[2],875,205,349,98,'mid',24)
   const d=box(v[3],432,413,340,98,'other',24)
   const e=box(v[4],875,413,349,98,'end',24)
   line(a,b,c)
   arrow(b,d,'bottom','top')
   arrow(c,e,'bottom','top')
   arrow(d,e)
   text('Example',r.example,56,344,307,198,22,false,body)
  }
  if(n===59){
   const nodes=v.map((t,k)=>box(t,[56,471,886,886,471,56][k],k<3?207:403,338,110,k===0?'start':k===5?'end':'accent',25.333))
   line(...nodes.slice(0,3));arrow(nodes[2],nodes[3],'bottom','top')
   for(const k of [3,4])arrow(nodes[k],nodes[k+1],'left','right')
  }
  if(n===60){
   photo('chat',55,191,223,370,585/1300)
   const a=box(v[0],315,218,247,91,'start')
   const b=box(v[1],665,205,286,86,'accent',22)
   const c=box(v[2],665,336,286,86,'other',22)
   const d=box(v[3],665,471,286,82,'accent',22)
   const e=box(v[4],1008,331,215,90,'end',22)
   arrow(a,b,'right','left','elbow');arrow(a,c,'bottom','left','elbow');arrow(c,d,'bottom','top')
   arrow(d,e,'right','bottom','elbow')
  }
  if(n===61){
   box(r.formula[0],56,200,290,72,'start')
   text('Plus','+',349,193,67,83,48,true,teal,'center')
   const b=box(r.formula[1],418,200,198,72,'accent',28)
   arrow(b,box(r.formula[2],674,200,245,72,'end',24))
   text('W',r.definition,947,191,283,93,21.33,false,body)
   table(v,306,58,[353,232,163,224,196],1)
  }
  if(n===62||n===63){
   photo(n===62?'ranking':'reader',56,188,232,492,375/790)
   if(n===62){
    line(...v.map((t,k)=>box(t,330+232*k,217,196,80,k===0?'start':k===3?'end':'accent',22)))
    table(r.query,330,45,[368,207,313],1,330)
   }else{
    table(v,220,63,[232,216,185,255],1,330)
   }
   text('Result',main,330,516,892,68,27.333,true,teal)
   text('Scope',detail,330,586,888,100,23.333,false,body)
  }
  if(n===64){
   flow(202,78)
   table(r.privacy,313,59,[316,852])
  }
  if(n!==62&&n!==63&&n!=='evidence'){
   text('Result',main,56,568,1170,61,26,true,teal)
   text('Scope',detail,56,633,1170,70,22,false,body)
  }
  s.speakerNotes.text=[r.author,note,...(r.references[n]??[]),'DentalSelfie RAG 88 · 85–88','report/07_RAG_DENTALSELFIE_VI.md','web-demo/src/chat-evidence.ts · web-demo/src/dental-library.ts · web-demo/tests/chat.test.ts'].join('\n\n')
 }
}

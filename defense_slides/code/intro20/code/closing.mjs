import fs from 'node:fs'
import {draw} from './diagram.mjs'

export function closing(p,lang,folder,img){
 const r=JSON.parse(fs.readFileSync(new URL('./closing.'+lang+'.json',import.meta.url),'utf8'))
 const ink='#102F36',teal='#006D60',body='#27444A'
 const refs=['report/08_TINH_NANG_DENTALSELFIE_VI.md §2, 4, 5, 7','DentalDetector.kt, predict() · va_examples.py · Zenodo D1','va.vi.json · tai.vi.json · tri.vi.json','clinic-system/android-app/models/manifest.json · va.vi.json · tai.vi.json · tri.vi.json','report/08_TINH_NANG_DENTALSELFIE_VI.md §4.2 · intro/lower.png','tri/paired.png · tai.vi.json · va.vi.json','report/08_TINH_NANG_DENTALSELFIE_VI.md §8','report/07_RAG_DENTALSELFIE_VI.md · report/08_TINH_NANG_DENTALSELFIE_VI.md · mobile.vi.json','']
 for(const [i,[section,title,lead,v,result,note]] of r.pages.entries()){
  const s=p.slides.add()
  const {box,line,arrow}=draw(s)
  function text(name,value,left,top,width,height,size=24,bold=false,color=ink,alignment='left'){
   const a=s.shapes.add({name,geometry:'textbox',position:{left,top,width,height},fill:'none',line:{width:0,fill:'none',style:'solid'}})
   a.text=value;a.text.style={fontSize:Math.round(size*1.5)/1.5,typeface:'Calibri',color,bold,alignment,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}
  }
  function photo(key,x,y,w,h,alt){
   img(s,{path:folder+'assets/'+key+'.png',alt,fit:'contain',position:{left:x,top:y,width:w,height:h}})
  }
  function table(x,y,widths,h,align,size=24){
   const t=s.tables.add({rows:v.length,columns:widths.length,left:x,top:y,width:widths.reduce((a,b)=>a+b),height:h*v.length,columnWidths:widths,values:v})
   t.styleOptions={headerRow:false,bandedRows:false,firstColumn:false}
   t.borders.assign({fill:'#FFFFFF',width:2,style:'solid'})
   v.forEach((row,k)=>{
    t.rows[k].height=h
    row.forEach((_,j)=>{
     const c=t.getCell(k,j)
     c.fill=!k?ink:k%2?'#DEEEEB':'#EAF3EF'
     c.margins={top:0,bottom:0,left:12,right:12};c.anchor='center'
     c.text.style={typeface:'Calibri',fontSize:size,bold:!k||!j,color:k?ink:'#FFFFFF',alignment:align[j],verticalAlignment:'middle'}
    })
   })
  }
  s.speakerNotes.text=[r.author,note,refs[i]].filter(Boolean).join('\n\n')
  if(i===6||i===8){
   s.background.fill='#FFFFFF'
   text('Title',title,45,i===6?273:230,1190,158,80,true,teal,'center')
   if(i===8)text('Q&A',lead,64,393,1152,65,34,false,ink,'center')
   continue
  }
  s.background.fill='#F5F9F7'
  text('Section',section+'     /     '+r.author,56,19,1100,36,21,true,teal)
  text('Page',String(p.slides.items.length),1200,19,48,36,20,true,teal,'center')
  text('Title',title,54,57,1176,66,title.length>51?38:44,true)
  text('Lead',lead,56,123,1168,66,24,false,body)
  if(i===0){
   const a=box(v[0],56,239,246,87,'start',23)
   const b=box(v[1],352,194,228,68,'accent',23)
   const c=box(v[2],352,309,228,68,'accent',23)
   const d=box(v[3],636,194,302,68,'mid',22)
   const e=box(v[4],636,309,302,68,'mid',22)
   const f=box(v[5],1000,242,224,88,'end',23)
   arrow(a,b,'right','left','elbow');arrow(a,c,'right','left','elbow')
   arrow(b,d);arrow(c,e);arrow(d,f,'right','left','elbow');arrow(e,f,'right','left','elbow')
   const g=box(v[6],741,418,197,75,'accent',22)
   const h=box(v[7],741,522,197,75,'accent',22)
   arrow(f,g,'bottom','right','elbow');arrow(f,h,'bottom','right','elbow')
   for(let k=0;k<2;k++)arrow([g,h][k],box(v[8+k],56,418+104*k,618,75,'mid',22),'left','right')
  }
  if(i===1){
   photo('va/original',56,207,352,264,v[0]);photo('closing/input',506,207,264,264,v[1]);photo('va/caries',872,207,352,264,v[2])
   for(const x of [410,771])text('Arrow','→',x,280,94,98,58,true,teal,'center')
   ;[56,462,872].forEach((x,j)=>text('Caption',v[j],x,474,352,43,23,true,ink,'center'))
   ;[56,644].forEach((x,j)=>text('Example',v[4+j*2],x,522,558,85,23,false,body))
  }
  if(i===2){
   const categories=v,ts={typeface:'Calibri',fontSize:22,fill:ink}
   const scores=[1,2,4,5,6].map(k=>Number(r.pages[3][3][k][3].replace(',','.').replace('%',''))/100)
   s.charts.add('bar',{position:{left:56,top:195,width:1168,height:416},categories,
    series:[r.before,scores].map((values,j)=>({name:r.chart[j],categories,values,fill:j?teal:'#8197A5',valuesFormatCode:'0.00%'})),
    hasLegend:true,legend:{position:'bottom',textStyle:ts},barOptions:{direction:'column',grouping:'clustered',gapWidth:60},
    dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00%',numberFormatSourceLinked:false,textStyle:{...ts,fontSize:20,bold:true}},
    xAxis:{textStyle:ts},yAxis:{min:0,max:1.1,majorUnit:0.2,numberFormatCode:'0%',textStyle:{...ts,fontSize:18}}})
  }
  if(i===3)table(56,205,[174,343,315,148,188],55,['left','left','left','right','right'])
  if(i===4){
   for(let k=0;k<2;k++){
    photo('intro/'+['saved','lower'][k],56+244*k,194,207,460,r.example[k])
    text('Caption',r.example[k],45+244*k,657,230,40,20,true,teal,'center')
   }
   text('Review',r.example[2],572,209,650,57,29,true)
   table(572,284,[212,212,228],58,['left','right','right'])
   text('Filter',r.example[3],572,480,650,90,25,false,body)
   text('Finding',result,572,574,650,110,26,true,teal)
  }
  if(i===5){
   photo('tri/paired',56,191,400,426,v[0])
   for(let k=0;k<3;k++){
    text('Label',v[2*k],500,196+k*138,712,41,27,true,teal)
    text('Case',v[2*k+1],500,238+k*138,706,85,23,false,body)
   }
  }
  if(i===7)table(56,204,[246,479,443],98,['left','left','left'],23.3333)
  if(i!==4)text('Conclusion',result,56,626,1168,78,26,true,teal)
 }
}

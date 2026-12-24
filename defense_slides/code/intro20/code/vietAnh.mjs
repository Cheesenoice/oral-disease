import {weights} from './weights.mjs'
import {probe} from './probe.mjs'
import fs from 'node:fs'
import {draw} from './diagram.mjs'
export function vietAnh(p,lang,folder,img){
 const r=JSON.parse(fs.readFileSync(new URL('./va.'+lang+'.json',import.meta.url),'utf8'))
 const ink='#102F36',teal='#006D60',body='#27444A'
 const refs=['21, 57','4, 5','5, 25','23, 57','22, 57','24, 58','24','25, 26','26, 63','23, 26, 60']
 for(const [i,[section,title,lead,v,main,detail,note]] of r.pages.entries()){
  const n=24+i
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
   img(s,{path:folder+'assets/'+(key==='atlas4'?'':'va/')+key+'.png',alt:key,fit:'contain',position:{left:x+(w-W)/2,top:y+(h-H)/2,width:W,height:H}})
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
     c.text.style={typeface:'Calibri',fontSize:n===32||n===33?22:24,bold:!k||!j||k===hi,color:k?ink:'#FFFFFF',alignment:j?'right':'left',verticalAlignment:'middle'}
    })
   })
  }
  function flow(y,h,plus=false){
   const gap=plus?56:44,w=(1168-(v.length-1)*gap)/v.length
   const a=v.map((t,k)=>box(t,56+k*(w+gap),y,w,h,k===0?'start':k===v.length-1?'end':'accent',24))
   if(plus){text('Plus','+',56+w,y,gap,h,50,true,teal,'center');line(...a.slice(1))}
   else line(...a)
  }
  function strip(keys,y,h,labels){
   const w=(1168-(keys.length-1)*18)/keys.length
   keys.forEach((k,j)=>{
    const x=56+j*(w+18)
    photo(k,x,y,w,h,4/3)
    if(labels)text('Caption '+j,labels[j],x,y+h+5,w,36,22,true,body,'center')
   })
  }
  text('Section',section+'     /     '+r.author,56,19,1100,36,21,true,teal)
  text('Page',String(p.slides.items.length),1200,19,48,36,20,true,teal,'center')
  text('Title',title,54,57,1176,66,title.length>51?40:45,true)
  text('Lead',lead,56,123,1168,65,24,false,body)
  if(n===24){flow(214,65);strip(['original','gray','mask','rule'],306,208)}
  if(n===25){strip(['original','layer0','layer4','layer10','caries'],201,198,r.features);flow(466,85)}
  if(n===26){
   flow(207,88,true)
   photo('caries',54,316,321,230);photo('calc',388,316,244,230,1)
   text('D1',r.specialists[0],54,549,321,34,20,true,teal,'center')
   text('OH',r.specialists[1],379,549,276,34,20,true,teal,'center')
   text('Decision',main,673,330,539,90,32,true,teal)
   text('Rationale',detail,673,425,539,145,26,false,body)
  }
  if(n===27){photo('compare',56,193,1168,230,2702/700);table(v,436,44,[240,157,194,203,190,184],2)}
  if(n===28){strip(['original','blur','dark','jpeg'],190,134,v.slice(1).map(a=>a[0]));table(v,377,39,[260,286,295,327],2)}
  if(n===29){
   photo('atlas4',56,207,704,333,1041/490)
   v.forEach((a,j)=>{
    text('Cohort '+j,a,813,201+171*j,411,47,26,true,body)
    text('AP50 '+j,r.mixed[1][1+j]+' AP50',810,247+171*j,419,89,54,true,j?'#963C22':teal)
   })
  }
  if(n===30){
   flow(205,76,true)
   table(r.mixed,315,65,[433,340,395],2)
  }
  if(n===31){flow(202,95);table(r.stages,323,54,[430,360,378])}
  if(n===32){
   photo('curve',56,198,541,252,6.8/3.5)
   text('Curve',r.curve,56,453,541,42,20,true,body,'center')
   text('Choice',main,634,205,585,110,34,true,teal)
   text('Tradeoff',detail,634,320,585,139,25,false,body)
   table(v,499,56,[210,172,221,262,303],2)
  }
  if(n===33){
   photo('caries',56,212,267,205);photo('calc',338,212,205,205,1)
   r.pred.forEach((a,j)=>text('Prediction '+j,a,j?338:56,424,j?205:267,43,23,true,teal,'center'))
   table(v,202,68,[222,189,102,142],-1,569)
   text('Decision',main,56,515,1168,59,30,true,teal)
   text('Lesson',detail,56,582,1168,76,27,false,body)
  }
  if(![26,32,33].includes(n)){
   text('Decision',main,56,579,1172,55,main.length>84?24:27,true,teal)
   text('Scope',detail,56,637,1170,62,22,false,body)
  }
  s.speakerNotes.text=[r.author,'',note,'','DentalSelfie RAG 88 · '+refs[i],n<=28?'notebooks/03, 04, 10.2 · docs/reports/post09/caries/summary.json':'notebooks/calculus/14.43, 14.46, 14.47, 14.48 · docs/reports/EXPERIMENT_REPRODUCTION_INDEX.md','va_examples.py · va_chart.py'].join('\n')
 }
}



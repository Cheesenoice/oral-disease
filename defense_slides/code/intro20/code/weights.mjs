import fs from 'node:fs'
import {draw} from './diagram.mjs'
export function weights(p,n,lang,author){
 const item=JSON.parse(fs.readFileSync(new URL('./weights.'+lang+'.json',import.meta.url),'utf8'))[n]
 if(!item)return
 const [section,title,lead,rows,result,detail,note,source]=item
 const s=p.slides.add(),{box,line,arrow}=draw(s),ink='#102F36',green='#006D60'
 s.background.fill='#F5F9F7'
 function text(name,value,left,top,width,height,fontSize,bold=true,color=ink){
  const a=s.shapes.add({name,geometry:'textbox',position:{left,top,width,height},fill:'none',line:{width:0,fill:'none',style:'solid'}})
  a.text=value;a.text.style={typeface:'Calibri',fontSize,bold,color,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}
 }
 text('Section',section+'     /     '+author,56,22,960,36,22,true,green)
 text('Page',String(p.slides.items.length),1210,22,45,36,20,true,green)
 text('Title',title,54,60,1184,68,title.length>56?38:42)
 text('Lead',lead,56,134,1168,66,24,false)

 const node=(i,x,y,w,style='accent',h=74)=>box(rows[i],x,y,w,h,style,22)
 const down=(a,b)=>arrow(a,b,'bottom','top')
 const fork=(a,b,c)=>{for(const dst of [b,c])arrow(a,dst,'right','left','elbow')}
 if(n===27){
  const root=node(0,56,329,184,'start')
  const a=node(1,313,235,200),b=node(2,313,428,200)
  const baseline=node(3,572,235,306),app=node(3,572,428,306)
  fork(root,a,b)
  
  line(a,baseline,node(4,943,235,281,'other'))
  line(b,app,node(5,943,428,281,'end'))
 }
 if(n===32){
  const root=node(0,56,220,236,'start'),mix=node(1,357,220,251),bal=node(2,675,220,240)
  line(root,mix,bal,node(3,978,220,246,'other'))
  const direct=node(4,56,365,397)
  arrow(root,direct,'bottom','top','elbow')
  const final=node(5,675,465,240,'end')
  arrow(direct,final,'right','left','elbow')
 }
 if(n===36){
  const roi=node(0,56,257,230,'start'),a=node(1,396,204,340),b=node(2,396,310,340)
  fork(roi,a,b)
  const result=node(3,903,257,321,'other')
  for(const src of [a,b])arrow(src,result,'right','left','elbow')
  const root=node(4,56,466,230,'start'),teacher=node(5,357,410,253),pseudo=node(6,680,410,224)
  const app=node(7,972,466,252,'end')
  arrow(root,teacher,'right','left','elbow')
  line(teacher,pseudo)
  arrow(pseudo,app,'right','top','elbow')
  arrow(root,app)
 }
 if(n===39){
  const root=node(0,56,210,249,'start'),data=node(1,56,365,249)
  down(root,data)
  const a=node(2,415,245,254),b=node(3,415,422,254)
  fork(data,a,b)
  line(a,node(4,928,245,293,'other'))
  fork(b,node(5,928,361,293,'other'),node(6,928,472,293,'end'))
 }
 if(n===42){
  const root=node(0,56,214,267,'start')
  line(root,node(1,410,214,262,'other'))
  const seg=node(2,56,456,267,'start'),mask=node(3,410,456,262)
  line(seg,mask)
  const transfer=node(4,410,334,262)
  arrow(mask,transfer,'top','bottom')
  arrow(root,transfer,'bottom','left','elbow')
  fork(transfer,node(5,910,267,308,'other'),node(6,910,435,308,'end'))
 }
 text('Conclusion',result,56,562,1170,68,26,true,green)
 text('Detail',detail,56,633,1170,66,22,false)
 s.speakerNotes.text=[author,note,source].join('\n\n')
}



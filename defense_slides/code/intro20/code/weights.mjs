import fs from 'node:fs'
import {draw} from './diagram.mjs'
export function weights(p,n,lang,author){
 const item=JSON.parse(fs.readFileSync(new URL('./weights.'+lang+'.json',import.meta.url),'utf8'))[n]
 if(!item)return
 const [section,title,lead,rows,result,detail,note,source]=item
 const s=p.slides.add(),{box,line}=draw(s),ink='#102F36',green='#006D60'
 s.background.fill='#F5F9F7'
 function text(name,value,left,top,width,height,fontSize,bold=true,color=ink){
  const a=s.shapes.add({name,geometry:'textbox',position:{left,top,width,height},fill:'none',line:{width:0,fill:'none',style:'solid'}})
  a.text=value;a.text.style={typeface:'Calibri',fontSize,bold,color,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}
 }
 text('Section',section+'     /     '+author,56,22,960,36,22,true,green)
 text('Page',String(p.slides.items.length),1210,22,45,36,20,true,green)
 text('Title',title,54,60,1184,68,title.length>56?38:42)
 text('Lead',lead,56,134,1168,66,24,false)
 rows.forEach(([label,...stages],i)=>{
  const end=i===rows.length-1,step=340/rows.length,h=Math.min(110,step-16),y=212+i*step+(step-h)/2
  text('Track '+i,label,56,y,187,h,22,true,end?green:ink)
  const w=stages.length===4?212:300,gap=stages.length===4?42:37
  let x=250
  line(...stages.map((v,j)=>{
   const width=n===32&&end?[212,466,212][j]:w
   const node=box(v,x,y,width,h,j===0?'start':j===stages.length-1?(end?'end':'accent'):'other',rows.length===4||stages.length===4?22:24)
   x+=width+gap
   return node
  }))
 })
 text('Conclusion',result,56,562,1170,68,26,true,green)
 text('Detail',detail,56,633,1170,66,22,false)
 s.speakerNotes.text=[author,note,source].join('\n\n')
}


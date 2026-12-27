import fs from 'node:fs'

const slots={27:'caries',30:'calculus',37:'gingiva',39:'crowding',42:'spacing'}
export function probe(p,n,lang,folder,img,author){
 const key=slots[n]
 if(!key)return
 const r=JSON.parse(fs.readFileSync(new URL('./features.'+lang+'.json',import.meta.url),'utf8'))
 const base=folder+'assets/probes/'
 const m=JSON.parse(fs.readFileSync(base+'probe.json','utf8'))[key]
 const [section,title,model,alter,feature,observation,design,talk]=r[key]
 const s=p.slides.add(),ink='#102F36',teal='#006D60'
 s.background.fill='#F5F9F7'
 function label(name,value,left,top,width,height,fontSize,bold=false,color=ink,alignment='left'){
  const b=s.shapes.add({geometry:'textbox',name,position:{left,top,width,height},fill:'none',line:{width:0,style:'solid',fill:'none'}})
  b.text=value;b.text.style={typeface:'Calibri',fontSize,bold,color,alignment,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}
 }
 label('Section',section+'     /     '+author,56,20,930,36,22,true,teal)
 label('Page',String(p.slides.items.length),1200,20,48,36,20,true,teal,'center')
 label('Title',title,54,58,1180,65,title.length>51?40:44,true)
 if(key==='crowding' && lang==='vi') label('Cues',feature,56,120,1168,64,22,true,teal)
 else label('Cues',feature,56,129,1168,44,28,true,teal)

 const dims=[m.size,m.size/8,m.size/32]
 const keys=['input','P3','P5','boxes','altered']
 keys.forEach((k,j)=>{
  const x=56+j*236
  label(k,j<4?r.labels[j]:alter,x,187,224,37,22,true,ink,'center')
  const ratio=m.shape[0]/m.shape[1],width=224,height=224/ratio
  img(s,{path:base+key+'_'+k+'.png',alt:k,fit:'contain',position:{left:x,top:229+(224-height)/2,width,height}})
  const value=j===0?m.shape.join(' × '):j<3?dims[j]+' × '+dims[j]:(j===3?m.count:m.changed)+' '+r.unit
  label(k+' detail',value,x,456,224,42,24,true,j===4?'#984520':teal,'center')
 })
 label('Observation',observation,56,505,1170,68,26,true)
 label('Learning',model+' ('+m.size+' px)  ·  '+design,56,575,1172,68,23.333,false,teal)
 label('Scope',r.scope,56,650,1172,44,20,false,'#395461')
 s.speakerNotes.text=[author,talk,r.method,'data/demo_images/images/'+m.image,'clinic-system/android-app/models/source/'+key+'.pt','probe_features.py'].join('\n\n')
}


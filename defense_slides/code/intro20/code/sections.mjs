import fs from 'node:fs'
export function addSections(p,lang){
 const sections=JSON.parse(fs.readFileSync(new URL('./sections.'+lang+'.json',import.meta.url),'utf8'))
 const starts=Object.keys(sections).map(Number)
 const page=n=>n+starts.filter(i=>i<=n).length
 for(const i of starts.reverse()){
  const s=p.slides.add()
  s.background.fill='#FFFFFF'
  const title=s.shapes.add({name:'Section title',geometry:'textbox',position:{left:54,top:211,width:1172,height:298},fill:'none',line:{width:0,style:'solid',fill:'none'}})
  title.text=sections[i]
  title.text.style={typeface:'Calibri',fontSize:sections[i].length>28?70:82,bold:true,color:'#006D60',alignment:'center',verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}
  s.moveTo(i-1)
 }
 return page
}

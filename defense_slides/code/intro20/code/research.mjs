import {draw} from './diagram.mjs'

// Table 2, saved checkpoints on the same 477 validation images.
const scores = [[.5709, .2242], [.6068, .2429]]
const ink='#102F36', teal='#006D60', body='#27444A'
export function addResearch(p,{research:r,common},lang,folder,img) {
  let s
  function page(index,section,x,title,size) {
    s=p.slides.add()
    s.background.fill='#F5F9F7'
    text('Section', section,x,23,670,37,22,true,teal)
    text('Page',String(index),1210,25,45,35,20,true,teal)
    text('Title',title,x-2,63,1232-x,66,size,true)
  }
  function text(name,value,left,top,width,height,size,bold=false,color=ink,alignment='left') {
    const b=s.shapes.add({name,geometry:'textbox',position:{left,top,width,height},
      fill:'none',line:{style:'solid',width:0,fill:'none'}})
    b.text=value
    b.text.style={typeface:'Calibri',fontSize:Math.round(size*1.5)/1.5,
      color,bold,alignment,verticalAlignment:'middle',wrap:'square',autoFit:'none',
      insets:{left:0,right:0,top:0,bottom:0}}
  }
  function image(key,alt,left,top,width,height) {
    img(s,{path:folder+'assets/ic2it-'+key+'.png',position:{left,top,width,height},fit:'contain',alt})
  }
  function notes(talk,qa) {
    s.speakerNotes.text=[talk,'',qa,'',common.sources,r.reference].join('\n')
  }
  page(14,r.section,492,r.title,46)
  image('print',r.reference,37,30,420,660)
  text('Displacement',r.example,492,134,731,102,27,false,body)
  text('Contribution',r.contribution,492,247,730,46,30,true,teal)
  const flow=draw(s)
  flow.line(...r.flow.map((v,i)=>flow.box(v,492+i*257,306,216,88,['start','accent','end'][i],24)))
  text('Scale',r.description,492,407,732,110,24,false,body)
  image('logo',r.conference,492,539,187,122)
  text('Conference',r.conference,696,548,235,47,28,true)
  text('Invitation',r.caption,696,595,237,50,21,false,body)
  image('cfp',r.caption,945,528,278,160)
  notes(r.notes,r.extra)

  page(15,r.resultsSection,56,r.resultsTitle,48)
  text('Controlled comparison',r.control,56,131,1184,47,25,false,body)
  const {box,arrow}=draw(s)
  box(r.baseline,56,193,320,90,'start',25)
  text('Plus','+',384,188,75,95,64,true,teal,'center')
  const nwd=box(r.added,466,193,352,90,'accent',25)
  arrow(nwd,box(r.combined,887,193,337,90,'end',25))
  const categories=r.categories, ts={typeface:'Calibri',fontSize:22,fill:ink}
  s.charts.add('bar',{
    position:{left:52,top:309,width:680,height:296},categories,
    series:scores.map((values,i)=>({name:r.labels[i],categories,values,
      fill:i?teal:'#8197A5',valuesFormatCode:'0.00%'})),
    hasLegend:true,legend:{position:'bottom',textStyle:ts},
    barOptions:{direction:'column',grouping:'clustered',gapWidth:80},
    dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00%',numberFormatSourceLinked:false,textStyle:{...ts,bold:true}},
    xAxis:{textStyle:ts},yAxis:{min:0,max:0.8,majorUnit:0.2,numberFormatCode:'0%',textStyle:{...ts,fontSize:18},
      majorGridlines:{width:1,fill:'#D5E1DE',style:'solid'}}})
  const pct=x=>(x*100).toLocaleString(lang,{minimumFractionDigits:2,maximumFractionDigits:2})
  categories.forEach((metric,i)=>{
    const a=scores[0][i],b=scores[1][i],y=316+132*i
    text(metric+' change','+'+pct(b-a),770,y,167,63,53,true,teal)
    text(metric+' units',r.points,940,y+10,278,52,26,true,teal)
    text(metric,[metric,r.before,pct(a)+'%',r.after,pct(b)+'%'].join(' '),772,y+65,463,48,26,true)
  })
  text('Decision',r.tradeoff,56,613,1175,44,23,true)
  text('Scope',r.scope,56,661,1175,36,20,false,body)
  notes(r.talk,r.qa)
}

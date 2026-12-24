import {draw} from './diagram.mjs'

// Table 2, saved checkpoints on the same 477 validation images.
const scores = [[.6614,.5302,.5709,.2242],[.6634,.5953,.6068,.2429]]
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
  page(14,r.section,492,r.title,42)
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


  page(15,r.resultsSection,56,r.resultsTitle,42)
  text('Control',r.control,56,119,1170,44,22,false,body)
  const pct=x=>(x*100).toLocaleString(lang,{minimumFractionDigits:2,maximumFractionDigits:2})
  const rows=[r.headers,...r.categories.map((name,i)=>[name,pct(scores[0][i])+'%',pct(scores[1][i])+'%','+'+pct(scores[1][i]-scores[0][i])])]
  const table=s.tables.add({rows:5,columns:4,left:56,top:176,width:750,height:250,columnWidths:[180,155,211,204],values:rows})
  table.styleOptions={headerRow:false,bandedRows:false,firstColumn:false}
  table.borders.assign({fill:'#FFFFFF',width:2,style:'solid'})
  rows.forEach((row,i)=>{
    table.rows[i].height=50
    row.forEach((_,j)=>{
      const c=table.getCell(i,j)
      c.fill=i===0?ink:i===2?teal:'#E2F0ED'
      c.anchor='center'
      c.margins={top:0,bottom:0,left:16,right:16}
      c.text.style={typeface:'Calibri',fontSize:i===2?28:24,color:i===0||i===2?'#FFFFFF':ink,bold:i===0||i===2||j===0||j===3,alignment:j?'right':'left',verticalAlignment:'middle'}
    })
  })
  const categories=r.categories.slice(0,2), ts={typeface:'Calibri',fontSize:20,fill:ink}
  s.charts.add('bar',{
    position:{left:835,top:170,width:385,height:266},categories,
    series:scores.map((values,i)=>({name:r.labels[i],categories,values:values.slice(0,2),
      fill:i?teal:'#8197A5',valuesFormatCode:'0.00%'})),
    hasLegend:true,legend:{position:'bottom',textStyle:ts},
    barOptions:{direction:'column',grouping:'clustered',gapWidth:40},
    dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00%',numberFormatSourceLinked:false,textStyle:{...ts,fontSize:16,bold:true}},
    xAxis:{textStyle:ts},yAxis:{min:0,max:0.8,majorUnit:0.2,numberFormatCode:'0%',textStyle:{...ts,fontSize:18},
      majorGridlines:{width:1,fill:'#D5E1DE',style:'solid'}}})

  text('Scope',r.scope,56,436,1170,34,20,false,body)
  const {box,arrow,line}=draw(s)
  text('Train',r.train,56,488,170,66,22,true)
  box(r.baseline,233,488,156,66,'start',22)
  text('Plus','+',390,488,44,66,38,true,teal,'center')
  const nwd=box(r.added,435,488,152,66,'accent',22)
  arrow(nwd,box(r.combined,624,488,208,66,'end',21.33))
  text('Mobile',r.mobile,56,581,170,66,22,true)
  line(...r.inference.map((v,i)=>box(v,[233,435,624][i],581,[156,152,208][i],66,['start','accent','end'][i],21.33)))
  text('Benefit',r.benefit,862,477,365,74,26,true,teal)
  text('Reason',r.detail,862,554,365,132,22,false,body)
  notes(r.talk,r.qa)
}


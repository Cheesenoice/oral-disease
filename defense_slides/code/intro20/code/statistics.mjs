import {draw} from './diagram.mjs'
export function statistics(p,{stats:r,common,datasets},lang){
 const ink='#102F36',teal='#006D60'
 let s
 function text(name,value,x,y,w,h,fontSize=24,bold=false,color=ink){
  const a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{width:0,fill:'none',style:'solid'}})
  a.text=value
  a.text.style={fontSize:Math.round(fontSize*1.5)/1.5,typeface:'Calibri',color,bold,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:{left:0,right:0,top:0,bottom:0}}
 }
 function page(i){
  s=p.slides.add();s.background.fill='#F5F9F7'
  text('Section',common.dataset,56,24,760,36,22,true,teal)
  text('Page',String(i+21),1210,25,45,35,20,true,teal)
  text('Title',r.titles[i],54,61,1170,66,46,true)
  text('Lead',r.leads[i],56,128,1172,44)
  s.speakerNotes.text=[r.notes[i],'',common.sources,'notebooks/00_dataset_atlas.ipynb',...datasets.map(d=>d.ref)].join('\n')
 }
 function table(rows,y,h,widths){
  const t=s.tables.add({rows:rows.length,columns:widths.length,left:56,top:y,width:1168,height:h*rows.length,columnWidths:widths,values:rows})
  t.styleOptions={headerRow:false,bandedRows:false,firstColumn:false}
  t.borders.assign({fill:'#FFFFFF',width:2,style:'solid'})
  rows.forEach((row,i)=>{
   t.rows[i].height=h
   row.forEach((_,j)=>{
    const c=t.getCell(i,j)
    c.fill=i===0?ink:i%2?'#DCEEE9':'#ECF3F1'
    c.margins={top:0,bottom:0,left:8,right:8};c.anchor='center'
    c.text.style={typeface:'Calibri',fontSize:widths.length===7?20:22,bold:!i||!j,color:i?ink:'#FFFFFF',alignment:j && !(widths.length===7 && j===1)?'right':'left',verticalAlignment:'middle'}
   })
  })
 }
 page(0)
 const n=v=>Number(v.replaceAll('.',''))
 const pair=(i,a,b)=>[...datasets[i].rows[a].slice(1),...(b?datasets[i].rows[b].slice(1):['–','–'])]
 const calc=datasets[2].rows.slice(1).map(([,a,b])=>[...a.split(' / '),...(b.includes('/')?b.split(' / '):['–','–'])])
 const data=[pair(0,1,2),pair(1,1,2),...calc,pair(3,1,4),pair(3,2),pair(4,2,3)]
 table([r.headers,...data.map((row,i)=>[r.names[i],r.sources[i],...row,row[2]==='–'?'–':(n(row[3])/n(row[2])).toLocaleString(lang,{minimumFractionDigits:2,maximumFractionDigits:2})])],177,48,[165,359,110,142,97,127,168])
 r.foot.forEach((v,i)=>text('Scope '+i,v,56,617+i*39,1170,37,22,!i,i?ink:teal))
 page(1)
 const categories=r.chartNames, ts={typeface:'Calibri',fontSize:20,fill:ink}
 const positive=[[1494,747,2224,4782],[321,160,571,150]]
 const totals=i=>[0,1,5,7].map(k=>n(data[k][i*2]))
 s.charts.add('bar',{position:{left:50,top:195,width:740,height:363},categories,
 series:positive.map((counts,i)=>({name:r.labels[i],categories,values:counts.map((v,j)=>Math.round(1000*v/totals(i)[j])/1000),fill:i?teal:'#8197A5',valuesFormatCode:'0.0%'})),
 hasLegend:true,legend:{position:'bottom',textStyle:ts},barOptions:{direction:'column',grouping:'clustered',gapWidth:50},
 dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.0%',numberFormatSourceLinked:false,textStyle:{...ts,fontSize:18,bold:true}},
 xAxis:{textStyle:ts},yAxis:{min:0,max:1.2,majorUnit:0.2,numberFormatCode:'0%',textStyle:{...ts,fontSize:16}}})
 text('Target',r.side,825,197,406,48,24,true,teal)
 categories.forEach((name,i)=>{
  text('Name '+i,name,825,254+i*46,180,43,23,true)
  text('Fraction '+i,positive[1][i]+' / '+totals(1)[i].toLocaleString(lang),1045,254+i*46,175,43,24)
 })
 text('Scope',r.chartFoot,825,449,395,115,20)
 text('Interpretation',r.conclusion,56,570,1164,111,26,true,teal)
 page(2)
 const {line,box}=draw(s)
 line(...r.steps.map((v,i)=>box(v,56+i*406,185,356,64,['start','accent','end'][i],24)))
 text('Example 1',r.caption1,56,266,1168,45,24,true)
 table(r.manifest,317,43,[290,240,330,308])
 text('Example 2',r.caption2,56,421,1168,44,24,true)
 table(r.box,473,43,[180,237,237,257,257])
 text('Group check',r.audit,56,580,1168,107,24,true,teal)
}


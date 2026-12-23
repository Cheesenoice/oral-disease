const ink='#112F3A',teal='#006D62',mint='#96E2CD',gray='#395461';
export function draw(s){
 const dark=false;
 const palette={start:[ink,'#FFFFFF'],mid:['#E9F4F1',ink],end:[teal,'#FFFFFF'],accent:['#C6EEE1',ink],other:['#E9EEF3',ink],warn:['#FBE9DE','#833A25'],night:['#224957','#FFFFFF']};
 function box(text,left,top,width,height,style='mid',size=25.333){
  const [fill,color]=palette[style];
  const b=s.shapes.add({geometry:'rect',name:text.split('\n')[0],position:{left,top,width,height},fill,line:{fill:'none',style:'solid',width:0}});
  b.text=text;
  b.text.style={typeface:'Calibri',fontSize:Math.round(size*1.5)/1.5,color,bold:true,alignment:'center',verticalAlignment:'middle',autoFit:'none',wrap:'square',insets:{left:8,right:8,top:4,bottom:4}};
  return b;
 }
 function arrow(a,b,fromSide='right',toSide='left',kind='straight'){
  return s.shapes.connect(a,b,{kind,fromSide,toSide,line:{style:'solid',width:3.6,fill:dark?mint:teal},tail:{type:'triangle',width:'med',length:'med'}});
 }
 const line=(...items)=>items.slice(1).forEach((item,i)=>arrow(items[i],item))
 return {box,line,arrow}
}

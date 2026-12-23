// Slide IDs refer to the original build order, before team.prepare().
const ref=k=>'final_thesis_report/vie/figures/flowcharts/'+k+'.png';
const report='final_thesis_report/vie/report_vi_technical.md';
const ink='#112F3A',teal='#006D62',mint='#96E2CD',gray='#395461';
export const pages=[
 ['Từ ảnh có nhãn đến mô hình trên điện thoại','research',
 'Hai nhánh nghiên cứu trả lời hai câu hỏi khác nhau. Chỉ nhánh định vị chạy trong ứng dụng.',
 'Nhóm dùng AP để đánh giá vị trí khung và macro-F1 để đánh giá ba mức biểu hiện nướu.',
 'Bắt đầu từ ảnh và nhãn công khai. Nhánh trên tìm vùng trên toàn ảnh và cho ra năm tệp ONNX. Nhánh dưới đã biết trước vị trí nhờ khung tham chiếu. Nhóm dùng nó để nghiên cứu phân loại, không dùng để phân độ trong ứng dụng. Xem trang 8 và 46 để đối chiếu hai nhiệm vụ và các trọng số.'],
 ['Chia tập trước khi cắt ảnh để tránh trùng dữ liệu','data_split',
 'Một ảnh có thể tạo ra nhiều vùng huấn luyện. Mỗi vùng phải ở cùng tập với ảnh nguồn.',
 'Nhóm giữ riêng tập kiểm thử. Việc nhóm ảnh cùng cảnh chưa chứng minh các tập độc lập theo bệnh nhân.',
 'Nhóm kiểm tra tệp lỗi, khung nằm ngoài ảnh và lớp nhãn không hợp lệ. Ảnh trùng hệt được phát hiện bằng mã băm, ảnh gần trùng cần đối chiếu thêm. Chỉ lấy vùng từ train và validation cho thí nghiệm nướu. Một số bộ ngoài có cách chia riêng. Xem trang 18 về ảnh cao răng trùng cảnh và trang 27 về số lượng.'],
 ['Hai góc nhìn của cùng một vùng nướu','roi_fusion',
 'Trong thí nghiệm M2, hai ảnh 224 × 224 đi qua cùng một ResNet18 và tạo hai vectơ riêng.',
 'M2 đạt 53,99% macro-F1, thấp hơn mức 55,76% của ResNet18 chỉ dùng ảnh cận.',
 'Nhóm giữ nguyên nhãn và tập của ảnh gốc. Nhánh cận giữ hình ảnh tại vùng đánh dấu, nhánh rộng thêm thông tin xung quanh. Hai vectơ 512 chiều được nối để tính cổng g qua MLP và sigmoid. Mỗi chiều có giá trị g riêng. Đặc trưng hợp nhất bằng g nhân đặc trưng cận cộng với (1 − g) nhân đặc trưng ngữ cảnh. Có khác biệt về tăng cường ảnh và dừng sớm nên đây là so sánh thăm dò.'],
 ['Một vòng huấn luyện bộ phân loại nướu','training_step',
 'Trọng số thay đổi theo từng lô ảnh huấn luyện. Cuối mỗi vòng, nhóm đánh giá trên cùng tập ảnh cố định.',
 'Ở thí nghiệm 09.2 R2, mô hình đạt macro-F1 cao nhất tại vòng 5 trong tổng số 13 vòng.',
 'Bắt đầu từ hàng trên bên trái. Sau khi tính mất mát, nhóm lan truyền ngược để cập nhật trọng số rồi lặp lại với lô kế tiếp. Khi xử lý hết tập huấn luyện, nhóm chỉ dự đoán trên tập đánh giá. Cách chọn trọng số theo macro-F1 hạn chế việc lớp phổ biến chi phối lựa chọn. Xem đường học ở trang 38.'],
 ['Vì sao hai nhãn chỉnh nha có cách chọn khác nhau?','alignment',
 'Nhóm giữ cố định tập đánh giá của từng nhãn khi so sánh các phương án huấn luyện.',
 'Với khe thưa, nhóm chấp nhận giảm tối đa 1,50 điểm recall. Phương án thêm ảnh cắt giảm 1,86 điểm.',
 'Đọc hai hàng độc lập. Chen chúc dùng ảnh bổ sung ở tập huấn luyện. Khe thưa so sánh mô hình kết hợp với chính mô hình đó khi thêm ảnh cắt. Dù AP50 tăng lên 62,29%, mức giảm recall vượt giới hạn đặt trước. Đây là lựa chọn nghiên cứu. Bản chen chúc trong ứng dụng dùng biến thể đa tỉ lệ, xem trang 46.'],
 ['Từ trọng số huấn luyện đến bản Android','export',
 'Nhóm kiểm tra tệp FP32 trước khi dùng nó làm mốc đối chiếu cho bản INT8.',
 'Bản Android dùng FP32. Nhóm cần đo lại độ trễ và độ chính xác của INT8 trên điện thoại thật.',
 'Khi xuất mô hình, nhóm ghi mã băm riêng cho từng tệp và đối chiếu kết quả với mô hình nguồn. Bản INT8 chỉ dùng ảnh huấn luyện để hiệu chuẩn. Thời gian đo trên CPU máy phát triển không thay thế phép đo thiết bị. Mở trang 41 để xem đối chiếu, trang 48–49 để xem phép đo và trang 51 để trình bày kế hoạch tiếp theo.']
].map(([title,key,lead,end,notes])=>({title,key,lead,end,notes,source:report+'\n'+ref(key)}));
export const guide='## Sơ đồ dùng khi trả lời hội đồng\n\n'+pages.map((p,i)=>'- Trang '+(54+i)+'. '+p.title+' ('+['Tài','Việt Anh','Tài','Tài','Trí','Việt Anh'][i]+')').join('\n')+'\n\n';
export function setup(t,sources){
 for(const [id,key] of [[2,'android'],[4,'data_split'],[6,'research'],[14,'alignment'],[21,'android'],[24,'clinic'],[46,'android']]){
  (sources[id]??=[]).push(ref(key));
  if(id!==46)t[id-1].body.splice(0,6);
 }
 t[1].body[0]='Một ảnh có thể có nhiều khung. Không có khung vẫn chưa đủ để loại trừ bệnh.';
 t[5].body[0]='Mỗi mô hình tự tìm vùng trên toàn ảnh. Nhóm dùng nhãn gốc để kiểm tra độ khớp của khung.';
 t[45].body[1]='Các mô hình chạy tuần tự. Mỗi phép toán có thể dùng hai luồng CPU. Đổi mô hình cần thêm thời gian nạp lại.';
 t[25].rows.push('54–59|Sơ đồ quy trình|Từ chia dữ liệu tới chọn mô hình và xuất ONNX, nhóm làm gì?');
 for(const p of pages)t.push({title:p.title,notes:p.notes,body:[],rows:[]});
 sources[56]=[ref('roi_inputs')];
 sources[59]=['clinic-system/android-app/models/quantization/receipt.json'];
}
export function draw(id,s,txt){
 const dark=id===14;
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
 const down=(a,b)=>arrow(a,b,'bottom','top'),left=(a,b)=>arrow(a,b,'left','right');
 const elbow=(a,b)=>arrow(a,b,'right','left','elbow');
 const line=(...bs)=>bs.slice(1).forEach((b,i)=>arrow(bs[i],b));
 const vertical=(...bs)=>bs.slice(1).forEach((b,i)=>down(bs[i],b));
 const text=(v,x,y,w,h,z=25,bold=false,c=gray,align='left')=>txt(v,x,y,w,h,z,bold,c,align,true);
 if(id>=60)return {box,arrow,line,down,left,vertical,text,elbow};
 if(id>=54){
  const p=pages[id-54];
  text(p.lead,56,104,1168,60);
  text(p.end,56,612,1168,80,25.333,true,teal);
 }
 if(id===2){
  const a=box('Chụp ảnh hoặc chọn ảnh có sẵn',455,130,680,76,'start',28);
  const b=box('Sức khỏe răng miệng',395,260,365,70,'accent'),c=box('Thẩm mỹ răng',830,260,365,70,'accent');
  const d=box('Sâu răng, cao răng\nvà vùng nướu',395,366,365,87),e=box('Răng chen chúc\nvà khe thưa',830,366,365,87);
  const f=box('Xem các vùng đánh dấu và lưu ảnh trên máy',455,509,680,75,'end');
  for(const [u,v] of [[a,b],[a,c],[d,f],[e,f]])arrow(u,v,'bottom','top','elbow');
  down(b,d);down(c,e);
 }
 if(id===24){
  vertical(...['Bệnh nhân chọn ảnh và đồng ý gửi ca','Nha sĩ xem khung và phản hồi','Nếu cần khám, lễ tân đề xuất lịch','Bệnh nhân xác nhận hoặc từ chối lịch'].map((v,i)=>box(v,576,119+i*129,643,84,['start','mid','mid','end'][i],26)));
 }
 if(id===6){
  text('Cùng một ảnh, từ trái sang phải là nhãn gốc và dự đoán của hai mô hình.',55,102,1168,44,24,false,gray);
  line(box('Trích xuất đặc trưng\nĐường biên và kết cấu',55,482,340,110,'start'),box('Kết hợp đặc trưng\nChi tiết và ngữ cảnh',468,482,340,110,'mid'),box('Dự đoán từng vùng\nTọa độ khung và điểm số',881,482,343,110,'end'));
 }
 if(id===21){
  vertical(...['Chụp và giữ nguyên chiều ảnh xem trước','Giữ tỉ lệ, thêm đệm và chia giá trị RGB cho 255','Chạy 2 hoặc 3 mô hình ONNX theo chế độ','Trừ phần đệm và đưa khung về tọa độ ảnh gốc','Vẽ khung và lưu kết quả trên điện thoại'].map((v,i)=>box(v,416,117+i*115,784,75,['start','mid','accent','mid','end'][i],26)));
 }
 if(id===14){
  text('Nhóm chỉ thay thành phần tính sai số vị trí khung khi huấn luyện YOLO26s.',56,111,1168,64,29,false,'#FFFFFF');
  const a=box('Cùng trọng số đầu,\ndữ liệu, hạt giống\nvà lịch học',55,266,285,160,'night',26);
  const b=box('Đối chứng\nMất mát CIoU',430,196,415,118,'other',28),c=box('Thử nghiệm\n50% CIoU + 50% NWD',430,378,415,118,'accent',28);
  const d=box('So sánh AP50\nvà recall trên\ncùng 477 ảnh',935,266,285,160,'night',26);
  elbow(a,b);elbow(a,c);elbow(b,d);elbow(c,d);
  text('Nhóm tính hệ số chuẩn hóa NWD là 17,79 pixel từ 8.223 khung huấn luyện.',56,520,1168,62,27,true,mint,'center');
 }
 if(id===4){
  vertical(...['Ghép ảnh với nhãn và kiểm tra tọa độ','So mã băm, rà các cặp ảnh gần trùng','Gom các ảnh cùng cảnh vào một nhóm','Giữ mỗi nhóm trong một tập duy nhất'].map((v,i)=>box(v,590,116+i*128,630,84,['start','mid','mid','end'][i],26)));
 }
 if(id===46){
  text('Ứng dụng chỉ giữ một phiên ONNX khi chuyển từ sâu răng sang cao răng',56,427,1168,54,26,true,teal);
  line(box('Chạy mô hình sâu răng',56,495,321,85,'start',24),box('Đóng phiên sâu răng',448,495,321,85,'mid',24),box('Nạp và chạy mô hình cao răng',840,495,384,85,'end',24));
 }

 if(id===54){
  const a=box('Kiểm tra ảnh,\nnhãn và cách\nchia tập',55,288,232,144,'start',26);
  for(const [y,one,two,three,style] of [[202,'Toàn ảnh','YOLO tìm vị trí\nvà chấm điểm','Đo AP, chọn mô hình\nđể xuất ONNX','end'],[396,'Vùng nướu\nđã biết vị trí','Phân loại ba mức\nbiểu hiện','Đo macro-F1,\nphân tích lỗi theo lớp','other']]){
   const b=box(one,375,y,198,128,'accent');
   elbow(a,b);line(b,box(two,635,y,238,128),box(three,935,y,290,128,style,24));
  }
 }
 if(id===55){
  const a=box('Kiểm tra ảnh và nhãn',56,204,322,98,'start');
  const b=box('Gom ảnh hợp lệ\ncùng cảnh chụp',478,204,322,98);
  const c=box('Khóa tập theo nhóm',900,204,322,98,'end');
  line(a,b,c);down(a,box('Cách ly ảnh lỗi\nvà ghi lý do',56,357,322,96,'warn'));
  const d=box('Huấn luyện\nHọc trọng số',478,477,219,100,'accent',24);
  const e=box('Đánh giá\nChọn mô hình',742,477,219,100,'accent',24);
  const f=box('Kiểm thử\nGiữ riêng',1006,477,219,100,'other',24);
  for(const out of [d,e,f])arrow(c,out,'bottom','top','elbow');
 }
 if(id===56){
  const a=box('Khung nướu\nđã gán nhãn',56,307,216,126,'start');
  const f=box('Cổng học cách\ntrộn hai vectơ',968,252,256,103,'accent');
  for(const [y,nm] of [[203,'Ảnh cận\ntheo khung gốc'],[423,'Ảnh ngữ cảnh\nmở rộng 1,5 lần']]){
   const b=box(nm,353,y,225,114),c=box('ResNet18\n512 đặc trưng',639,y,232,114,'other');
   elbow(a,b);arrow(b,c);elbow(c,f);
  }
  down(f,box('Phân loại ba mức\nbiểu hiện nướu',968,434,256,104,'end',24));
 }
 if(id===57||id===59){
  const seq=id===57?['1. Lấy một lô ảnh\nvà tăng cường dữ liệu','2. Dự đoán điểm\ncho ba lớp','3. Tính mất mát\nso với nhãn gốc','4. Lan truyền ngược\nvà cập nhật trọng số','5. Cuối vòng, đánh giá\ntrên tập cố định','6. Giữ trọng số có\nmacro-F1 cao nhất']:['1. Chọn trọng số\nvà lưu mã SHA-256','2. Xuất ONNX FP32\nvà đối chiếu đầu ra','3. Tạo bản INT8 từ FP32\nvới ảnh huấn luyện','4. So dung lượng, thời gian\nvà số khung dự đoán','5. Đóng gói năm tệp\nFP32 vào ứng dụng','6. Tắt mạng trên giả lập,\nkiểm tra khung và lịch sử'];
  const b=seq.map((v,i)=>box(v,56+[0,1,2,2,1,0][i]*413,i<3?197:435,341,126,['start','mid','mid','mid','accent','end'][i],25.333));
  line(b[0],b[1],b[2]);down(b[2],b[3]);left(b[3],b[4]);left(b[4],b[5]);
  text(id===57?'Lặp lại bước 1–4 cho từng lô ảnh trong cùng một vòng huấn luyện.':'Nhóm đo thời gian trên CPU máy phát triển.',56,337,756,80,24,true,teal,'center');
 }
 if(id===58){
  for(const [y,one,two,three] of [[202,'Chen chúc\n1.357 ảnh GigiKita','Thêm 267 ảnh FIPDZ\nchỉ vào tập huấn luyện','Chọn bản thêm FIPDZ\nAP50 đạt 69,76%'],[408,'Khe thưa\n477 ảnh đánh giá','Thêm 536 ảnh cắt\nAP50 lên 62,29%\nnhưng recall giảm','Giữ bản CIoU và NWD\nkhông thêm ảnh cắt\nAP50 đạt 60,68%']]){
   line(box(one,56,y,300,143,'start'),box(two,426,y,359,143,y===202?'mid':'warn'),box(three,855,y,369,143,'end'));
  }
 }
}




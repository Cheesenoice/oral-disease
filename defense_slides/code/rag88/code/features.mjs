const tech='final_thesis_report/vie/report_vi_technical.md',align='docs/reports/alignment/BAO_CAO_KY_THUAT_CHEN_CHUC_KHE_THUA.md',scores='docs/FINAL_METRIC_SELECTION_2026-11-24.md';
const car='progress_report_02/figure/06_caries_demo.png',calc='docs/reports/calculus_grouped/dual_validation_box_examples.jpg',gum='report/figure/technical_02_context.png',crowd='final_thesis_report/figure/16_crowded_teeth_fipdz_v1_train_overlay.jpg',gap='paper/figures/paired_examples.png';
const labels=[
 ['Sâu răng','Caries','YOLO26n','Vùng nâu đen, kết cấu bề mặt và độ tương phản với men răng','Màu sắc, kết cấu và độ tương phản'],
 ['Cao răng','Calculus','YOLO26s','Mảng vàng hoặc nâu, hình dạng mảng và vị trí gần viền nướu','Bề mặt và vị trí mảng bám'],
 ['Vùng nướu','Gingiva','YOLOv8n','Sắc đỏ, thay đổi màu mô mềm, hình dạng và đường viền nướu','Màu và đường viền mô mềm'],
 ['Răng chen chúc','Crowding','YOLO26s','Răng chồng lấn, góc nghiêng và cách sắp xếp các răng lân cận','Quan hệ không gian giữa các răng'],
 ['Khe thưa','Spacing','YOLO26s với CIoU–NWD','Khoảng tối, hình dạng khe và khoảng cách giữa hai bờ răng','Hai đường biên và chiều rộng khe']
];
const p=[];
function add(title,lead,last,notes,rows=[],source=tech){p.push({title,lead,last,notes,rows,source,body:[]})}
add('Đặc trưng thị giác là gì?','Đặc trưng là thông tin rút ra từ ảnh, chẳng hạn độ tương phản giữa hai vùng hoặc hướng của một cạnh.',
'Đây là các dấu hiệu có thể hữu ích. Nhóm chưa đo mức đóng góp của từng dấu hiệu vào dự đoán.',
'Hãy nhìn một vùng tối. Nếu nó nằm trên mặt răng, ta có thể muốn kiểm tra sâu răng. Nếu nó nằm giữa hai bờ răng, ta có thể chú ý tới khe thưa. Màu sắc giống nhau nhưng vị trí khác nhau. Với nướu, bài toán chỉ đánh dấu vùng cần xem xét, không kết luận mức viêm.',
['Nhãn|Tên tiếng Anh|Dấu hiệu cần quan sát',...labels.map(([a,b,,d])=>a+'|'+b+'|'+d)]);
add('Chỉ tìm điểm ảnh tối có đủ để phát hiện sâu răng?','Ví dụ xử lý ảnh truyền thống với ảnh xám 8 bit. Giá trị 0 là đen và 255 là trắng.',
'Cả vết tối và bóng đổ đều qua ngưỡng. Cần thêm thông tin về vị trí và bề mặt để phân biệt.',
'Đây là ví dụ số tự đặt để giải thích phép đặt ngưỡng, không phải giá trị lấy mẫu từ ảnh bên trái hay kết quả của một baseline đã huấn luyện. Người thiết kế có thể thêm quy tắc về hình dạng và vị trí. Nhóm chọn để YOLO học cách kết hợp các tín hiệu từ ảnh có khung tham chiếu.',
['Ví dụ giả định|Mức xám|Dưới 60?','Vết tối trên răng|42|Có','Bóng giữa hai răng|38|Có','Men răng sáng|185|Không'],car+' (ảnh tham chiếu). Các số minh họa do nhóm đặt.');
add('YOLO học từ ảnh và khung tham chiếu ra sao?','Trong huấn luyện, ảnh RGB đi qua mạng. Khung tham chiếu cung cấp mục tiêu để tính sai số.',
'Khi dự đoán trên điện thoại, mô hình chỉ cần ảnh. Trọng số giữ nguyên trong suốt lượt chạy.',
'Đọc từ trái sang phải ở hàng trên, rồi theo mũi tên xuống hàng dưới. Backbone trích xuất đặc trưng. Neck kết hợp nhiều tỉ lệ. Head dự đoán khung và điểm lớp. Hàm mất mát so dự đoán với nhãn sau khi ghép mẫu. Lan truyền ngược tính gradient, bộ tối ưu dùng gradient để điều chỉnh trọng số cho lô kế tiếp.');
add('Các tầng YOLO giữ lại thông tin gì?','Một bản đồ đặc trưng ghi mức phản ứng của một kênh theo từng vị trí trong ảnh.',
'Đây là cách diễn giải các tầng mạng. Nhóm chưa trích bản đồ kích hoạt thực tế cho ảnh này.',
'Khi kích thước không gian giảm, mỗi vị trí ở tầng sâu có thể nhận thông tin từ vùng ảnh rộng hơn. Neck ghép tín hiệu giàu chi tiết và ngữ cảnh từ nhiều tầng. Head dự đoán khung và điểm. Các ví dụ là cách hình dung, chưa xác định kênh cụ thể nào mã hóa màu hay khe.');
add('Từ YOLO tiền huấn luyện đến mô hình nha khoa','Ví dụ từ thí nghiệm nền YOLO11m cho nhãn chen chúc. Nhóm bắt đầu bằng trọng số đã học trên COCO.',
'Tiền huấn luyện tạo điểm khởi đầu. Fine-tuning điều chỉnh trọng số theo ảnh và nhãn nha khoa.',
'COCO cung cấp một bài toán phát hiện vật thể tổng quát. Khi chuyển sang ảnh nha khoa, nhóm dùng lại các trọng số tương thích và tiếp tục huấn luyện theo nhãn đích. YOLO11m là ví dụ nền. Bảng sau trình bày cấu hình nghiên cứu đã chọn, không giả định cả năm phiên cuối đều bắt đầu trực tiếp từ cùng một tệp COCO.',[],align);
add('Năm mô hình có học đặc trưng riêng không?','Có. Mỗi bộ phát hiện có trọng số riêng. Các mô hình vẫn có thể cùng học cạnh, màu và kết cấu.',
'CIoU–NWD thay đổi cách phạt sai lệch khung lúc huấn luyện. Kiến trúc phát hiện khe thưa vẫn là YOLO26s.',
'Cùng kiến trúc không có nghĩa là cùng trọng số. Hai bản YOLO26s nhận cùng ảnh vẫn có thể sinh ra bản đồ đặc trưng khác nhau. Muốn xác định một mô hình phụ thuộc vào màu sắc đến đâu, cần so sánh có kiểm soát. Đây là bảng nghiên cứu. Xem trang 46 về khác biệt của bản Android.',
['Nhãn|Cấu hình nghiên cứu|Thông tin có thể hữu ích',...labels.map(([a,,b,,c])=>a+'|'+b+'|'+c)],scores);
const cases=[
 ['Sâu răng và bóng đổ có thể cùng tạo vùng tối','YOLO26n',car,[.006,.08,.31,.88],'Khung xanh là nhãn tham chiếu của ảnh sâu răng.',
 'So vùng tối trong khung với các rãnh răng bên cạnh. Đường biên và kết cấu quanh vết tối có thể giúp phân biệt.',
 'Nhóm làm mờ cùng 327 ảnh rồi chạy lại mô hình. Ở ngưỡng điểm 0,25, số vùng khớp giảm từ 906 xuống 845.',
 'Khi làm mờ ảnh, số vùng khớp giảm 61. Thí nghiệm này chưa tách riêng ảnh hưởng của màu đen.',
 'AP50 giảm từ 94,12% xuống 93,74%. Số khớp tính ở IoU từ 0,50 và điểm từ 0,25. Hai phép đo trả lời hai câu hỏi khác nhau. Xem trang 19.'],
 ['Cao răng và vai trò của góc chụp','YOLO26s',calc,[.508,.037,.158,.286],'Ảnh toàn khung có chú thích ở vùng cổ răng.',
 'Quan sát các mảng sáng màu hoặc ngả vàng gần viền nướu. Khi vùng này nhỏ, ảnh có thể mất chi tiết bề mặt.',
 'Nhóm dùng cùng trọng số Extra-COCO để đánh giá 127 ảnh cận và 26 ảnh toàn khung. AP50 lần lượt là 81,11% và 52,26%.',
 'Hai tập ảnh khác nhau. Chưa thể quy toàn bộ chênh lệch AP50 cho độ phóng đại.',
 'Điểm cao trên ảnh cận không đại diện cho ảnh toàn miệng. Muốn đo tác động của góc chụp cần so cùng vùng, cùng người ở hai khoảng cách. Xem trang 20.'],
 ['Vùng nướu cần bao nhiêu ngữ cảnh?','YOLOv8n',gum,[.006,.19,.33,.69],'Khung trong là vùng cận. Khung ngoài lấy thêm ngữ cảnh.',
 'Màu mô mềm và đường viền sát răng có thể hữu ích. Ảnh cận giữ chi tiết, ảnh rộng cho thấy vị trí tương đối.',
 'Trong nhánh phân loại riêng, nhóm dùng ResNet18 cho hai ảnh, rồi học trọng số để trộn hai vectơ 512 chiều.',
 'Mô hình kết hợp đạt 53,99% macro-F1. ResNet18 chỉ dùng ảnh cận đạt 55,76%.',
 'YOLOv8n định vị vùng. Phần hợp nhất đặc trưng thuộc notebook 07.1 M2, dùng vùng đã biết vị trí. Xem trang 56 về cổng học được. Nhóm chưa đưa bộ phân loại ba mức vào ứng dụng.'],
 ['Chen chúc thể hiện ở cả cụm răng','YOLO26s',crowd,[.351,.218,.313,.099],'Khung tham chiếu bao quanh một cụm răng trong FIPDZ.',
 'So hướng trục và phần chồng lấn của các răng liền kề. Cắt riêng một răng có thể làm mất mối quan hệ này.',
 'Nhóm thêm 267 ảnh FIPDZ vào tập huấn luyện và giữ nguyên 1.357 ảnh đánh giá GigiKita. AP50 tăng 1,01 điểm lên 69,76%.',
 'Precision giảm 2,58 điểm. AP50 cao hơn vẫn có thể đi kèm nhiều cảnh báo nhầm hơn ở ngưỡng đã chọn.',
 'Thay đổi nằm ở dữ liệu huấn luyện. Nhóm không viết công thức đo góc nghiêng của răng và chưa xác định chính xác đặc trưng nào gây ra mức tăng. Xem trang 11 và 46.'],
 ['Khe thưa nhạy với sai lệch vài pixel','YOLO26s',gap,[.02,.082,.29,.27],'Hai bờ răng giới hạn khe hẹp trong khung xanh.',
 'Khe tối có thể giống bóng đổ. Cần xét hai bờ răng. Với khung rộng 8 pixel, lệch ngang 4 pixel làm IoU còn 0,33.',
 'Nhóm kết hợp 50% mất mát CIoU và 50% mất mát NWD để xét thêm khoảng cách giữa tâm và kích thước hai khung.',
 'Trên 477 ảnh, AP50 tăng từ 57,09% lên 60,68%. Nhóm chỉ thay thành phần mất mát khi huấn luyện.',
 'Ví dụ 8 pixel ở trang 12 giả định cùng chiều cao, không lệch dọc. Hệ số chuẩn hóa NWD là 17,79 pixel, tính từ dữ liệu huấn luyện. Hai phiên có số vòng khác nhau. Xem trang 15 để so cùng 36 vòng.']
];
for(const [title,model,file,crop,cap,look,method,last,notes] of cases)add(title,model,last,look+' '+method+' '+notes,[],tech+'\n'+scores);
export const guide='## Chuyên đề đặc trưng thị giác\n\nSau trang 5, nhập 60 rồi nhấn Enter để mở chuyên đề. Sau trang 70, nhập 6 để quay lại bài chính. Nếu chỉ có 15 phút, dùng các trang này khi phản biện.\n\n'+p.map((r,i)=>'- '+(60+i)+'. '+r.title).join('\n')+'\n\n';
export function setup(t){
 t[25].rows.push('60–70|Đặc trưng thị giác|YOLO học gì từ ảnh? Nhóm đã kiểm tra điều gì ở từng nhãn?');
 t.push(...p);
}

export async function build({page,table,img,helpers}){
 for(const [i,r] of p.entries()){
  page('','',r.source);
  const {text,box,line,left,down,arrow,vertical}=helpers();
  const teal='#006D62',ink='#112F3A';
  const head=(str,x,y,w)=>text(str,x,y,w,45,28,true,teal);
  const tab=(widths,opts)=>table(Array(r.rows.length).fill(''),widths,opts);
  if(i<6)text(r.lead,56,109,1168,60,24);
  text(r.last,56,609,1168,87,25.33,true,teal);
  if(i===0||i===5)tab(i?[242,387,541]:[238,194,738],{y:184,h:68,sz:24});
  if(i===1){
   await img(car,56,193,451,334,'Vùng sâu răng tham chiếu',[.006,.08,.31,.88]);
   text('Khung xanh là nhãn gốc.',56,535,451,52,23,true,teal,'center');
   tab([278,155,159],{x:626,y:198,h:75,sz:24});
   text('Quy tắc minh họa chọn mọi điểm ảnh có mức xám dưới 60.',626,508,588,82,24,true,ink);
  }
  if(i===2){
   const b=['Ảnh RGB\ncủa một lô','Backbone\nTrích đặc trưng','Neck\nGhép nhiều tỉ lệ','Head\nDự đoán khung\nvà điểm lớp','Tính mất mát\nso với nhãn','Lan truyền ngược\nTính gradient','Bộ tối ưu\nCập nhật trọng số','Lặp lại với\nlô tiếp theo'].map((v,k)=>box(v,56+[0,1,2,3,3,2,1,0][k]*305,k<4?195:447,252,126,['start','mid','mid','accent','accent','mid','mid','end'][k],24));
   line(...b.slice(0,4));down(b[3],b[4]);left(b[4],b[5]);left(b[5],b[6]);left(b[6],b[7]);
   const gt=box('Khung và lớp tham chiếu',420,350,294,67,'other',21.33);
   arrow(gt,b[4],'right','top','elbow2');
  }
  if(i===3){
   await img(car,55,210,452,330,'Ảnh minh họa có nhãn tham chiếu',[.006,.08,.31,.88]);
   vertical(...['Tầng đầu của Backbone\nCạnh, màu và độ tương phản','Tầng giữa của Backbone\nKết cấu và đường viền cục bộ','Tầng sâu của Backbone\nHình dạng và quan hệ giữa các vùng','Neck và Head\nKết hợp các tỉ lệ để định vị vùng'].map((v,j)=>box(v,567,176+110*j,657,84,['start','mid','accent','end'][j],24)));
  }
  if(i===4){
   line(...['Tiền huấn luyện\ntrên COCO','Fine-tuning với ảnh\nvà khung nha khoa','Mô hình chuyên biệt\ncho răng chen chúc'].map((v,j)=>box(v,56+j*412,213,342,122,['start','mid','end'][j],27)));
   ['Mạng đã học cách biểu diễn nhiều mẫu thị giác qua bài toán phát hiện vật thể.','Nhóm dùng sai số dự đoán trên ảnh răng để điều chỉnh trọng số.','Nhóm đánh giá khả năng định vị cụm răng trên những ảnh giữ riêng.'].forEach((v,j)=>text(v,56+j*412,355,342,179,25,false,ink,'center'));
  }
  if(i>=6){
   const [,model,file,crop,cap,look,method]=cases[i-6];
   await img(file,55,130,507,385,cap,crop);
   text(cap,55,525,507,80,22.67,false,ink,'center');
   head('Dấu hiệu có thể hữu ích',615,127,604);
   text(look,615,177,606,145,25.33,false,ink);
   head('Thí nghiệm của nhóm',615,338,606);
   text(method,615,385,606,165,25.33,false,ink);
   text('Bộ phát hiện nghiên cứu dùng '+model+'.',615,551,606,47,22.67,true,teal);
  }
 }
}


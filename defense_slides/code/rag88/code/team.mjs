// Original slide numbers are stable identifiers in vie.txt. The appendix keeps its numbering.
const tai='Đinh Trí Tài', tri='Huỳnh Hữu Trí', anh='Nguyễn Việt Anh';
export const talks=[
 {who:tai,topic:'Bài toán, phòng khám và mô hình nướu',ids:[1,2,24,3,5,6,7,9,10],seconds:[25,25,30,35,30,30,40,40,45]},
 {who:tri,topic:'Camera, răng chen chúc và khe thưa',ids:[21,12,13,14,15,16,17,18],seconds:[35,30,30,45,40,40,35,45]},
 {who:anh,topic:'Sâu răng, cao răng và triển khai Android',ids:[4,8,11,19,20,22,23,25],seconds:[30,40,40,30,35,40,50,35]}
];
const qa=[tai,tai,tai,anh,tai,tai,tai,anh,tai,anh,tri,tri,tai,tri,tri,anh,tai,tri,tri,tri];
const script={
 1:'Kính thưa quý thầy cô, em là Đinh Trí Tài, đại diện nhóm E11. Khi gửi một bức ảnh răng cho nha sĩ, người dùng thường khó mô tả chính xác vùng mình lo ngại. Nhóm em xây dựng DentalSelfie để đánh dấu vùng đó ngay trên điện thoại và giúp người dùng trao đổi với nha sĩ.',
 2:'Trên màn hình đầu tiên, người dùng chỉ cần chọn sức khỏe răng miệng hoặc thẩm mỹ răng. Ứng dụng tự chạy ba mô hình cho sức khỏe hoặc hai mô hình cho thẩm mỹ. Một ảnh có thể xuất hiện nhiều khung. Nếu không có khung, ứng dụng cũng chưa thể kết luận răng miệng khỏe mạnh.',
 24:'Sau khi xem kết quả, bệnh nhân có thể chọn ảnh và xác nhận chia sẻ. Nha sĩ xem vùng được đánh dấu, có thể yêu cầu chụp lại hoặc đề nghị đến khám. Lễ tân đề xuất lịch để bệnh nhân xác nhận. Hai màn hình này chạy trên cùng thiết bị. Nhóm còn xây dựng bản thử nghiệm qua mạng nội bộ với API, cơ sở dữ liệu SQLite và cổng phòng khám.',
 3:'Vì sao phải tách mô hình? Giả sử một ảnh có cả sâu răng và cao răng, nhưng người gán nhãn chỉ đánh dấu sâu răng. Nếu coi phần cao răng chưa gán nhãn là mẫu âm, mạng sẽ nhận tín hiệu sai. Nhóm huấn luyện riêng theo từng nguồn để giữ đúng ý nghĩa nhãn. Chi phí là phải chạy nhiều lượt suy luận. Muốn so sánh với mô hình chung, nhóm cần ảnh được rà đủ năm nhãn.',
 5:'Ở bên trái, khung xanh là vị trí đã được chú thích. Nhóm dùng hai cách xử lý. Với bộ phát hiện, nhóm giữ toàn ảnh và biến đổi tọa độ khung theo đúng tỉ lệ ảnh. Với bộ phân loại, nhóm cắt vùng quan tâm, gọi tắt là ROI, rồi đưa về 224 nhân 224 pixel. Hai bài toán khác nhau ngay từ thông tin đầu vào.',
 6:'Nhóm chạy các mô hình YOLO trước để có mốc đối chiếu. Phần trích xuất đặc trưng học đường biên và kết cấu. Phần kết hợp đặc trưng ghép chi tiết với ngữ cảnh. Đầu dự đoán trả tọa độ và điểm từng vùng. Trên màn hình, cùng một vị trí có thể nhận hai khung hơi khác nhau. Vậy khung nào được tính là đúng?',
 7:'Nhóm dùng IoU, tức diện tích giao chia diện tích hợp của hai khung. Nếu đạt 0,50 thì khung đủ điều kiện ghép ở AP50. Precision cho biết trong các khung dự đoán có bao nhiêu khung đúng. Recall cho biết trong các vùng đã gán nhãn, mô hình tìm được bao nhiêu. AP50 tổng hợp theo nhiều ngưỡng điểm. AP50–95 còn xét thêm các mức khớp chặt hơn, đến 0,95.',
 9:'Với nướu, em tách câu hỏi vùng nào cần xem xét khỏi câu hỏi vùng đó biểu hiện ở mức nào. Bộ phát hiện đạt 95,45% AP50. Còn bộ phân loại ba mức trên vùng có sẵn chỉ đạt 57,40% macro-F1. Hai chỉ số đo hai nhiệm vụ khác nhau. Cả 160 ảnh đánh giá đều có vùng dương, nên nhóm chưa biết hệ thống sẽ báo nhầm bao nhiêu trên ảnh hoàn toàn âm tính.',
 10:'Đây là lý do nhóm không đưa phân độ vào ứng dụng. CNN do nhóm tự xây đạt 71,61% độ chính xác nhưng bỏ sót cả 49 vùng không biểu hiện. ResNet18 học từ đầu cải thiện macro-F1 hơn 7 điểm. Khởi tạo từ ImageNet chỉ tăng thêm 0,34 điểm. Khi cắt từ ảnh gốc và cân bằng lớp, nhóm đạt 57,40% macro-F1. Chỉ số này tính đều cho cả ba lớp nên phản ánh rõ hơn vấn đề ở lớp hiếm.',
 21:'Em là Huỳnh Hữu Trí. Phần em phụ trách bắt đầu từ ảnh chụp. Khi người dùng bấm chụp, ứng dụng giữ nguyên khung hình và hướng ảnh trước gương. Ảnh được thu nhỏ đúng tỉ lệ và thêm đệm trước khi chạy mô hình. Các mảng màu là tín hiệu camera giả lập. Với chế độ thẩm mỹ, nhóm cần định vị hai dạng vùng rất khác nhau, một cụm răng chen chúc và một khe rất hẹp.',
 12:'Khung xanh trong ảnh bao quanh vùng chen chúc. Nhóm giữ nguyên 1.357 ảnh đánh giá GigiKita và bổ sung 267 ảnh FIPDZ vào tập huấn luyện. AP50 tăng 1,01 điểm còn precision giảm 2,58 điểm. Có một kết quả cao hơn là 72,57%, nhưng 78 trong 147 ảnh có nguy cơ trùng với dữ liệu huấn luyện nên nhóm không dùng làm kết quả chính.',
 13:'Với khe thưa, chỉ lệch bốn pixel đã có thể làm thay đổi kết luận. Giả sử hai khung cùng chiều cao và chỉ lệch ngang. Nếu khung rộng 16 pixel, IoU bằng 12 chia 20, đạt 0,60. Nếu khung rộng 8 pixel, IoU chỉ còn 0,33. Từ ví dụ này, nhóm thử thêm một thành phần dựa trên khoảng cách.',
 14:'CIoU xét độ chồng lấp, khoảng cách tâm và tỉ lệ cạnh. Nhóm kết hợp một nửa mất mát CIoU với một nửa mất mát NWD. NWD so sánh tâm và kích thước của hai khung. Nhóm tính hệ số chuẩn hóa 17,79 pixel chỉ từ 8.223 khung huấn luyện. Hai phiên dùng cùng trọng số khởi tạo, dữ liệu, seed và lịch học, mỗi phiên chạy trên một GPU T4. Cách phối hợp này đã có tiền lệ. Nhóm kiểm chứng nó với dữ liệu khe thưa.',
 15:'Mời thầy cô nhìn vào hàng chênh lệch. Trên 477 ảnh có 215 khe thưa, AP50 tăng từ 57,09% lên 60,68%, tương đương 3,59 điểm. AP50–95 tăng 1,87 điểm, còn recall tăng 6,51 điểm ở hai bộ trọng số đã chọn. Tập con 473 ảnh cũng cho cùng chiều tăng AP50. Đây là phép kiểm tra độ nhạy trên dữ liệu có chung nguồn. Mỗi cấu hình mới chạy một lần.',
 16:'Có một yếu tố cần tách riêng. Phiên CIoU dừng ở epoch 36, phiên kết hợp chạy đến epoch 59. Tại mốc 36, đường màu cam của mô hình kết hợp vẫn cao hơn về AP50, nhưng recall lại thấp hơn 2,57 điểm. Vì vậy, lợi thế AP50 còn xuất hiện khi so cùng thời lượng học theo epoch. Riêng mức tăng recall phụ thuộc vào cách chọn trọng số và chưa thể quy hết cho hàm mất mát.',
 17:'Cột trái là nhãn gốc, giữa là CIoU và phải là mô hình kết hợp. Hàng đầu chỉ mô hình kết hợp tìm đúng. Hàng thứ hai thì CIoU gốc làm tốt hơn. Hàng cuối cả hai bỏ sót. Ba trường hợp cho thấy cách mô hình sai khác nhau ở ngưỡng điểm 0,25. Muốn biết tần suất từng lỗi, cần thống kê trên toàn bộ tập đánh giá.',
 18:'Nhóm tiếp tục bổ sung 536 ảnh cắt quanh khe thưa. AP50 tăng lên 62,29% nhưng recall giảm 1,86 điểm. Trước thí nghiệm, nhóm đã thống nhất chỉ chấp nhận giảm tối đa 1,50 điểm để hạn chế bỏ sót. Tập con cũng cho mức giảm tương tự. Do đó nhóm giữ mô hình 60,68%. Đây là quyết định dựa trên tiêu chí đã đặt trước.',
 4:'Em là Nguyễn Việt Anh. Với sâu răng và cao răng, em sẽ trình bày ba yếu tố ảnh hưởng đến cách đọc điểm, gồm ảnh trùng, ngưỡng dự đoán và góc chụp. Trong các cặp ảnh bên trái, cùng một cảnh có thể thay đổi độ sáng. Sau khi phát hiện cảnh lặp giữa hai tập, nhóm loại kết quả cao răng 78,03% và chia lại theo nhóm cảnh.',
 8:'Trên 327 ảnh sâu răng, YOLO26n đạt 94,12% AP50, cao hơn YOLOv8n 0,58 điểm. Nhưng ở ngưỡng điểm 0,25, YOLO26n bỏ sót 148 vùng so với 52 vùng của YOLOv8n. Như vậy mô hình mới báo nhầm ít hơn nhưng bỏ sót thêm 96 vùng. AP tổng hợp nhiều ngưỡng, còn người dùng chỉ thấy các khung qua ngưỡng cụ thể. Muốn chọn ngưỡng sàng lọc phải cân nhắc cả hai loại lỗi.',
 11:'Cùng một bộ trọng số cao răng đạt 81,11% trên 127 ảnh cận và 52,26% trên 26 ảnh toàn khung. Ảnh cận cho vùng cao răng nhiều pixel hơn, nhưng hai tập ảnh cũng khác nhau nên chưa thể tách riêng tác động của độ phóng đại. Với ảnh toàn khung, nhóm dùng thêm mốc 49,33% của YOLOv8s trên 239 ảnh đã nhóm theo cảnh. Không nên lấy 81,11% để mô tả ảnh toàn miệng.',
 19:'Bảng tổng hợp ghi rõ tập đánh giá cạnh từng kết quả. Mỗi mô hình học một nhãn và sử dụng nguồn ảnh riêng. Vì vậy nhóm không lấy trung bình năm hàng để gọi là độ chính xác chung. Cột cuối cho thấy điểm giảm khi yêu cầu khung khớp chặt hơn. Vậy các bộ trọng số này có trùng với bản chạy trong ứng dụng không?',
 20:'Nhóm đối chiếu từng tệp xuất với trọng số nguồn. Ba nhánh sâu răng, cao răng và khe thưa dùng phương pháp đã chọn. Riêng nướu dùng bản cân bằng nhãn yếu, còn chen chúc dùng bản huấn luyện đa tỉ lệ với đầu vào 576 pixel. Vì thế, nhóm cần đo riêng hai tệp ONNX này trước khi gắn điểm nghiên cứu cho ứng dụng.',
 22:'Lượng tử hóa INT8 làm tổng dung lượng giảm khoảng 73%. Nhưng khi đo trên CPU máy phát triển, bốn mô hình có thời gian trung vị tăng. Riêng cao răng, bốn trong năm ảnh minh họa thay đổi số khung. Chưa có nhãn tham chiếu thì chưa biết những thay đổi đó đúng hay sai. Nhóm giữ bản FP32 cho lần trình diễn và sẽ đo lại tốc độ cùng AP của INT8 trên điện thoại thật.',
 23:'Nhóm bật chế độ máy bay và tắt Wi-Fi trên giả lập Android 15. Với ảnh sức khỏe, ứng dụng trả hai khung trong 935 mili giây. Với ảnh thẩm mỹ, ứng dụng trả một khung khe thưa trong 1.178 mili giây. Khi mở lịch sử, cả hai kết quả vẫn còn trên máy. Các phần trăm cạnh khung là điểm mô hình. Hai lượt chạy này kiểm chứng luồng ngoại tuyến, chưa đủ để ước lượng tốc độ hoặc độ chính xác trên điện thoại thật.',
 25:'Nhóm E11 đã tích hợp năm mô hình vào hai chế độ ngoại tuyến. Trong thí nghiệm khe thưa, thay đổi hàm mất mát giúp tăng 3,59 điểm AP50 trên tập đánh giá của dự án. Bước tiếp theo là cố định mô hình và ngưỡng, thu ảnh điện thoại có sự đồng ý, chia tập theo bệnh nhân và nhờ nha sĩ gán nhãn tham chiếu. Nhóm em xin cảm ơn quý thầy cô và kính mời thầy cô đặt câu hỏi.'
};
const mobile=process.env.MOBILE_DEFENSE==='1';
if(mobile){
 talks[2].ids[4]=46;
 qa.push(anh,tri,anh,anh,tai,anh,tri,tai);
 script[19]='Mỗi hàng ứng với một nguồn ảnh riêng. Vì vậy, nhóm không lấy trung bình năm hàng làm độ chính xác của ứng dụng. Bản Android dùng biến thể khác ở nướu và chen chúc. Bảng đối chiếu trọng số ở trang 46. Vậy với năm mô hình, làm sao điện thoại xử lý được một ảnh?';
 script[46]='Nhóm tối ưu số lượt chạy và cách giữ mô hình trong bộ nhớ. Ví dụ, khi chọn thẩm mỹ, điện thoại chỉ chạy chen chúc và khe thưa. Như vậy nhóm bỏ được ba trong năm lượt suy luận. Một luồng nền lần lượt gọi từng mô hình. Khi đổi mô hình, ứng dụng đóng phiên cũ rồi mới mở phiên mới. Cách này giới hạn số phiên cùng tồn tại nhưng phải trả chi phí nạp lại. Nhóm cũng thử giảm dung lượng từng mô hình.';
 script[22]='Nhóm dùng ảnh huấn luyện để hiệu chuẩn rồi lượng tử hóa các lớp tích chập từ FP32 sang INT8. Tổng dung lượng năm tệp giảm gần 73%. Tuy nhiên, trên CPU máy phát triển, thời gian trung vị tăng ở bốn mô hình. Riêng cao răng, bốn trong năm ảnh đổi số khung. Nhóm giữ FP32 cho bản Android vì cần đo cả độ trễ trên điện thoại và độ chính xác trên ảnh có nhãn trước khi thay thế.';
 script[23]='Đây là ảnh chụp từ bản thử nghiệm trên giả lập Android 15 khi đã tắt mạng. Nhóm nhập lần lượt ảnh sức khỏe và ảnh thẩm mỹ, xem khung rồi mở lại lịch sử. Khung cao răng 31% trên ảnh cũ sẽ bị ẩn ở ngưỡng hiện tại là 60%. Các điểm này không cho biết xác suất mắc bệnh. Hai thời gian trên màn hình chỉ thuộc hai lần chạy minh họa. Phần phân tích ảnh hoạt động ngoại tuyến. Nếu người dùng chọn gửi ảnh cho dịch vụ trò chuyện thì cần mạng.';
}
if(process.env.FLOW_DEFENSE==='1'){
 qa.push(tai,anh,tai,tai,tri,anh);
 if(process.env.FEATURE_DEFENSE==="1")qa.push(tai,anh,tai,tai,tri,tri,anh,anh,tai,tri,tri);
 script[21]='Em là Huỳnh Hữu Trí. Mời thầy cô đi từ ảnh chụp ở phía trên xuống khung kết quả. Ứng dụng giữ chiều ảnh như khi soi gương, thu nhỏ đúng tỉ lệ rồi thêm đệm. Sau khi mô hình chạy, nhóm trừ phần đệm và đưa khung về ảnh gốc. Mảng màu bên trái là camera giả lập. Trong phần tiếp theo, em sẽ so sánh hai dạng vùng là cụm răng chen chúc và khe rất hẹp.';
 script[14]='Mời thầy cô nhìn hai nhánh thí nghiệm. Cả hai dùng YOLO26s, cùng trọng số đầu, dữ liệu và lịch học. Nhánh trên dùng CIoU. Nhánh dưới kết hợp một nửa mất mát CIoU với một nửa mất mát NWD. NWD so sánh tâm và kích thước hai khung. Nhóm tính hệ số chuẩn hóa 17,79 pixel từ 8.223 khung huấn luyện. Mỗi nhánh chạy trên một GPU T4. Cuối cùng, nhóm dùng cùng 477 ảnh để so sánh hai nhánh.';
}
if(process.env.TRANSFER_DEFENSE==="1")qa.push(tai,tai,tri,tri,tri,tri,anh,anh);
const pass={
 10:'Em xin chuyển lời cho bạn Huỳnh Hữu Trí để trình bày cách thu ảnh và những khó khăn khi đánh dấu răng chen chúc, khe thưa.',
 18:'Em xin mời bạn Nguyễn Việt Anh trình bày kết quả sâu răng, cao răng và cách nhóm đưa các mô hình lên Android.'
};
const clock=t=>Math.floor(t/60)+':'+String(t%60).padStart(2,'0');
let elapsed=0;
export const order=talks.flatMap(({who,ids,seconds})=>ids.map((id,i)=>{
 const start=elapsed;elapsed+=seconds[i];
 return {id,who,stamp:clock(start)+'–'+clock(elapsed),seconds:seconds[i]};
})).concat(qa.map((who,i)=>({id:i===20?20:26+i,who})));
export function prepare(deck,all,tables,charts){
 const slides=Array.from(deck.slides.items),records=[...all];
 const map=id=>order.findIndex(r=>r.id===id)+1;
 for(const list of [tables,charts])list.forEach((id,i)=>list[i]=map(id));
 order.forEach(({id,who,stamp,seconds},i)=>{
  if(id!==i+1 || deck.slides.items[i]!==slides[id-1])slides[id-1].moveTo(i);
  const r=records[id-1];all[i]=r;
  const cue=id===23?'\n\nMinh họa trong 50 giây. Dùng 01_visible_caries.jpg và 07_midline_diastema.jpg. Nếu không thao tác trực tiếp, chỉ hai ảnh trên slide.':id===25?'\n\nDừng tại đây. Khi có câu hỏi, mở trang 26 để tra nhanh.':'';
  r.notes=stamp?who+'   '+stamp+'   ('+seconds+' giây)\n\n'+script[id]+(pass[id]?'\n\nChuyển lời\n'+pass[id]:'')+cue:'Phản biện · '+who+' trả lời trước.\n\n'+r.notes;
 });
 if(order.length!==all.length||order.some(({id},i)=>deck.slides.items[i]!==slides[id-1]))throw Error('Slide order mismatch');
}
export const guide='# Kịch bản bảo vệ DentalSelfie cho ba thành viên\n\nThời lượng dự kiến 15 phút, gồm phần minh họa ở trang 24. Mở chế độ xem của diễn giả để theo dõi lời thoại và mốc thời gian.\n\n'+talks.map(({who,ids,topic})=>'- **'+who+'** ('+order.find(r=>r.id===ids[0]).stamp.split('–')[0]+'–'+order.find(r=>r.id===ids.at(-1)).stamp.split('–')[1]+'), trang '+(order.findIndex(r=>r.id===ids[0])+1)+'–'+(order.findIndex(r=>r.id===ids.at(-1))+1)+'. '+topic+'.').join('\n')+'\n\n## Phân công trả lời phản biện\n\n- Tài phụ trách nướu, phân loại ROI, dữ liệu và chia sẻ ca. Xem trang 27–28, 30–32, 34, 38 và 42.\n- Trí phụ trách camera, hai nhãn chỉnh nha và CIoU–NWD. Xem trang 36–37, 39–40 và 43–45.\n- Việt Anh phụ trách sâu răng, cao răng, ONNX và lượng tử hóa. Xem trang 21, 23, 29, 33, 35 và 41.\n\nTrong khi trình chiếu, nhập số trang rồi nhấn Enter để mở phần cần trả lời. Quay lại trang 25 khi kết thúc.\n\n';




import fs from 'node:fs';
import path from 'node:path';
const app='clinic-system/android-app/', kt=app+'app/src/main/java/org/dentalselfie/mobile/';
const engine=[kt+'ClinicActivity.kt',kt+'DentalDetector.kt'], qfile=app+'models/quantization/receipt.json', quant=[qfile,app+'quantize_models.py'], sweep='docs/reports/android/alert_sweep.json';
export const guide='## Câu hỏi về bản Android\n\n- Việt Anh trình bày cách giới hạn số lượt chạy ở trang 22, lựa chọn FP32 ở trang 23 và ảnh giả lập ở trang 24. Khi cần, mở trang 46 về trọng số, 48–49 về INT8 và 51 về cách đo trên máy thật.\n- Trí giải thích cách tính bộ nhớ đầu vào ở trang 47 và giới hạn của thí nghiệm khe thưa ở trang 52.\n- Tài trả lời về ngưỡng và cảnh báo ở trang 50, dữ liệu ra khỏi máy ở trang 42 và kế hoạch đánh giá ảnh mới ở trang 53.\n\n';
const extra=[];
export function revise(t,root,files){
 const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
 const m=read(qfile).models, a=read(sweep), exports=read(app+'models/exports.json');
 const models=Object.values(m), labels=['Sâu răng','Vùng nướu','Cao răng','Chen chúc','Khe thưa'];
 if(Object.keys(m).join()!=='caries,gingiva,calculus,crowding,spacing'||Object.entries(m).some(([k,v])=>v.source_fp32_sha256!==exports[k].onnx_sha256))throw Error('Check model identities');
 const fmt=(v,d=1)=>v.toFixed(d).replace('.',',');
 const sum=k=>models.reduce((acc,v)=>acc+v[k],0);
 const before=sum('fp32_bytes'),after=sum('int8_bytes');
 const changed=v=>v.demo_output_comparison.images.filter(x=>!x.same_count).length;
 const tot=models.reduce((r,v)=>r+changed(v),0);
 t[18].body[1]='Trên Android, nướu và chen chúc dùng trọng số khác. Bảng đối chiếu từng mô hình ở trang 46.';
 t[20].body[3]='Kotlin giữ tỉ lệ ảnh, thêm đệm xám rồi chia giá trị RGB cho 255. Mỗi lần mô hình nhận một ảnh.';
 files[21]=engine;
 t[21].body=['Tổng dung lượng năm tệp ONNX giảm từ '+fmt(before/1e6,2)+' MB xuống '+fmt(after/1e6,2)+' MB, tương đương '+fmt((1-after/before)*100)+'%.',
 'Trên CPU máy phát triển, INT8 chậm hơn ở 4/5 mô hình. Số khung thay đổi ở '+tot+'/25 cặp ảnh và mô hình.'];
 t[21].rows=['Nhãn|Tệp FP32|Tệp INT8|FP32 (p50)|INT8 (p50)|Ảnh đổi số khung',...models.map((v,i)=>[labels[i],fmt(v.fp32_bytes/1e6,2)+' MB',fmt(v.int8_bytes/1e6,2)+' MB',fmt(v.workstation_timing_fp32.median_ms)+' ms',fmt(v.workstation_timing_int8.median_ms)+' ms',changed(v)+'/5'].join('|'))];
 files[22]=quant;
 t[22].title='Hai lượt chạy ngoại tuyến trên giả lập Android 15';
 t[22].body[1]='Bản cũ hiện sâu răng 87% và cao răng 31%. Ngưỡng cao răng hiện là 60%, nên ứng dụng sẽ ẩn khung 31%.';
 t[22].body[4]='Phạm vi kiểm chứng';
 t[22].body[5]='Giả lập vẽ khung và lưu lịch sử khi tắt mạng. Hai lần chạy chưa thể cho biết tốc độ trên điện thoại thật.';
 files[23]=engine;
 t[24].body[0]='Ứng dụng đánh dấu vùng cần chú ý ngay cả khi tắt mạng. Độ chính xác trên ảnh tự chụp vẫn cần kiểm chứng.';
 t[25].rows.push('46–49|Tối ưu trên Android|APK dùng trọng số nào? INT8 có nhanh hơn không?','50–53|Đánh giá và giới hạn|Đổi ngưỡng ảnh hưởng gì? Cần đo thêm trên máy thật ra sao?');
 t[40].body[8]='Sau bước lọc ở 0,25, ứng dụng tăng ngưỡng hiển thị lên 0,60 cho cao răng và 0,30 cho nướu.';
 t[40].notes+=' Bản xuất đặt ngưỡng điểm 0,25 và IoU 0,70. Ứng dụng chỉ có thể lọc tiếp những khung đã qua bản xuất. Xem trang 50 về tác động của ngưỡng hiển thị.';
 files[41]=[engine[1]];
 t[41].body[2]='Khi gửi ca cho phòng khám';
 t[41].body[4]='Khi gửi câu hỏi cho AI';
 t[41].body[5]='Dịch vụ Gemini nhận nội dung người dùng gửi và có thể nhận ảnh JPEG kèm theo. Tính năng này cần mạng.';
 t[41].body[6]='Phân tích ảnh chạy ngoại tuyến. Chia sẻ với phòng khám và trò chuyện với AI là hai thao tác riêng.';
 t[41].notes+=' Khi người dùng chọn trò chuyện trực tuyến, ứng dụng có thể gửi cả JPEG và nội dung câu hỏi tới Gemini. Chỉ dùng ảnh mẫu đã cho phép để trình diễn.';
 files[42]=[kt+'GeminiChat.kt'];
 function add(title,lead,rows,widths,h,take,notes,refs,highlight=-1){
  const id=t.length+1;
  t.push({title,notes,body:[lead,take],rows});
  extra.push({id,widths,h,highlight,source:refs.join('\n')});
 }
 add('Android chỉ chạy mô hình của chế độ đã chọn',
 'Mỗi ảnh cần hai hoặc ba lượt suy luận. Ứng dụng xử lý lần lượt trên một luồng nền.',
 ['Chế độ|Mô hình chạy trên máy|Lượt chạy|Lượt bỏ qua',
 'Sức khỏe răng miệng|Sâu răng, cao răng và vùng nướu|3 trong 5|2 lượt (40%)',
 'Thẩm mỹ răng|Chen chúc và khe thưa|2 trong 5|3 lượt (60%)'],
 [306,464,184,216],77,
 'Khi chuyển mô hình, ứng dụng đóng phiên ONNX cũ rồi nạp phiên mới. Cách này giới hạn số phiên trong bộ nhớ nhưng tốn thời gian nạp lại.',
 '',engine,2);
 add('Một ảnh đầu vào chiếm bao nhiêu bộ nhớ?',
 'Mỗi ảnh có ba kênh màu. Mỗi giá trị FP32 chiếm 4 byte. Một MiB bằng 1.048.576 byte.',
 ['Nhánh|Kích thước đầu vào|Số giá trị|Dung lượng',
 'Bốn mô hình còn lại|1 × 3 × 640 × 640|1.228.800|4,69 MiB',
 'Chen chúc|1 × 3 × 576 × 576|995.328|3,80 MiB'],
 [315,354,251,250],75,
 'Bộ nhớ đỉnh còn phụ thuộc vào ảnh gốc, các bản sao, trọng số và vùng nhớ trung gian khi mô hình chạy.',
 'Lấy 3 nhân 640 bình phương rồi nhân 4 được 4.915.200 byte. Với cạnh 576, kết quả là 3.981.312 byte. Đây là hai kích thước đầu vào của các mô hình khác nhau. Chưa có phép thử thay độ phân giải trên cùng một mô hình Android để kết luận về tốc độ hoặc AP. Khi suy luận xong, Kotlin đóng tensor và kết quả trong khối use. Ứng dụng cũng giải phóng ảnh thu nhỏ sau khi lấy điểm ảnh.',engine,2);
 add('Nhóm đã lượng tử hóa những lớp nào?',
 'Nhóm dùng ONNX Runtime 1.24.4 để lượng tử hóa tĩnh sau huấn luyện. Nhóm giữ riêng tệp FP32 ban đầu.',
 ['Bước|Cách thực hiện|Mục đích',
 '1. Chọn ảnh|Chỉ lấy ảnh huấn luyện, cố định hạt giống 42.|Ước lượng miền giá trị mà không dùng tập kiểm thử.',
 '2. Hiệu chuẩn|Ghi giá trị nhỏ nhất và lớn nhất của tín hiệu trong mạng.|Xác định thang chuyển đổi sang số nguyên 8 bit.',
 '3. Chuyển đổi|Chỉ chọn lớp tích chập. Dùng INT8 đối xứng và thang riêng cho từng kênh trọng số.|Chèn phép lượng tử hóa và giải lượng tử hóa (QDQ).',
 '4. Đối chiếu|Kiểm tra tệp ONNX, chạy cùng năm ảnh mẫu ở ngưỡng 0,25.|Phát hiện thay đổi đầu ra trước khi đo AP trên ảnh có nhãn.'],
 [235,508,427],86,
 'Nhóm dùng '+m.spacing.calibration.selected_images+' ảnh để hiệu chuẩn khe thưa và 128 ảnh cho mỗi mô hình còn lại.',
 'Ví dụ minh họa, nếu một bước lượng tử bằng 0,1 thì 0,36 làm tròn thành 4 rồi khôi phục thành 0,4. Sai số làm tròn có thể đổi vị trí khung hoặc điểm gần ngưỡng. Nhóm dùng INT8 có dấu cho cả trọng số và đầu ra kích hoạt của phép tích chập. Không phải tất cả toán tử đều chạy số nguyên. Nguồn ảnh hiệu chuẩn chưa bao phủ mọi tình huống. Nướu, cao răng và khe thưa chỉ có ảnh dương trong mẫu hiệu chuẩn.',quant,3);
 const times=models.map((v,i)=>[labels[i],...[v.workstation_timing_fp32,v.workstation_timing_int8].flatMap(o=>[fmt(o.median_ms),fmt(o.p95_ms)])].join('|'));
 add('INT8 có nhanh hơn trên CPU máy phát triển?',
 'Mỗi phiên chạy cùng một ảnh đã xử lý sẵn. Nhóm chạy khởi động 3 lần rồi đo 15 lần, đơn vị mili giây.',
 ['Nhãn|FP32 trung vị|FP32 p95|INT8 trung vị|INT8 p95',...times],[278,238,208,238,208],67,
 'Với chen chúc, trung vị chỉ chênh 0,1 ms. Cần đo lại trên điện thoại trước khi kết luận về tốc độ.',
 'p95 là phân vị 95 của thời gian chạy. Mười lăm lượt chỉ cho ước lượng sơ bộ. Đồng hồ chỉ bao quanh session.run, không gồm giải mã ảnh, tạo phiên, vẽ khung hoặc lưu lịch sử. Chi phí chuyển kiểu và mức hỗ trợ phép toán INT8 có thể ảnh hưởng thời gian. Nhóm chưa đo từng toán tử nên chưa xác định nguyên nhân. Với ảnh sâu răng đầu tiên, số khung giữ nguyên nhưng tọa độ lệch tới 1,32 pixel và điểm lệch khoảng 0,087. Cần nhãn tham chiếu để kết luận khung nào tốt hơn.',quant,4);

 const pair=(set,k,old,now,den)=>[old,now].map(j=>set[j][k].toLocaleString('vi-VN')+'/'+set[j][den].toLocaleString('vi-VN'));
 const comp=(name,ds,set,k,old,now,den)=>[name,ds,fmt(+old,2)+' → '+fmt(+now,2),...pair(set,k,old,now,den)].join('|');
 add('Đổi ngưỡng, nhóm bỏ sót thêm bao nhiêu vùng?',
 'Nhóm chạy ONNX trên CPU máy tính. Một vùng khớp khi IoU đạt ít nhất 0,50. Một ảnh có thể có nhiều vùng.',
 ['Nhãn|Phép đếm và nguồn ảnh|Đổi ngưỡng|Trước|Sau',
 comp('Cao răng','Vùng khớp trên ảnh cận OralHygiene',a.calculus,'matched','0.25','0.6','ground_truth'),
 comp('Cao răng','Ảnh có cảnh báo trong nhóm bình thường của PKNU',a.calculus,'negative_alerts','0.25','0.6','negatives'),
 comp('Nướu','Vùng khớp trên D2',a.gingiva,'matched','0.5','0.3','ground_truth'),
 comp('Nướu','Ảnh có cảnh báo trong nhóm khỏe của MIO',a.gingiva,'negative_alerts','0.5','0.3','negatives')],
 [173,428,189,190,190],84,
 'Tăng ngưỡng cao răng làm mất 36 vùng khớp. Hạ ngưỡng nướu giúp tìm thêm 150 vùng nhưng khiến thêm 7 ảnh thuộc nhóm khỏe có cảnh báo.',
 'Đây là các tập phát triển đã dùng lại. Với cao răng, 9 trong 11 ảnh nguồn bình thường vẫn có cảnh báo ở ngưỡng 0,60. Cả 10 ảnh dương PKNU có cảnh báo ở hai ngưỡng, nhưng điều đó không chứng minh khung nằm đúng vị trí. Với nướu, số ảnh dương MIO có cảnh báo tăng từ 58 lên 59 trên 65. Nhãn âm của nguồn chưa được xác minh lâm sàng. Đây là hai cách đếm và các tập khác nhau, không thể cộng thành một ma trận nhầm lẫn. Ngưỡng hiện tại chỉ phục vụ thử nghiệm.',[engine[1],sweep,'src/scripts/audit_android_alerts.py'],1);
 add('Cần đo gì trước khi chuyển sang INT8?',
 'Kế hoạch thử nghiệm trên điện thoại thật với cùng bộ ảnh, cùng phiên bản ứng dụng và cùng ngưỡng.',
 ['Câu hỏi|Cách đo đề xuất|Chỉ số báo cáo',
 'Máy phản hồi nhanh hơn?','Ứng dụng nạp lại mô hình có tốn thời gian?','Bộ nhớ có đủ cho cả ca?','Khung còn chính xác?'].map((r,i)=>i?r+'|'+[
 'Đo từ khi nhận ảnh tới lúc vẽ xong. Tách lần mở đầu và 30 lượt lặp mỗi chế độ.|Trung vị và p95 của từng chế độ, tính bằng ms.',
 'Đo riêng giải mã, tạo phiên, chạy mạng, vẽ khung và lưu ảnh.|Thời gian từng bước trong cùng một lượt chạy.',
 'Theo dõi cả tiến trình khi đổi mô hình và khi quét liên tiếp.|Đỉnh bộ nhớ PSS, nhiệt độ và độ trễ theo lượt.',
 'Đối chiếu hai bản trên cùng ảnh có nhãn và cùng quy tắc ghép khung.|AP50, AP50–95, recall tại ngưỡng và số ảnh báo nhầm.'
 ][i-1]:r),[302,485,383],87,
 'Chỉ thay từng mô hình khi lợi ích trên máy thật đủ rõ và mức bỏ sót vẫn nằm trong giới hạn đã thống nhất.',
 'Đây là kế hoạch, chưa có kết quả đo thiết bị. Ghi mẫu điện thoại, hệ điều hành, phiên bản ONNX Runtime, số luồng, pin và nhiệt độ. Đổi thứ tự FP32 và INT8 giữa các loạt đo để giảm ảnh hưởng nhiệt. PSS tính cả phần bộ nhớ dùng chung theo tỉ lệ của tiến trình. Với AP, cần thống nhất điểm lọc thấp nhất khi xuất hai mô hình. Nếu chỉ có đầu ra đã lọc ở 0,25 thì phải ghi giới hạn đó, không so trực tiếp với AP tính trên toàn dải điểm.',[...engine,qfile],4);
 add('Đóng góp nào thuộc về nhóm E11?',
 'Nhóm kiểm chứng một phương pháp có sẵn trên ảnh răng, rồi đối chiếu kết quả với yêu cầu của ứng dụng.',
 ['Vấn đề|Phần nhóm thực hiện|Giới hạn của kết luận',
 'Nhãn và ảnh trùng|Phân nhóm ảnh cùng cảnh, kiểm tra trùng giữa hai tập và tách mô hình theo nhãn.|Nhóm cảnh chưa xác nhận được danh tính bệnh nhân.',
 'Khe thưa|So sánh CIoU với CIoU kết hợp NWD trên 477 ảnh. AP50 tăng 3,59 điểm.|Mỗi cấu hình chạy một lần. Hai phiên kết thúc ở epoch khác nhau.',
 'Chọn trọng số|Loại phương án thêm ảnh cắt dù AP50 đạt 62,29% vì recall giảm 1,86 điểm.|Mức giảm vượt giới hạn 1,50 điểm mà nhóm đặt trước.',
 'Thiết bị di động|Đối chiếu đầu ra ONNX, đo INT8 và kiểm tra hai chế độ ngoại tuyến.|Chưa đo hiệu năng dài hạn và độ chính xác trên ảnh điện thoại mới.'],
 [238,495,437],86,
 'Kết quả chắc nhất là chênh lệch trên cùng tập ảnh. Cần lặp lại với nhiều hạt giống để ước lượng độ ổn định.',
 'Không nhận phát minh kiến trúc YOLO hoặc hàm NWD. Khi hội đồng hỏi có phải do học lâu hơn, mở trang 15 để chỉ mốc epoch 36. AP50 vẫn cao hơn ở mốc này, còn recall đảo chiều. Khi hỏi vì sao bỏ bản 62,29%, mở trang 17. Phần triển khai do nhóm làm gồm lựa chọn mô hình, quy đổi khung, lưu trên máy và kiểm chứng xuất mô hình.', ['docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md','docs/reports/alignment/SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md',qfile]);
 add('Ảnh tự chụp ngoài thực tế cần đánh giá ra sao?',
 'Đề xuất một đợt đánh giá độc lập sau khi cố định tệp ONNX, ngưỡng hiển thị và quy tắc chấm điểm.',
 ['Bước|Thực hiện|Rủi ro cần kiểm soát',
 '1. Thu ảnh|Xin phép người tham gia. Ghi góc chụp, ánh sáng, thiết bị và ảnh khó quan sát.|Chỉ chọn ảnh đẹp sẽ làm sai lệch kết quả.',
 '2. Tách người|Giữ mọi lần chụp của cùng người trong một tập. Tách riêng nhóm đánh giá cuối.|Ảnh khác góc của cùng người có thể xuất hiện ở cả hai tập.',
 '3. Gán nhãn|Nhờ nha sĩ đánh dấu vùng, xác nhận ảnh âm và ghi riêng vùng không thể đánh giá.|Không thấy rõ vùng cần xem chưa đủ để kết luận âm tính.',
 '4. Chấm điểm|Đo theo nhãn và góc chụp. Báo số vùng bỏ sót, số ảnh cảnh báo nhầm và số lần cần chụp lại.|Điểm trung bình có thể che khuất lỗi ở góc chụp khó.'],
 [219,535,416],86,
 'Ứng dụng hỗ trợ chỉ vị trí cần xem xét. Nha sĩ đánh giá lại ảnh và quyết định có cần thăm khám.',
 'Đây là kế hoạch tiếp theo. Nếu ảnh không đủ rõ, cần hướng dẫn chụp lại và báo cáo cả tỉ lệ ảnh không đánh giá được. Để ước lượng độ bất định, lấy mẫu lại theo người thay vì coi nhiều khung trong cùng ảnh là độc lập. Trong giai đoạn hiện tại, nhóm chỉ có bằng chứng trên tập phát triển và luồng ngoại tuyến minh họa.', ['docs/PHONE_PHOTO_FEASIBILITY.md','final_thesis_report/vie/report_vi_technical.md']);
}
export function append({page,label,table,end,txt,teal,gray,flow}){
 for(const {id,widths,h,highlight,source} of extra){
  page('','',source);
  label('');
  table(Array(id===46||id===47?3:id===49?6:5).fill(''),widths,{y:166,h:Math.min(h,84),sz:23,highlight});
  if(id===46&&flow)flow();
  else if(id===46||id===47){
   const routing=id===46;
   txt(routing?'Một phiên ONNX hoạt động tại một thời điểm':'Đầu vào 576 × 576 có ít hơn 19% giá trị',56,442,1168,50,31,true,teal,'left',true);
   txt(routing?'Ứng dụng dùng lại phiên nếu mô hình giữ nguyên. Hai luồng CPU hỗ trợ tính toán bên trong một phép toán. Các mô hình vẫn chạy tuần tự.':'Chênh lệch là 0,89 MiB cho một mảng đầu vào. Tỉ lệ này chỉ mô tả kích thước mảng, chưa cho biết mức giảm bộ nhớ của cả ứng dụng.',56,498,1168,92,26,false,gray,'left',true);
  }
  end('');
 }
}




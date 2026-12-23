import fs from 'node:fs';
import {order as previous} from './team.mjs';
const names=['Đinh Trí Tài','Huỳnh Hữu Trí','Nguyễn Việt Anh'];
const main=[
 [1,2,3,60,62,7,79,56,10,80],
 [81,12,82,13,73,74,14,76,17,18],
 [61,83,8,84,77,78,46,22,23,25]
];
const times=[
 [20,23,25,25,33,28,34,34,39,39],
 [25,25,34,25,30,35,32,35,24,35],
 [24,30,30,34,28,36,24,26,40,28]
];
const groups=[
 ['Cơ sở và đặc trưng','Nhãn, dữ liệu, tiền xử lý và học chuyển giao',[54,55,27,5,28,6,63,65,71,72],0],
 ['Nướu','ROI, lớp hiếm, DINOv3 và cách đọc hai thước đo',[9,68,30,57,31,32],0],
 ['Chen chúc','Góc nghiêng, khởi tạo COCO và hợp nhất khung',[69,64,39,58],1],
 ['Khe thưa','Tensor, NWD, kiểm tra tại cùng vòng học',[70,75,40,15,16],1],
 ['Sâu răng và cao răng','Ảnh mờ, trùng cảnh và ảnh hưởng của góc chụp',[66,67,4,11],2],
 ['Đường học','Sâu răng, nướu, cao răng, chen chúc, khe thưa, ROI',[33,34,35,36,37,38],2],
 ['Kết quả và Android','Trọng số, camera, ONNX, bộ nhớ, INT8 và cảnh báo',[19,20,21,29,59,41,47,48,49,50,51],2],
 ['Phòng khám và giới hạn','Chia sẻ ảnh, đóng góp, đánh giá độc lập và tái lập',[24,42,52,53,43,44,45],0],
 ['Trợ lý RAG','Truy xuất, chấm điểm, trích dẫn và quyền riêng tư',[85,86,87,88],2]
];
const seconds=times.flat(),clock=x=>Math.floor(x/60)+':'+String(x%60).padStart(2,'0');
let time=0;
const agenda=['Trang|Chủ đề|Nội dung phản biện'];
export const order=main.flat().map((id,i)=>{
 const start=time;time+=seconds[i];
 if(i%10===9&&time!==(i+1)*30)throw Error('Check time '+time);
 return {id,who:names[Math.floor(i/10)],stamp:clock(start)+'–'+clock(time),seconds:seconds[i]};
});
order.push({id:26,who:names[0]});
for(const [title,q,ids,j] of groups){
 const first=order.length+1;
 for(const id of ids)order.push({id,who:names[({21:1,29:1,33:2,34:0,35:2,36:1,37:1,38:0,50:0,43:1,52:1})[id]??j]});
 agenda.push(first+'–'+order.length+'|'+title+'|'+q);
}
const no=id=>order.findIndex(a=>a.id===id)+1;
if(order.length!==88||new Set(order.map(a=>a.id)).size!==88)throw Error('Check order '+order.length);
const mapOld=k=>no(previous[k-1].id);
function renumber(s){return s.replace(/trang (\d+)(?:([–]| và )(\d+))?/g,(_,a,b,c)=>'trang '+mapOld(+a)+(c?b+mapOld(+c):''))}
const methods='docs/reports/EXPERIMENT_REPRODUCTION_INDEX.md',technical='final_thesis_report/vie/report_vi_technical.md',exp='clinic-system/android-app/models/exports.json',gum='data/runs/gum_weak_balanced_v1/summary.json',ms='data/runs/crowding_multiscale_v1/crowding_multiscale/summary.json',crowd='docs/reports/alignment/CROWDING_FIPDZ_ADDON_DUAL_VALIDATION_2026-11-21.md',base='docs/reports/alignment/CROWDING_YOLO26S_V1_FINDINGS_2026-11-20.md',crop='data/runs/calculus_crop_dual_yolo26s_verified_v1/summary.json',mixed='data/runs/calculus_mixed_dual_yolo26s_v1/summary.json';
const get=p=>JSON.parse(fs.readFileSync(new URL('../inputs/'+p,import.meta.url),'utf8'));
if(get(exp).gingiva.source_sha256!==get(gum).best_sha256||!JSON.stringify(get(ms)).includes(get(exp).crowding.source_sha256))throw Error('Deployment source changed');
const extra=[];
function add(title,lead,last,sources,rows=[]){extra.push({title,lead,last,source:sources.join('\n'),rows,notes:'',body:[]})}
add('CNN phân loại nướu bỏ sót cả 49 vùng không biểu hiện','Trong 1.920 vùng nướu, chỉ 49 vùng thuộc lớp không biểu hiện. CNN tự xây đạt 71,61% độ chính xác.',
'Nhóm theo dõi macro-F1 để ba lớp có trọng số ngang nhau và đo riêng recall của lớp hiếm.',[technical,'notebooks/gingivitis','report/figure/technical_02_context.png']);
add('Ứng dụng đánh dấu vùng nướu, không phân độ','Tập D2 chỉ có ảnh dương khi đánh giá. Nhóm dùng thêm ảnh khỏe và ảnh có biểu hiện từ MIO để kiểm tra cảnh báo.',
'Ở ngưỡng 0,25, bản mới giảm cảnh báo trên ảnh khỏe nhưng cũng bỏ qua 6 ảnh có biểu hiện. Nha sĩ cần xem lại ảnh.',[gum,exp,'notebooks/gingivitis/15_12_gum_weak_balanced.ipynb'],[
'Ảnh MIO có ít nhất một cảnh báo|Mô hình tạo nhãn|Bản cân bằng',
'Nhóm khỏe theo nhãn nguồn|47/47|31/47',
'Nhóm có biểu hiện viêm nướu|65/65|59/65']);
add('Chen chúc cần nhìn cả cụm răng','Góc nghiêng và phần chồng lấn chỉ có ý nghĩa khi nhìn các răng cạnh nhau. Nhóm giữ toàn ảnh khi huấn luyện.',
'Nhóm chuyển sang YOLO26s rồi bổ sung ảnh từ nguồn khác. Tập đánh giá vẫn gồm 1.357 ảnh GigiKita.',[base,crowd]);
add('Kích thước ảnh nào phù hợp với răng chen chúc?','Nhóm huấn luyện hai bản YOLO26s trong 35 vòng rồi đánh giá trên 1.357 ảnh GigiKita.',
'Android dùng bản đa tỉ lệ ở 576 px. Cấu hình này có AP50 cao hơn, còn 640 px giữ lợi thế khi đòi hỏi khung sát hơn.',[ms,methods,exp,'notebooks/alignment/16_55_crowding_resolution_eval.ipynb'],[
'Cách huấn luyện|Cạnh ảnh lúc đánh giá|AP50|AP50–95',
'Cố định kích thước|640 px|68,31%|32,04%',
'Đa tỉ lệ|640 px|69,80%|32,92%',
'Cùng trọng số đa tỉ lệ|576 px|70,53%|32,55%']);
add('Sâu răng còn dễ phát hiện khi ảnh mờ không?','Nhóm so sánh hai mô hình trên cùng 327 ảnh và 1.054 vùng chú thích. Mỗi lần chỉ thay một điều kiện ảnh.',
'Khi làm mờ ảnh, YOLO26n vẫn đạt 93,74% AP50 nhưng số vùng khớp ở ngưỡng 0,25 giảm từ 906 xuống 845.',[technical,'notebooks/10_2_caries_full_image_audit.ipynb'],[
'Điều kiện ảnh|YOLOv8n AP50|YOLO26n AP50|YOLO26n AP50–95',
'Ảnh gốc|93,54%|94,12%|73,01%',
'Làm mờ|93,45%|93,74%|72,69%',
'Giảm độ sáng|93,26%|94,09%|71,90%',
'Nén JPEG|93,37%|93,91%|72,98%']);
add('Học từ ảnh cận, mô hình dễ bỏ sót cao răng trên toàn ảnh','Nhóm thử cùng kiến trúc YOLO26s trên hai tập đánh giá cố định rồi thêm 97 ảnh toàn khung vào tập huấn luyện.',
'Trên 26 ảnh toàn khung, AP50 tăng từ 0,31% lên 54,50%. Đây là tập nhỏ và đã dùng lại trong quá trình phát triển.',[crop,mixed,methods],[
'Ảnh huấn luyện|AP50 trên 127 ảnh cận|AP50 trên 26 ảnh toàn khung',
'156 ảnh cận|75,54%|0,31%',
'156 ảnh cận và 97 ảnh toàn khung|76,49%|54,50%']);
export function setup(t,files){
 for(const v of t){
  v.notes=renumber(v.notes);v.body=v.body.map(renumber);
  for(let i=0;i<v.rows.length;i++)v.rows[i]=renumber(v.rows[i]);
 }
 t[25].rows=agenda;t[25].body[0]='Nhập số trang rồi nhấn Enter để xem bằng chứng. Quay lại trang 30 để kết thúc.';
 t[33].body[0]='YOLOv8n cơ sở trên D2, 60 vòng huấn luyện';
 t[35].body[0]='YOLO26s với FIPDZ, 35 vòng, trước thí nghiệm đa tỉ lệ';
 t[8].title='Vùng nướu trên D2 và hai nhiệm vụ khác nhau';
 t[8].body[1]='Mốc YOLOv8n cơ sở đạt 95,45% AP50 trên 1.870 khung từ 160 ảnh D2.';
 t[8].body[4]='Cả 160 ảnh đều có vùng dương. Nhóm dùng thêm MIO để đánh giá cảnh báo trên ảnh khỏe ở trang 10.';
 t[9].title='ResNet18 giúp nhận ra lớp nướu hiếm tốt hơn';
 t[9].body[1]='Từ CNN đến bản cân bằng lớp, macro-F1 tăng 9,08 điểm. Mô hình nhận ra 20 trong 49 vùng không biểu hiện.';
 t[9].rows[4]='09.1 R1|Cắt trực tiếp từ ảnh gốc|68,70%|57,26%|36,73%';
 t[11].title='Thêm 267 ảnh chen chúc, AP50 tăng 1,01 điểm';
 t[11].body[1]='Precision giảm từ 71,04% xuống 68,46%. Nhóm thử huấn luyện đa tỉ lệ để kiểm tra độ nhạy với kích thước ảnh.';
 t[7].title='YOLO26n tăng AP50 nhưng bỏ sót thêm 96 vùng';
 t[7].body[t[7].body.length-1]='Ứng dụng dùng YOLO26n. Nhóm cần đánh giá lại ngưỡng cảnh báo trên ảnh điện thoại.';
 t[18].title='Năm mốc đối chiếu trong báo cáo tốt nghiệp';
 t[18].body[1]='Nướu và chen chúc dùng biến thể khác trên Android. Xem trang 10 và 13 để đối chiếu kết quả.';
 t[19].title='Trọng số nào đã được xuất sang Android?';
 t[19].body[1]='Các điểm đo trên dữ liệu nguồn chưa cho biết độ chính xác của APK trên ảnh tự chụp.';
 t[42].rows[2]='Vùng nướu|15.2n và 15.12|Tách bộ phát hiện cơ sở và bản dùng nhãn yếu';
 t[42].rows[4]='Chen chúc|16.42, 16.54 và 16.55|Bổ sung ảnh, học đa tỉ lệ, đánh giá ở 576 px';
 t[42].rows[5]='Khe thưa|16.62, 16.64 và 16.70|Chuyển giao giải phẫu, hàm mất mát và ảnh cắt';
 t[24].body[2]='Khe thưa tăng 8,04 điểm AP50 qua hai thay đổi. Năm mô hình chạy ngoại tuyến theo hai chế độ trên giả lập.';
 t[55].title='Thêm vùng xung quanh có giúp phân loại nướu?';
 t[75].title='Khe thưa tăng từ 52,64% lên 60,68% AP50';
 t[77].title='Cao răng đạt AP50 ảnh cận cao nhất từ COCO';
 t[76].title='Học tiếp hay bắt đầu lại từ COCO cho cao răng?';
 t[71].rows[3]='Sâu răng|Tinh chỉnh mô hình để phát hiện vùng sâu.|Tinh chỉnh hai lần chỉ là ví dụ giả định.';
 t[8].notes=t[8].notes.replace('Ban đầu nhóm','Ở nhánh ROI, nhóm').replace('Sau đó nhóm','Ở nhánh phát hiện, nhóm');
 t[43].notes+=' Mỗi thành viên có 10 trang và 5 phút trình bày.';
 files[43]=[...(files[43]??[]),methods];
 extra[1].notes='Mốc vùng nướu trong báo cáo là 95,45% AP50. Tệp nguồn xuất sang Android khớp mã băm của 15.12. Bộ tạo nhãn tạm đánh dấu vùng trên ảnh huấn luyện có biểu hiện, còn 176 ảnh khỏe được dùng bốn lần. Các khung tạm không phải chú thích chuyên gia. So sánh MIO ở đây dùng ngưỡng 0,25 của thí nghiệm. Ngưỡng hiển thị hiện tại là 0,30, xem trang 76. Không trừ trực tiếp hai kết quả để suy ra hiệu quả lâm sàng.';
 extra[3].notes='Mốc 68,31% thuộc nhánh đối chứng mới của notebook 16.54. Chỉ so hai hàng đầu để ước lượng hiệu ứng học đa tỉ lệ. Hai hàng cuối dùng cùng checkpoint, chỉ thay kích thước đánh giá theo 16.55. Cả ba dùng cùng tập phát triển, không phải kết quả ONNX trên máy thật. Mốc 69,76% trong báo cáo thuộc thí nghiệm bổ sung dữ liệu ở trang 12.';
 extra[4].notes='Nhóm dùng bán kính làm mờ 1,5, hệ số độ sáng 0,65 và JPEG chất lượng 35. Các phép thử thực hiện riêng trên cùng ảnh. Chúng đo mức nhạy với nhiễu, chưa chỉ ra mô hình dựa vào màu đen.';
 extra[5].notes='Hai hình là hai ảnh minh họa độc lập. Đối chiếu notebook 14.42 và 14.43. Các phiên dừng ở các vòng khác nhau. Dữ liệu kiểm thử nguồn vẫn giữ riêng.';
 t[22].body[t[22].body.length-1]='Android đánh dấu vùng khi tắt mạng. Trợ lý RAG cần kết nối để Gemini trả lời. Xem trang 85–88.';
 speech[28]='Trên giả lập, khi tắt mạng nhóm vẫn xem được khung và lịch sử. Nếu người dùng hỏi về vùng này, điện thoại chọn tối đa sáu đoạn từ 33 đoạn có sẵn. Gemini cần mạng để trả lời. Người dùng mở Evidence để kiểm tra nguồn. Điểm truy xuất chỉ thể hiện mức khớp với câu hỏi.';
 const rag='report/07_RAG_DENTALSELFIE_VI.md';
 add('Trợ lý RAG tìm căn cứ cho câu trả lời ở đâu?', 'Nhóm biên soạn 33 đoạn từ 14 nguồn. Mỗi đoạn gắn với một chủ đề, cụm từ và mã để tra lại tài liệu.',
 'Điện thoại tự tìm tài liệu. Gemini cần kết nối mạng để phân tích ảnh lần đầu và tạo câu trả lời.',[rag+' (mục 1–4 và 6)']);
 extra[6].notes='RAG bổ sung thông tin truy xuất khi sinh câu trả lời. Nhóm không huấn luyện lại Gemini trên 14 tài liệu. WebView dùng TypeScript để so khớp cụm từ có trọng số và lọc theo chủ đề. Với 33 đoạn, nhóm có thể giải thích từng điểm mà chưa cần embedding hay BM25. Hệ thống ưu tiên độ phủ chủ đề trước khi lấy thêm đoạn theo điểm.';
 add('“Sâu răng có cần trám?”','Sau khi bỏ dấu và chuyển về chữ thường, ứng dụng dùng “sau rang” để chọn chủ đề và “tram” để tìm ý hỏi.',
 'Ứng dụng giữ 6 trong 7 đoạn cùng chủ đề. Điểm của mỗi nguồn là điểm cao nhất trong các đoạn đã chọn của nguồn đó.',[rag+' (mục 4 và 5.1)'],[
 'Đoạn kiến thức|Cách tính điểm|Kết quả',
 'Trám răng (decay_fill)|1 điểm chủ đề + 3 điểm cho từ “tram”|4 điểm, đứng đầu',
 'Năm đoạn tiếp theo|Mỗi đoạn có 1 điểm chủ đề|Giữ cả năm',
 'Đoạn cuối (decay_activity)|Cùng được 1 điểm nhưng đứng sau|Hết chỗ']);
 extra[7].notes='Ví dụ không có ảnh hay lịch sử. Mỗi cụm khớp đóng góp 3 điểm cho mỗi từ trong cụm, không nhân với số lần lặp. Các đoạn đồng điểm giữ thứ tự trong kho. Với tín hiệu khẩn cấp, thẻ urgent được ưu tiên 100 điểm theo quy tắc thủ công.';
 add('Cách đọc điểm trong tab Evidence','Ứng dụng chia điểm từng nguồn cho điểm cao nhất. Bên trái là giao diện thử nghiệm, bên phải là ví dụ về trám răng.',
 'Thanh 100% cho biết nguồn đứng đầu lượt tìm kiếm. Giá trị này không đo xác suất mắc bệnh hay độ đúng của câu trả lời.',[rag+' (mục 5 và 8)']);
 extra[8].notes='Hai ảnh là giao diện web thử nghiệm. Hạng số 1 theo truy xuất có thể khác nguồn [1] xuất hiện đầu tiên trong lời dẫn. PDF song ngữ tóm tắt nội dung. Khi cần kiểm chứng, mở URL gốc. Điểm truy xuất độc lập với confidence của detector.';
 add('Dữ liệu nào rời điện thoại khi người dùng hỏi?', 'Ứng dụng lưu hội thoại theo vai trò và mã phiên. Android Keystore giữ khóa mã hóa cho dữ liệu chat.', 'Nhóm kiểm tra 5 tình huống truy xuất và đạt 5/5 bài kiểm thử phần mềm. Độ chính xác lâm sàng vẫn cần đánh giá riêng.',[rag+' (mục 6–10)','web-demo/tests/chat.test.ts'],[
 'Giai đoạn|Ứng dụng xử lý dữ liệu thế nào?',
 'Lượt đầu có ảnh|Gemini nhận ảnh và ngữ cảnh để mô tả các vùng được đánh dấu.',
 'Lượt hỏi tiếp|Ứng dụng gửi kết quả phát hiện và thông tin đã lưu, không gửi lại ảnh gốc.',
 'Kiểm tra trích dẫn|Ứng dụng đối chiếu mã với các đoạn đã chọn và chèn tối đa 3 đoạn hợp lệ.',
 'Lưu hội thoại|Ứng dụng mã hóa chat bằng AES-GCM. Ảnh JPEG có cơ chế lưu riêng.']);
 extra[9].notes='Mã hợp lệ chỉ xác nhận đoạn có trong tập truy xuất. Để kiểm tra nội dung, cần người có chuyên môn đối chiếu từng phát biểu với nguồn. Các bài thử xét gom nguồn, tính đầy đủ của thẻ, định tuyến, lọc mã sai và khôi phục phiên. Hướng tiếp theo là đo Recall@6 và tỷ lệ trích dẫn có căn cứ.';
 t.push(...extra);
}
export async function build({page,table,img,helpers}){
 for(const [j,p] of extra.entries()){
  page('','',p.source);
  const {text,box,line,vertical}=helpers(),teal='#006D62';
  text(p.lead,55,103,1170,68,24);
  text(p.last,55,606,1170,88,25.33,true,teal);
  function route(labels,y=185,h=94){
   const w=(1168-54*(labels.length-1))/labels.length;
   line(...labels.map((a,i)=>box(a,56+i*(w+54),y,w,h,i===0?'start':i===labels.length-1?'end':'mid',24)));
  }
  if(j===6){
   text('Trên điện thoại',56,182,1150,40,27,true,teal);
   route(['Câu hỏi và vùng đã chọn','Lọc theo chủ đề','Chấm điểm cụm từ','Giữ tối đa 6 đoạn'],243,99);
   text('Tạo câu trả lời và đối chiếu nguồn',56,386,1150,40,27,true,teal);
   route(['Ngữ cảnh và đoạn đã chọn','Gemini trả lời qua API','Ứng dụng kiểm tra mã','Người dùng mở Evidence'],441,106);
  }
  if(j===7||j===9) table(p.rows,j===7?[350,493,327]:[302,868],{y:193,h:j===7?92:76,sz:24,highlight:1});
  if(j===8){
   await img('report/rag/ranking.png',52,177,320,410,'Điểm truy xuất');
   await img('report/rag/reader.png',378,177,320,410,'Tài liệu song ngữ');
   text('Ví dụ về trám răng',735,201,475,40,28,true,teal);
   text('Delphi đạt 4/4, tương ứng 100%. Hai nguồn còn lại cùng đạt 1/4, tương ứng 25%.',735,250,465,126,25);
   text('Đối chiếu trích dẫn',735,400,475,40,28,true,teal);
   text('Mở bản tóm tắt song ngữ rồi đọc tài liệu gốc để kiểm tra từng ý.',735,451,495,95,25);
  }
  if(j===0){
   await img('report/figure/technical_02_context.png',54,180,1172,249,'Ảnh gốc, vùng nướu cận và vùng mở rộng');
   route(['CNN tự xây\n48,32% macro-F1','ResNet18 từ đầu\n55,42% macro-F1','Khởi tạo từ ImageNet\n55,76% macro-F1'],457,108);
  }
  if(j===1){
   route(['Khung D2 và ảnh MIO','Tạo 1.231 khung tạm\ntrên 247 ảnh dương','Tăng số lượt học từ\n176 ảnh khỏe','Huấn luyện lại\nYOLOv8n'],179,107);
   table(p.rows,[513,337,320],{y:316,h:66,sz:24});
   text('Trên D2, bản cân bằng đạt 96,00% AP50. D2 đo khung, còn MIO đếm ảnh có cảnh báo.',55,525,1170,72,24,true,teal);
  }
  if(j===2){
   await img('final_thesis_report/figure/16_crowded_teeth_fipdz_v1_train_overlay.jpg',54,188,557,378,'Ví dụ cụm răng chen chúc trên ảnh FIPDZ',[.005,.236,.275,.069]);
   vertical(...['YOLO11s trên GigiKita\n67,26% AP50','YOLO26s trên GigiKita\n68,75% AP50','YOLO26s với 267 ảnh FIPDZ bổ sung\n69,76% AP50'].map((a,i)=>box(a,673,182+145*i,546,101,['start','mid','end'][i],25)));
  }
  if(j===3){
   route(['Giữ cố định tập đánh giá','Thay đổi kích thước ảnh\ntrong huấn luyện','So cùng trọng số ở\n640 px và 576 px']);
   table(p.rows,[350,346,218,256],{y:313,h:64,sz:24,highlight:3});
  }
  if(j===4){
   route(['Ảnh có khung tham chiếu','Tạo ảnh mờ, tối hoặc nén','Chạy lại cả hai mô hình','So với nhãn gốc'],180,85);
   table(p.rows,[310,260,270,330],{y:289,h:58,sz:24,highlight:2});
  }
  if(j===5){
   const file='docs/reports/calculus_grouped/dual_validation_box_examples.jpg';
   await img(file,106,180,244,218,'Ảnh cận cao răng',[.008,.706,.158,.28]);
   await img(file,385,180,244,218,'Ảnh toàn khung',[.508,.373,.158,.28]);
   vertical(box('Chỉ học từ ảnh cận',689,184,528,79,'start'),box('Học từ cả ảnh cận và toàn khung',689,310,528,79,'end'));
   table(p.rows,[400,355,415],{y:422,h:55,sz:23.67,highlight:2});
  }
 }
}


const speech=[
'Kính thưa thầy cô, em là Đinh Trí Tài, đại diện nhóm E11. Nhóm em đặt câu hỏi liệu một bức ảnh điện thoại có thể giúp người dùng chỉ cho nha sĩ biết vùng nào khiến họ lo lắng hay không.',
'Người dùng chọn sức khỏe răng miệng hoặc thẩm mỹ. Điện thoại tự chạy ba hoặc hai bộ phát hiện, vẽ khung và lưu kết quả trên máy. Khi không có khung, người dùng vẫn chưa thể loại trừ bệnh.',
'Vì sao nhóm dùng năm mô hình? Một ảnh được đánh dấu sâu răng vẫn có thể có cao răng chưa được ghi nhãn. Nếu coi mọi vùng thiếu nhãn là âm tính, mô hình sẽ nhận tín hiệu sai. Vì vậy, nhóm huấn luyện riêng từng nhiệm vụ.',
'Một vệt tối trên mặt răng và khoảng tối giữa hai răng có thể rất giống nhau. Vị trí, đường biên và những răng bên cạnh giúp ta phân biệt chúng. Đây là các dấu hiệu thị giác có thể hữu ích. Nhóm chưa đo đóng góp của từng dấu hiệu.',
'Tiền huấn luyện trên COCO cho YOLO một điểm khởi đầu. Mỗi nhãn nha khoa có bộ trọng số riêng sau khi tinh chỉnh. Khi tinh chỉnh, Backbone trích đặc trưng từ ảnh, Neck kết hợp nhiều tỉ lệ và Head dự đoán khung. Nhóm so dự đoán với nhãn để tính mất mát. Lan truyền ngược tính gradient, bộ tối ưu cập nhật trọng số. Trên điện thoại chỉ cần ảnh đầu vào.',
'IoU đo mức chồng lấp giữa hai khung. AP50 tổng hợp precision và recall ở nhiều ngưỡng điểm khi yêu cầu IoU đạt ít nhất 0,50. Với bài toán phân loại ba mức nướu, nhóm dùng macro-F1 để mỗi lớp đóng góp như nhau, kể cả lớp rất ít mẫu.',
'Với nướu, nhóm thử phân loại ba mức biểu hiện bằng CNN tự xây trên vùng cắt sẵn. Độ chính xác đạt 71,61% nhưng mô hình bỏ sót cả 49 vùng không biểu hiện. Khi chuyển sang ResNet18 có kết nối tắt, macro-F1 tăng 7,10 điểm. Trọng số ImageNet chỉ giúp tăng thêm 0,34 điểm. Vậy nếu nhìn rộng hơn vùng nướu thì sao?',
'Nhóm tạo hai ảnh của cùng một vùng. Một ảnh bám sát khung và một ảnh rộng gấp rưỡi. Cùng một ResNet18 tạo hai vectơ, mỗi vectơ có 512 giá trị. Một cổng học cách phối hợp từng cặp giá trị. Macro-F1 đạt 53,99%, thấp hơn mốc 55,76%. Nhóm chuyển sang kiểm tra độ rõ của ảnh cắt và ảnh hưởng của lớp hiếm.',
'Nhóm cắt trực tiếp từ ảnh gốc để hạn chế mất chi tiết khi thu nhỏ nhiều lần. Macro-F1 đạt 57,26%. Sau khi tăng trọng số lớp hiếm trong hàm mất mát, chỉ số này chỉ nhích thêm 0,14 điểm, nhưng số vùng không biểu hiện được nhận ra tăng từ 18 lên 20 trên 49. Với 57,40% macro-F1, nhóm chưa dùng mô hình này để kết luận mức độ viêm.',
'Với bộ phát hiện, mốc ban đầu đạt 95,45% AP50 trên D2 nhưng cả 160 ảnh đều có vùng dương. Nhóm dùng thêm ảnh MIO, tạo khung tạm và tăng số lượt học từ ảnh khỏe. Trên D2, bản này đạt 96% AP50. Ở ngưỡng 0,25 trên MIO, số ảnh khỏe có cảnh báo giảm từ 47 xuống 31, nhưng sáu ảnh có biểu hiện không còn cảnh báo. Hai phép đo này giải thích vì sao vẫn cần nha sĩ xem lại.',
'Em là Huỳnh Hữu Trí. Mời thầy cô nhìn cụm răng trong khung. Nếu cắt từng chiếc, ta mất thông tin về cách các răng chồng lên nhau. Nhóm giữ toàn ảnh, chuyển từ YOLO11s sang YOLO26s và thấy AP50 tăng từ 67,26% lên 68,75%.',
'Nhóm bổ sung 267 ảnh FIPDZ vào tập huấn luyện, giữ nguyên 1.357 ảnh GigiKita để đánh giá. AP50 tăng thêm 1,01 điểm nhưng precision giảm 2,58 điểm. Nhóm cũng loại kết quả 72,57% trên một tập ngoài vì phát hiện nguy cơ trùng ảnh.',
'Để kiểm tra vai trò kích thước, nhóm chạy một cặp thí nghiệm mới cùng 35 vòng. Mốc cố định của cặp này là 68,31%. Học đa tỉ lệ đưa AP50 lên 69,80%. Khi đánh giá lại cùng trọng số ở 576 pixel, mô hình đạt 70,53% nhưng AP50–95 giảm nhẹ. Nhóm xuất bản 576 pixel cho Android. Đây là kết quả trên ảnh nguồn.',
'Với khe thưa, một sai lệch rất nhỏ đã làm thay đổi cách chấm. Cùng lệch ngang bốn pixel, khung rộng 16 pixel vẫn khớp, nhưng khung rộng tám pixel chỉ còn IoU 0,33. Nhóm thử cải thiện cả cách học hình dạng răng và cách tính sai số vị trí.',
'Bản YOLO26s khởi tạo từ COCO đạt 52,64% AP50. Nhóm đặt giả thuyết rằng học ranh giới hai răng cửa trước có thể giúp tìm khe giữa chúng. Nhóm dùng mặt nạ răng 11 và 21 từ IOP-Compass để huấn luyện mạng phân đoạn. Khung khe thưa đến từ bộ dữ liệu riêng ở bước sau.',
'Hai mạng có đầu ra khác nhau. Mạng nguồn dự đoán mặt nạ, mạng đích dự đoán khung. Nhóm kiểm tra từng tên và kích thước tensor ở các lớp trước đầu dự đoán. Cả 468 tensor đích trong phần này đều khớp. Nhóm nạp chúng vào mạng phát hiện rồi tinh chỉnh trên nhãn khe thưa. Con số 468 đo mức tương thích khi chuyển trọng số.',
'Sau chuyển giao, AP50 đạt 57,09%. Để xử lý khung hẹp, nhóm so hai nhánh cùng khởi tạo giải phẫu. Nhánh đối chứng dùng CIoU. Nhánh kia trộn đều mất mát CIoU và NWD. NWD xét khoảng cách tâm và kích thước. Hệ số 17,79 pixel chỉ tính từ các khung huấn luyện.',
'Trên cùng 477 ảnh, chuyển giao giúp AP50 tăng 4,45 điểm, còn thay đổi hàm mất mát giúp tăng tiếp 3,59 điểm. Hai nhánh cuối huấn luyện độc lập từ cùng khởi tạo. Chúng dừng ở vòng khác nhau. Khi so tại vòng 36, AP50 vẫn tăng nhưng recall đổi chiều. Nhóm chưa quy toàn bộ mức tăng recall cho NWD.',
'Hàng trên là ca chỉ mô hình kết hợp tìm được. Hàng giữa cho kết quả ngược lại. Hàng cuối cả hai đều bỏ sót. Đây là lý do nhóm xem thêm recall và thử bổ sung ảnh cắt có ngữ cảnh quanh khe.',
'Nhóm bổ sung 536 ảnh cắt. AP50 tăng lên 62,29% nhưng recall giảm 1,86 điểm, vượt mức giảm tối đa 1,50 điểm đã đặt trước. Vì thế nhóm giữ bản 60,68% cho khe thưa. Với chen chúc, nhóm chọn bản đa tỉ lệ. Cả hai cùng chạy khi người dùng chọn thẩm mỹ.',
'Em là Nguyễn Việt Anh. Liệu chỉ cần tìm vùng tối là nhận ra sâu răng? Với quy tắc minh họa này, cả vết tối và bóng giữa hai răng đều dưới ngưỡng 60. Nhóm dùng YOLO để học từ cả vùng ảnh và kiểm tra xem khi mất chi tiết, mô hình thay đổi thế nào.',
'Nhóm lấy 327 ảnh và lần lượt làm mờ, giảm sáng hoặc nén JPEG. Mỗi lần chỉ thay một yếu tố. Với YOLO26n, làm mờ chỉ khiến AP50 giảm từ 94,12% xuống 93,74%. Nhưng tại điểm cắt 0,25, số vùng khớp giảm 61. Vì vậy nhóm xem thêm số vùng bỏ sót ở ngưỡng cụ thể.',
'Trên ảnh gốc, YOLO26n hơn YOLOv8n 0,58 điểm AP50. Ở ngưỡng 0,25, precision tăng nhưng số vùng bỏ sót tăng từ 52 lên 148. Nhóm dùng YOLO26n cho ứng dụng và giữ rõ giới hạn này. Một điểm AP cao không tự xác định ngưỡng nào phù hợp với người dùng.',
'Ở cao răng, nhóm gặp vấn đề lớn hơn. Khi chỉ học từ ảnh cận, mô hình đạt 75,54% AP50 trên 127 ảnh cận nhưng chỉ đạt 0,31% trên 26 ảnh toàn khung. Sau khi thêm 97 ảnh toàn khung vào huấn luyện, điểm trên cùng 26 ảnh tăng lên 54,50%. Tập này còn nhỏ nên nhóm báo riêng từng góc chụp.',
'Nhóm thử hai đường đi. Bên trái, nhóm học từ ảnh hỗn hợp, học tiếp với dữ liệu cân bằng rồi thêm 34 ảnh. Bên phải, nhóm bắt đầu từ COCO và học trên cùng bộ ảnh cuối. Như vậy nhóm kiểm tra liệu chuyển giao nhiều giai đoạn có thực sự hữu ích với cao răng.',
'Ở hai hàng cuối, bản học tiếp đạt 79,83% AP50 ảnh cận. Bản khởi tạo từ COCO đạt 81,11%, nhưng thấp hơn ở AP50–95 ảnh cận. Nhóm chọn bản COCO cho chế độ chụp cận. Nếu ảnh toàn miệng là mục tiêu chính, bản trộn hai góc chụp vẫn có lợi thế. Vì vậy ứng dụng hướng dẫn đưa máy gần viền nướu.',
'Để chạy năm bộ trọng số trên điện thoại, ứng dụng chọn hai hoặc ba mô hình theo chế độ. Mỗi thời điểm chỉ có một phiên ONNX. Khi đổi mô hình, ứng dụng đóng phiên cũ rồi mở phiên mới. Cách làm này giới hạn số phiên đồng thời nhưng có chi phí nạp lại.',
'Lượng tử hóa INT8 giảm 72,6% tổng dung lượng năm tệp. Tuy nhiên trên CPU máy phát triển, bốn mô hình có thời gian trung vị tăng. Bảy trong 25 cặp ảnh và mô hình thay đổi số khung. Vì vậy nhóm giữ FP32 cho bản trình diễn.',
'Nhóm tắt mạng trên giả lập Android 15, nhập ảnh, kiểm tra khung và mở lại lịch sử. Hình bên trái là lần thử cũ. Khung cao răng 31% sẽ bị ẩn ở ngưỡng mới 60%. Hai thời gian trên màn hình thuộc hai lượt minh họa. Khi người dùng đồng ý chia sẻ ca, nha sĩ có thể xem lại vùng được đánh dấu. Chức năng gửi ca cần kết nối với phòng khám.',
'Qua năm nhãn, nhóm nhận thấy từng vấn đề cần một cách xử lý khác nhau. Khe thưa hưởng lợi từ học giải phẫu, còn cao răng nhạy với góc chụp. Bước tiếp theo là đánh giá trên ảnh điện thoại độc lập có nhãn của nha sĩ. Nhóm em xin cảm ơn và kính mời thầy cô đặt câu hỏi.'
];
const bridge={9:'Em xin mời bạn Huỳnh Hữu Trí trình bày hai bài toán chỉnh nha.',19:'Em xin mời bạn Nguyễn Việt Anh trình bày ảnh hưởng của điều kiện chụp và phần chạy trên Android.'};
export function prepare(deck,all,tables,charts){
 const initial=[...deck.slides.items],records=[...all];
 if(speech.length!==30||order.length!==all.length)throw Error('Story length');
 for(const list of [tables,charts])list.forEach((id,i)=>list[i]=no(id));
 order.forEach(({id,who,stamp,seconds},i)=>{
  const slide=initial[id-1],record=records[id-1];
  if(deck.slides.items[i]!==slide)slide.moveTo(i);
  all[i]=record;
  if(i<30){
   const cue=bridge[i]?'\n\nChuyển lời\n'+bridge[i]:i===28?'\n\nDemo trong 40 giây. Chọn ảnh mẫu 01_visible_caries.jpg và 07_midline_diastema.jpg. Nếu không có thiết bị, dùng ảnh lưu trên trang này.':i===29?'\n\nDừng ở đây. Mở trang 31 khi cần tra cứu.':'';
   record.notes=who+'   '+stamp+'   ('+seconds+' giây)\n\n'+speech[i]+cue+(record.notes?'\n\nThông tin bổ sung khi có câu hỏi\n'+record.notes:'');
  }else record.notes='Phản biện · '+who+' trả lời trước.\n\n'+record.notes;
 });
 if(order.some(({id},i)=>deck.slides.items[i]!==initial[id-1]))throw Error('Story order');
}
export const guide='# DentalSelfie | Kịch bản bảo vệ của nhóm E11\n\nBa phần, mỗi phần 10 trang và 5 phút. Chỉ đọc phần lời thoại. Phần thông tin bổ sung dùng khi có câu hỏi.\n\n'+names.map((name,j)=>'- **'+name+'** | '+clock(j*300)+'–'+clock((j+1)*300)+' | Trang '+(10*j+1)+'–'+(10*j+10)+' | '+['Từ đặc trưng đến phân loại và định vị nướu','Chen chúc, chuyển giao giải phẫu và khe thưa','Sâu răng, cao răng và demo Android'][j]).join('\n')+'\n\n## Mốc chuyển câu chuyện\n\n- 7–10. Nướu. Lớp hiếm, kết nối tắt, khởi tạo ImageNet, hai góc nhìn và quyết định chỉ đánh dấu vùng.\n- 11–13. Chen chúc. Đổi kiến trúc, mở rộng dữ liệu và so kích thước ảnh.\n- 14–20. Khe thưa. Khung hẹp, chuyển 468 tensor, thay hàm mất mát và kiểm tra recall.\n- 21–23. Sâu răng. Thử ngưỡng màu, kiểm tra ảnh mờ, so precision và số vùng bỏ sót.\n- 24–26. Cao răng. So ảnh cận với toàn khung, chuyển giao nhiều bước và đối chứng COCO.\n- 27–30. Chạy ngoại tuyến, thử INT8, minh họa và kết luận.\n\n## Tra cứu khi phản biện\n\nDừng ở trang 30. Nhập số trang rồi nhấn Enter. Trang 31 là mục lục.\n\n'+agenda.slice(1).map(x=>'- '+x.split('|').join(' · ')).join('\n')+'\n\n';






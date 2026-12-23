import fs from 'node:fs';
import {guide as featureGuide} from './features.mjs';
const nb='notebooks/alignment/16_62_spacing_iop_anatomy_transfer.ipynb',ab='notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb',r='docs/reports/alignment/IOP_ANATOMY_TRANSFER_RESULTS_2026-11-23.md',nwd='docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md',rec='defense_slides/assets/transfer_receipt.json',iop='defense_slides/assets/IOP_Center_1.png',gap='paper/figures/paired_examples.png',calc='docs/reports/calculus_grouped/dual_validation_box_examples.jpg';
const paths=['mixed_dual_yolo26s','balanced-transfer-26','extra-transfer-26','extra-coco-26'].map(x=>'data/runs/calculus_'+x+'_v1/summary.json');
const get=f=>JSON.parse(fs.readFileSync(new URL('../inputs/'+f,import.meta.url),'utf8'));
const m=paths.map(get),receipt=get(rec);
if(m[0].best_sha256!==m[1].initial_checkpoint_sha256||m[1].best_sha256!==m[2].initial_checkpoint_sha256||receipt.compatible_tensors!==468||receipt.target_tensors!==468)throw Error('Transfer evidence changed');
const pages=[];
function add(title,lead,end,notes,source,rows=[]){pages.push({title,lead,end,notes,source:source.join('\n'),rows,body:[]})}
add('Học chuyển giao nhiều giai đoạn là gì?','Ví dụ giả định cho sâu răng. Mỗi lần tinh chỉnh bắt đầu từ trọng số của giai đoạn trước.',
'Nhóm đã thử học nhiều giai đoạn với khe thưa và cao răng. Quy trình sâu răng trên đây chỉ là minh họa.',
'Giả sử nhóm có một bộ ảnh với khung từng răng. Trước hết, nhóm dùng ảnh đó để dạy mô hình tìm răng. Sau đó, nhóm dùng ảnh có khung sâu răng để dạy mô hình tìm vùng nghi sâu. Điều chuyển từ lần một sang lần hai là trọng số đã học. Ảnh bên trái và bên phải minh họa hai loại dữ liệu, không phải một ca theo thời gian. Không dùng quy trình giả định này để giải thích AP50 của mô hình sâu răng đã báo cáo.',[iop,'progress_report_02/figure/06_caries_demo.png','docs/FINAL_METRIC_SELECTION_2026-11-24.md']);
add('Nhóm đã chuyển giao trọng số ở nhãn nào?','Hai thí nghiệm khác nhau ở nhiệm vụ mà mô hình học trước khi tiếp tục huấn luyện.',
'Với khe thưa, nhóm đổi nhiệm vụ từ phân đoạn sang phát hiện. Với cao răng, nhóm giữ nhiệm vụ và thay dữ liệu.',
'Trong bài này, học nhiều giai đoạn nghĩa là có thêm bước học trên ảnh nha khoa trước lượt huấn luyện đích. Dùng mô hình COCO rồi tinh chỉnh một lần là mốc so sánh. Việc bổ sung ảnh hoặc chạy nhiều mô hình độc lập chưa chứng minh có chuyển giao qua các giai đoạn.',[r,...paths,'docs/FINAL_METRIC_SELECTION_2026-11-24.md'],[
'Nhãn|Cách nhóm thực hiện|Phạm vi kết luận',
'Khe thưa|Học mặt nạ hai răng cửa rồi chuyển phần trích đặc trưng sang bộ phát hiện khe.|Mô hình được chọn dùng cách khởi tạo này.',
'Cao răng|Huấn luyện tiếp từ trọng số đã học trên ảnh cận và ảnh toàn khung.|Nhóm thử nghiệm, sau đó chọn nhánh khởi tạo từ COCO.',
'Sâu răng|Tinh chỉnh mô hình để phát hiện vùng sâu.|Hai lần tinh chỉnh ở trang 71 là ví dụ.',
'Vùng nướu|Thử thêm bộ phân loại trên vùng đã biết vị trí.|Đây là nhánh nghiên cứu riêng.',
'Chen chúc|Bổ sung ảnh FIPDZ vào tập huấn luyện.|Thay đổi dữ liệu của bộ phát hiện.'
]);
add('Khe thưa bắt đầu từ hình dạng hai răng cửa','Nhóm dùng đường viền răng 11 và 21 của IOP-Compass để dạy YOLO26s-seg phân đoạn từng răng.',
'Nhóm chuyển trọng số đã học. Khung khe thưa đến từ bộ dữ liệu đích, không suy ra từ mặt nạ răng.',
'Ảnh trái minh họa nguồn IOP. Hai răng cửa giữa hàm trên mang mã FDI 11 và 21. Notebook 16.62 kiểm tra cả hai đường viền, loại đa giác lỗi rồi chuẩn hóa tọa độ. Mỗi răng có một mặt nạ. Ảnh phải là một ảnh khác có khung khe thưa. Giả thuyết là việc học đường biên răng trước sẽ giúp định vị khoảng giữa hai răng. Kết quả chưa chứng minh kênh đặc trưng cụ thể nào gây ra mức tăng.',[nb,r,iop,gap]);
add('468 tensor đi từ mạng nào sang mạng nào?','Tensor là một mảng số. Một bộ lọc tích chập có thể chứa hàng nghìn giá trị trong một tensor.',
'468/468 là số mục tương thích trong phần trước đầu dự đoán của mạng đích. Đầu phân đoạn được loại khỏi phép chuyển.',
'Nhóm mở best.pt của YOLO26s-seg đã học trên răng cửa và tạo bộ phát hiện từ yolo26s.pt. Mỗi state_dict ánh xạ tên tới tensor, gồm tham số học được và trạng thái lưu kèm như thống kê BatchNorm. Mã xác định head bằng số khối của detector trừ một. Chỉ lấy các mục có chỉ số lớp nhỏ hơn head. Hình minh họa gộp Backbone và Neck vì biên bản chỉ ghi tổng số tensor. Đầu phát hiện không nhận trọng số từ đầu mặt nạ. Khi tinh chỉnh, mô hình học dự đoán khung khe và điểm lớp.',[nb,rec]);
add('Nhóm kiểm tra từng tensor trước khi nạp','Notebook 16.62 so sánh hai từ điển trạng thái theo tên, kích thước và vị trí lớp.',
'Ngưỡng cho phép là 90% số phần tử trước đầu dự đoán. Kết quả đạt 100% với 468/468 tensor.',
'Ví dụ giả định, tensor trọng số tích chập kích thước [64, 32, 3, 3] chứa 18.432 số. Nếu đích cần [128, 32, 3, 3], bỏ qua tensor này dù cùng tên. Tỉ lệ bao phủ bằng tổng numel của các tensor đủ điều kiện chia cho tổng numel của phần đích trước head. Ngưỡng 0,90 tính trên số phần tử, không tính theo số tên tensor. strict=False cho phép thiếu khóa của head, không tự sửa sai kích thước. Nhóm kiểm tra kích thước trước khi nạp. 100% chỉ là độ bao phủ khi khởi tạo, không phải độ chính xác.',[nb,rec],[
'Thao tác|Điều kiện trong mã|Ý nghĩa',
'1. Tra tên|k in dst|Mạng đích có đúng tên tensor nguồn.',
'2. So kích thước|v.shape == dst[k].shape|Từng chiều phải khớp để sao chép trực tiếp.',
'3. Loại đầu dự đoán|layer(k) < head|Chỉ giữ các lớp trước đầu phát hiện.',
'4. Đo độ bao phủ|fraction >= 0.90|Đếm số phần tử của các tensor đủ điều kiện.',
'5. Nạp trọng số|load_state_dict(shared, strict=False)|Cho phép các khóa ngoài phần chuyển giao giữ giá trị của mạng đích.'
]);
add('Khe thưa tăng 8,04 điểm AP50 qua hai thay đổi','Cùng 477 ảnh đánh giá với 215 khung khe thưa. Mỗi hàng là một lần huấn luyện bộ phát hiện.',
'Chuyển giao tăng 4,45 điểm AP50 nhưng recall giảm 2,79 điểm. Khi thêm NWD, AP50 tăng tiếp 3,59 điểm.',
'Notebook 16.62 so khởi tạo COCO và chuyển giao giải phẫu. Notebook 16.64 dựng lại khởi tạo giải phẫu chung rồi huấn luyện hai nhánh CIoU và CIoU–NWD độc lập. M2 không học tiếp từ checkpoint cuối của M1. Chênh lệch tổng 8,04 điểm là so hai đầu bảng. Mỗi cấu hình chạy một lần, số epoch khác nhau và validation được dùng lại. Xem trang 15 để đối chiếu tại epoch 36.',[r,nwd,ab],[
'Cấu hình YOLO26s|Epoch|Precision|Recall|AP50|AP50–95',
'M0   COCO và CIoU|26|55,76%|55,81%|52,64%|22,40%',
'M1   Chuyển giao từ mặt nạ răng và dùng CIoU|36|66,14%|53,02%|57,09%|22,42%',
'M2   Cùng khởi tạo như M1, dùng CIoU và NWD|59|66,34%|59,53%|60,68%|24,29%']);
add('Cao răng có hai cách khởi tạo để đối chiếu','Cả hai nhánh cuối đều dùng dữ liệu cân bằng và thêm 34 ảnh. Điểm khác biệt là trọng số ban đầu.',
'Nhóm kiểm tra mã SHA-256 để xác nhận 14.46 nhận trọng số từ 14.43 và 14.48 nhận trọng số từ 14.46.',
'Notebook 14.43 dùng 97 ảnh toàn khung và 156 ảnh cận trong tập huấn luyện. Notebook 14.46 khởi tạo từ trọng số tốt nhất của 14.43 và lặp có giới hạn 89 mẫu để cân bằng. Đây không phải 89 ảnh độc lập mới. Notebook 14.48 dùng checkpoint 14.46 và thêm 34 ảnh. Nhánh 14.47 bắt đầu trực tiếp từ COCO trên bộ dữ liệu cuối. Không có chuyển tensor từ mạng phân đoạn trong thí nghiệm này.',[...paths,calc]);
const pct=x=>(100*x).toFixed(2).replace('.',',')+'%';
add('Cao răng đạt AP50 cao nhất khi khởi tạo từ COCO','Nhóm chọn trọng số theo 127 ảnh cận rồi đo thêm trên 26 ảnh toàn khung. Hai tập có thể trùng nguồn.',
'Trên ảnh cận, 14.48 thấp hơn 14.47 về AP50 nhưng cao hơn về AP50–95. Nhóm chọn 14.47 cho ứng dụng.',
'Đọc từng cột theo cùng góc chụp. So 14.48 với 14.47 để xem hai cách khởi tạo trên bộ ảnh cuối. Trên ảnh toàn khung, cả hai chỉ số của 14.48 đều thấp hơn. So cả bốn hàng, 14.43 có AP50–95 ảnh cận cao nhất. Các tập phát triển đã được dùng lại và số vòng học khác nhau. Không suy rộng kết quả này ra ảnh điện thoại độc lập.',paths,[
'Phiên huấn luyện|Ảnh cận\nAP50|Ảnh cận\nAP50–95|Toàn khung\nAP50|Toàn khung\nAP50–95',
...m.map((v,i)=>[['14.43   Trộn hai góc chụp','14.46   Học tiếp, cân bằng mẫu','14.48   Học tiếp, thêm 34 ảnh','14.47   COCO, cùng dữ liệu cuối'][i],...['closeup','full_image'].flatMap(k=>['metrics/mAP50(B)','metrics/mAP50-95(B)'].map(z=>pct(v.metrics[k][z])))].join('|'))]);
export const guide=featureGuide.replace('Sau trang 70','Sau trang 78')+'## Học chuyển giao nhiều giai đoạn\n\n'+pages.map((p,j)=>'- Trang '+(71+j)+'. '+p.title+' ('+['Tài','Tài','Trí','Trí','Trí','Trí','Việt Anh','Việt Anh'][j]+')').join('\n')+'\n\n';
export function setup(t){t[25].rows[10]='60–78|Đặc trưng và chuyển giao|YOLO học gì? Chuyển 468 tensor giúp ích cho nhãn nào?';t.push(...pages)}

export async function build({page,table,img,helpers}){
 for(const [j,p] of pages.entries()){
  page('','',p.source);
  const {text,box,line,down,arrow}=helpers();
  text(p.lead,55,106,1170,62,24);
  text(p.end,55,604,1170,95,25,true,'#006D62');
  const caption=(v,x,y,w)=>text(v,x,y,w,52,23,true,'#006D62','center');
  const row=(list,y,h,colors)=>{let width=(1168-52*(list.length-1))/list.length;const b=list.map((v,k)=>box(v,56+k*(width+52),y,width,h,colors[k],24));line(...b);return b};
  if(p.rows.length){
   const [width,h]=({1:[[221,530,419],70],4:[[266,409,495],68],5:[[360,120,175,169,154,192],92],7:[[380,174,186,213,217],80]})[j];
   table(p.rows,width,{y:179,h,sz:j===1?22.33:23.67,highlight:j===5?3:j===7?4:-1});
  }
  if(j===0){
   await img(iop,152,173,398,207,'Ảnh răng cửa IOP-Compass');
   await img('progress_report_02/figure/06_caries_demo.png',733,173,393,207,'Ví dụ nhãn sâu răng',[.006,.08,.31,.88]);
   caption('Lần 1 dùng ảnh nha khoa tổng quát',80,382,538);caption('Lần 2 dùng ảnh có khung sâu răng',664,382,538);
   row(['YOLO học trước\ntrên COCO','Tinh chỉnh\nlần 1','Trọng số\nnha khoa','Tinh chỉnh\nlần 2','Bộ phát hiện\nsâu răng'],452,114,['start','mid','accent','mid','end']);
  }
  if(j===2){
   await img(iop,58,180,443,270,'Ảnh minh họa IOP-Compass, hai răng cửa giữa hàm trên',[.27,.22,.44,.47]);
   await img(gap,813,180,410,270,'Khung tham chiếu khe thưa từ bộ đích',[.02,.082,.29,.27]);
   text('Hai bộ ảnh khác nhau',496,268,296,80,24,true,'#006D62','center');
   row(['Phân đoạn răng 11 và 21\nbằng YOLO26s-seg','Chuyển 468 tensor\nsang YOLO26s','Học định vị khe thưa\n15.030 ảnh, 8.223 khung'],477,105,['start','accent','end']);
  }
  if(j===3){
   const a=row(['YOLO26s-seg\nđã học trên IOP','Backbone và Neck\ncủa mạng phân đoạn','Đầu phân đoạn\ndự đoán mặt nạ'],184,115,['start','accent','other']);
   const b=row(['YOLO26s phát hiện\nkhởi tạo từ COCO','Backbone và Neck\nnhận trọng số mới','Đầu phát hiện\nhọc khung khe thưa'],467,115,['start','accent','end']);
   down(a[1],b[1]);caption('Sao chép 468 tensor',285,353,313);
   text('Hai đầu dự đoán có nhiệm vụ khác nhau. Nhóm chỉ chuyển phần dùng chung.',842,309,380,145,23,false,'#395461','center');
  }
  if(j===6){
   await img(calc,55,203,268,260,'Ảnh cận cao răng',[.008,.04,.158,.28]);
   await img(calc,338,203,266,260,'Ảnh toàn khung',[.508,.04,.158,.28]);
   caption('Ảnh cận',55,470,268);caption('Ảnh toàn khung',338,470,266);
   const x=640;
   const a=box('14.43\nTrộn hai góc chụp',x,188,257,91,'start',22.67);
   const b=box('14.46\nLặp 89 mẫu',x,336,257,91,'mid',22.67);
   const c=box('14.48\nThêm 34 ảnh',x,484,257,91,'accent',22.67);
   down(a,b);down(b,c);
   const d=box('Khởi tạo từ COCO',950,336,270,91,'start',22.67);
   down(d,box('14.47\nCùng bộ ảnh cuối',950,484,270,91,'end',22.67));
  }
 }
}

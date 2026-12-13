# Kết quả thí nghiệm qua đêm - 20/11/2026

Các chỉ số dưới đây được tính trên các tập validation **khác nhau**; không cộng hoặc so sánh trực tiếp điểm giữa các nhãn. Các tập đã được dùng nhiều lần để phát triển mô hình, vì vậy chưa phải kết quả kiểm thử độc lập trên người dùng điện thoại.

| Bài toán | Kết quả | Ý nghĩa và giới hạn |
|---|---:|---|
| Sâu răng | YOLO26n: **94,12% mAP50**, 73,01% mAP50-95 | Validation 327 ảnh / 1.054 box của nguồn; không suy ra độ chính xác trên mọi điện thoại. |
| Cao răng | YOLO11s + Inner-CIoU: **53,34% mAP50**, 23,20% mAP50-95 | Validation 239 ảnh; chỉ hơn khoảng 0,22 điểm phần trăm so với YOLO11s baseline 53,12%; mức tăng chưa chắc ổn định. |
| Cao răng, tham khảo | WBF ba model: **54,85% mAP50**, 24,18% mAP50-95 | So với model đơn tốt nhất **51,34% / 22,20%** trong cùng phép đánh giá COCO. Phải chạy ba model; không phải một model duy nhất. |
| Viêm nướu, box | YOLOv8n + pseudo box và cân bằng ảnh: **96,00% mAP50**, 56,22% mAP50-95 | Trên validation D2 có box thật. Không suy ra độ chính xác box trên MIO. |
| Viêm nướu, ảnh MIO | Model box trên báo ở **59/65 ảnh viêm nướu** và **31/47 ảnh được gắn nhãn khỏe mạnh** | Tín hiệu từ bộ nhãn mức ảnh MIO, không phải chẩn đoán hay kiểm tra đúng vùng box. Tỷ lệ báo trên ảnh khỏe vẫn cao. |
| Viêm nướu, phân loại ảnh | YOLOv8n-cls kết hợp MIO+D2: **80,91% macro-F1** | Phân loại toàn ảnh, không có box. |
| Chen chúc | YOLO11s seed 42: **67,26% mAP50**, 31,24% mAP50-95 | Nhãn theo nguồn GigiKita; không tự khẳng định tương đương chẩn đoán chỉnh nha. |
| Chen chúc, tham khảo | WBF ba model: **68,66% mAP50**, 29,44% mAP50-95 | Phép đánh giá COCO chung cho model đơn tốt nhất **66,14% / 29,96%**. Cần ba model, mAP50-95 giảm. |
| Răng thưa | YOLOv8s-P2: **59,79% mAP50**, 17,71% mAP50-95 | Chỉ 22 ảnh / 14 nhóm validation; quy tắc box chưa đồng nhất, không khẳng định tổng quát. |

Kết quả bổ sung trên **ảnh crop cận cảnh cao răng** đạt 72,64% mAP50 nhưng validation có 127 ảnh chỉ từ 12 nhóm hình, trong đó 69 ảnh thuộc một nhóm; không dùng con số này thay cho kết quả ảnh toàn cảnh.

Một thử nghiệm hai model kết hợp phân loại ảnh và phát hiện box viêm nướu giảm số ảnh MIO khỏe bị báo từ 39/47 xuống 8/47, nhưng số ảnh MIO dương tính được báo cũng giảm từ 62/65 xuống 51/65. Đây là thí nghiệm tham khảo, không phải model đơn hoặc bằng chứng chẩn đoán.

Mã notebook, summary và checkpoint đã kiểm tra hash được công khai tại [Kaggle dataset kết quả nghiên cứu](https://www.kaggle.com/datasets/trihuynhviprovcl/ds-overnight-research-results-20261120). Một số trang notebook riêng vẫn đang private do giới hạn công khai theo ngày của Kaggle; các tệp tương ứng đã có trong dataset công khai. Chi tiết kỹ thuật và nguồn kết quả nằm trong [STATUS.md](../STATUS.md).


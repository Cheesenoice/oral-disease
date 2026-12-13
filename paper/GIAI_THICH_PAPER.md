# Giải thích paper DentalSelfie về phát hiện khe thưa

## 1. Paper này nói gì?

**Bài báo nghiên cứu cách giúp mô hình vẽ bounding box sát vùng khe thưa nhìn thấy trên ảnh răng.** Câu hỏi chính là liệu trộn hai cách tính lỗi khi huấn luyện, **CIoU** và **NWD**, có đem lại kết quả tốt hơn CIoU gốc trên cùng tập ảnh hay không. Câu hỏi phụ là liệu bổ sung ảnh crop từ nguồn ngoài có đáng để thay mô hình đã chọn hay không.

Đầu vào là ảnh RGB. Đầu ra là các khung chữ nhật khoanh vùng khe nhìn thấy, kèm điểm tin cậy cho từng khung. Nhãn nguồn **gap_or_spacing** bao gồm khe nhìn thấy ở nhiều vị trí, kể cả ngoài đường giữa. Tên bài dùng *dental spacing* để phù hợp với phạm vi nhãn. Vai trò của DentalSelfie trong bài là bối cảnh ứng dụng của bài toán định vị. [Bản paper tiếng Anh](output/DentalSelfie_Spacing_IEEE_Draft.pdf)

## 2. Vì sao khe thưa khó phát hiện?

Trên tập validation, box khe thưa điển hình chỉ rộng khoảng **2,44% chiều ngang ảnh**, tương đương khoảng **16 pixel** khi đưa ảnh về kích thước 640. Với khe hẹp, lệch vài pixel có thể làm box khớp kém với nhãn.

Ví dụ, hai box có cùng kích thước và cùng vị trí theo chiều dọc. Nếu chúng lệch nhau 4 pixel theo chiều ngang, box rộng 16 pixel có IoU **0,60**, còn box rộng 8 pixel có IoU khoảng **0,33**. Đây là ví dụ hình học giúp hiểu độ nhạy của box nhỏ.

- **IoU** là diện tích giao chia cho diện tích hợp của hai box. Giá trị càng gần 1 thì hai box càng khớp.
- **CIoU** dùng IoU, khoảng cách giữa hai tâm và chênh lệch tỷ lệ rộng/cao để tính lỗi định vị.
- **NWD** biểu diễn mỗi box như một phân phối Gaussian dựa trên tâm và kích thước. Khoảng cách tăng dần khi tâm hoặc kích thước lệch nhau. Trong bài, độ lớn của khoảng cách được chuẩn hóa bằng **C ≈ 17,79 pixel**, tính từ kích thước của **8.223 box trong tập train**.
- **CIoU–NWD** trộn hai thành phần lỗi với trọng số **50/50**. Phần được thay đổi nằm ở bước huấn luyện định vị box. Khi suy luận, cả hai checkpoint đều nhận ảnh và trả về tọa độ box cùng confidence.

## 3. Nhóm đã làm hai thí nghiệm như thế nào?

```mermaid
flowchart TD
    A["Ảnh răng RGB và nhãn box khe thưa"] --> B["Kiểm tra ảnh trùng và cố định split"]
    B --> C["YOLO26s với trọng số khởi tạo từ mô hình nhận diện vùng răng"]
    C --> D["Notebook 16.64: giữ CIoU gốc"]
    C --> E["Notebook 16.64: dùng CIoU–NWD 50/50"]
    D --> F["So sánh trên cùng 477 ảnh validation"]
    E --> F
    F --> G["Notebook 16.70: huấn luyện lại nhánh CIoU–NWD đối chứng"]
    G --> H["So sánh với nhánh thêm 536 ảnh crop vào tập train"]
    H --> I["Đối chiếu AP và recall theo tiêu chí đã đặt"]
```

| Thí nghiệm | Thay đổi | Kết quả trả lời câu hỏi nào? |
|---|---|---|
| **16.64 v2** | Đổi thành phần loss định vị từ CIoU sang CIoU–NWD. Hai nhánh cùng kiến trúc YOLO26s, cùng khởi tạo, dữ liệu, seed và quy trình đánh giá. | Trong lần chạy này, đổi loss có đi kèm cải thiện kết quả định vị không? |
| **16.70 v1** | Giữ CIoU–NWD. Thêm 536 crop từ nguồn ngoài vào một nhánh train. Crop 320 × 320 được đặt vào canvas 640 × 640 ở tỷ lệ pixel gốc. | Khi bổ sung các crop vào train, AP và recall có cùng cải thiện đủ để chọn checkpoint mới không? |

Tập train của nhánh đối chứng có **15.030 ảnh và 8.223 box**. Tập validation chính có **477 ảnh**, trong đó 150 ảnh có nhãn mục tiêu và tổng cộng 215 box. Tập 473 ảnh là một phép kiểm tra độ nhạy lấy từ cùng tập 477 ảnh, sau khi bỏ bốn ảnh liên quan đến đối chiếu trùng. Thí nghiệm crop thay đổi đồng thời nguồn dữ liệu và cách đóng khung đầu vào, nên kết quả mô tả tác động kết hợp của hai thay đổi.

Nhánh CIoU–NWD ở 16.64 và nhánh đối chứng của 16.70 cho cùng chỉ số nhưng là hai checkpoint có hash khác nhau. Mỗi đối chứng cần được truy về đúng lần chạy. [Biên bản đối chiếu](REVIEW_AUDIT.md)

## 4. Đọc kết quả và giải thích tại sao chọn mô hình

| Kết quả trên 477 ảnh | Precision | Recall | AP50 | AP50–95 |
|---|---:|---:|---:|---:|
| CIoU gốc | 66,14% | 53,02% | 57,09% | 22,42% |
| CIoU–NWD | 66,34% | **59,53%** | 60,68% | 24,29% |
| CIoU–NWD + ảnh crop | 70,82% | 57,67% | **62,29%** | **24,75%** |

**Kết quả chính:** Trong lần chạy đối chứng, CIoU–NWD tăng **3,59 điểm phần trăm AP50**, **1,87 điểm AP50–95** và **6,51 điểm recall**. Điều đó cho thấy nhánh hybrid cho kết quả tốt hơn ở cả tiêu chí so khớp dễ hơn, tiêu chí so khớp chặt hơn và số vùng tìm được tại điểm vận hành mà bộ đánh giá chọn.

**Quyết định chọn mô hình:** Nhánh thêm crop tăng AP50 khoảng **1,62 điểm** so với nhánh đối chứng riêng trong 16.70. Dù vậy, recall giảm **1,86 điểm** và vượt mức giảm tối đa **1,5 điểm** đã đặt. Nhóm giữ mô hình CIoU–NWD huấn luyện trên dữ liệu dự án vì muốn cân bằng chất lượng box với khả năng tìm được vùng khe thưa.

| Thuật ngữ | Cách hiểu khi trình bày |
|---|---|
| **Precision** | Trong những box đã dự đoán tại một ngưỡng, bao nhiêu box khớp với nhãn. |
| **Recall** | Trong những vùng đã được gán nhãn, mô hình tìm được bao nhiêu tại một ngưỡng. |
| **AP50** | Tóm tắt đường precision–recall qua các ngưỡng confidence, với điều kiện khớp box là IoU ≥ 0,50. |
| **AP50–95** | Trung bình AP tại nhiều ngưỡng IoU từ 0,50 đến 0,95. Điểm này nhạy hơn với sai lệch vị trí và kích thước box. |
| **Confidence** | Điểm mô hình gán cho một box cụ thể. Confidence 0,59 trên một ảnh không chuyển thành 59% độ chính xác của mô hình. |

Ở bảng kết quả, precision và recall đến từ điểm F1 tối ưu do bộ đánh giá chọn cho từng nhánh. Ở hình minh họa, hai nhánh dùng cùng ngưỡng confidence **0,25**. AP50 **60,68%** là chỉ số định vị trên bộ ảnh validation của nghiên cứu.

## 5. Mỗi hình và bảng đang chứng minh điều gì?

| Trong paper | Cách đọc |
|---|---|
| **Bảng I** | Số ảnh và số box được dùng ở các tập train và validation. Dùng để nói rõ quy mô và mẫu số của thí nghiệm. |
| **Hình 1** | Hai nhánh bắt đầu từ cùng dữ liệu và trọng số. Thành phần khác nhau là loss định vị. |
| **Bảng II và Hình 2** | Đặt AP và recall cạnh nhau để thấy nhánh CIoU–NWD cải thiện gì, đồng thời giải thích vì sao điểm AP cao nhất chưa đủ để chọn nhánh crop. |
| **Hình 3 và 4** | Đường AP50 và recall trong quá trình train. Đây là một đường cho mỗi nhánh. Hai nhánh kết thúc ở epoch 36 và 59. |
| **Hình 5** | Ba ảnh validation thật có cùng vùng hiển thị cho nhãn gốc và hai dự đoán. Có ví dụ chỉ hybrid khớp, chỉ CIoU khớp và cả hai bỏ sót. |
| **Bảng III** | Chỉ tới phiên bản Kaggle và phần đầu hash để tìm đúng dữ liệu và kết quả khi tái lập. |

![Hình 5. Mỗi hàng dùng cùng một ảnh, với nhãn nguồn ở cột trái và hai dự đoán ở hai cột còn lại.](figures/paired_examples.png)

Màu xanh lá là box nhãn nguồn, màu vàng là box dự đoán. Điểm **0,59** ở hàng đầu là confidence của một dự đoán. Mô hình chạy trên ảnh đầy đủ trước, rồi nhóm mới crop đúng cùng vùng để so sánh. Ba ví dụ minh họa ba tình huống, còn kết quả tổng hợp nằm trong Bảng II.

## 6. Nói gì khi thầy hỏi về đóng góp và giới hạn?

**“Điểm mới ở đâu?”** Nhóm đưa NWD vào loss định vị của YOLO26s cho khe thưa trên ảnh răng, tính hệ số chuẩn hóa từ box train và đo kết quả bằng thí nghiệm có đối chứng. CIoU và NWD đều là kỹ thuật đã có. Phần đóng góp của bài là cách áp dụng, đo lường và phân tích quyết định chọn mô hình.

**“Có thể nói NWD chắc chắn tốt hơn không?”** Trong lần chạy đã lưu, chỉ số của nhánh hybrid cao hơn. Kết quả dựa trên một seed, hai nhánh dừng ở số epoch khác nhau và validation đã được dùng trong quá trình phát triển. Để kiểm tra độ ổn định cần lặp nhiều seed, so sánh ở cùng số epoch và đánh giá trên một tập ảnh độc lập.

**“Vì sao AP50–95 thấp hơn nhiều AP50?”** AP50 chỉ yêu cầu box đạt ít nhất 0,50 IoU. AP50–95 còn tính các ngưỡng chặt như 0,75 hay 0,95. Với khe nhỏ, một box có thể chỉ đúng vùng tương đối và vẫn trượt khi yêu cầu biên khung sát hơn.

### Bản nói khoảng một phút

> Bài báo của em nghiên cứu phát hiện khe thưa nhìn thấy trong ảnh răng. Khe thưa thường chiếm vùng rất nhỏ, nên box dự đoán lệch vài pixel cũng có thể làm giảm độ khớp. Em giữ nguyên YOLO26s, dữ liệu và khởi tạo để thử trộn loss CIoU với NWD theo tỷ lệ 50/50. Trên 477 ảnh validation, AP50 tăng từ 57,09 lên 60,68%, còn recall tăng từ 53,02 lên 59,53%. Một thí nghiệm khác bổ sung ảnh crop vào train đạt 62,29% AP50, nhưng recall giảm quá mức đã đặt nên em giữ mô hình hybrid ban đầu. Kết quả cho thấy hướng này đáng kiểm tra tiếp bằng nhiều seed và một tập ảnh độc lập.

## Tài liệu mở cùng bản giải thích

- [Paper tiếng Anh để gửi thầy](output/DentalSelfie_Spacing_IEEE_Draft.pdf)
- [Biên bản phản biện và xác minh số liệu](REVIEW_AUDIT.md)
- [Notebook 16.64 về CIoU–NWD](../notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb)
- [Notebook 16.70 về ảnh crop](../notebooks/alignment/16_70_spacing_context_crop_ablation.ipynb)

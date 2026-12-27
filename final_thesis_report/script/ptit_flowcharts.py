"""Draw the Vietnamese flowcharts at their intended A4 print width."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path(__file__).resolve().parents[1] / 'vie/figures/flowcharts'
WIDTH = 1600
CARD_HEIGHT = 164
ROW_HEIGHT = 237
MARGIN_Y = 24
INK = '#163735'
LINE = '#426865'
GAP = 52
SPAN = 1512
LEFT = (WIDTH - SPAN) // 2


class Flowchart:
    def __init__(self, fonts, rows):
        self.font, self.bold = fonts
        height = 2 * MARGIN_Y + CARD_HEIGHT + ROW_HEIGHT * (len(rows) - 1)
        self.image = Image.new('RGB', (WIDTH, height), 'white')
        self.draw = ImageDraw.Draw(self.image)
        self.cards = {}
        for row_index, row in enumerate(rows):
            width = (SPAN - GAP * (len(row) - 1)) // len(row)
            y = MARGIN_Y + row_index * ROW_HEIGHT
            for col_index, (key, title, detail) in enumerate(row):
                x = LEFT + col_index * (width + GAP)
                self.cards[key] = ((x, y, x + width, y + CARD_HEIGHT), title, detail)

    def lines(self, text, font, max_width):
        result = []
        for paragraph in text.split('\n'):
            line = ''
            for word in paragraph.split():
                proposed = f'{line} {word}'.strip()
                if line and self.draw.textlength(proposed, font=font) > max_width:
                    result.append(line)
                    line = word
                else:
                    line = proposed
            if line:
                result.append(line)
        return result

    def arrow(self, source, target):
        (x1, y1, x2, y2), _, _ = self.cards[source]
        (tx1, ty1, tx2, ty2), _, _ = self.cards[target]
        if y1 == ty1:
            y = (y1 + y2) // 2
            start, end, direction = (x2, tx1, 1) if x1 < tx1 else (x1, tx2, -1)
            self.draw.line((start, y, end, y), fill=LINE, width=6)
            self.draw.polygon([(end, y), (end - 18 * direction, y - 11),
                               (end - 18 * direction, y + 11)], fill=LINE)
            return
        a = (x1 + x2) // 2
        b = (tx1 + tx2) // 2
        middle = (y2 + ty1) // 2
        self.draw.line([(a, y2), (a, middle), (b, middle), (b, ty1)], fill=LINE, width=6)
        self.draw.polygon([(b, ty1), (b - 11, ty1 - 18), (b + 11, ty1 - 18)], fill=LINE)

    def save(self, diagram, edges, output):
        for source, target in edges:
            self.arrow(source, target)
        for key, ((x1, y1, x2, y2), title, detail) in self.cards.items():
            self.draw.rounded_rectangle((x1, y1, x2, y2), radius=17, fill='#EEF6F1', outline=LINE, width=4)
            title_lines = self.lines(title, self.bold, x2 - x1 - 42)
            detail_lines = self.lines(detail, self.font, x2 - x1 - 42)
            line_heights = [53] * len(title_lines) + [43] * len(detail_lines)
            if sum(line_heights) > CARD_HEIGHT - 6:
                raise ValueError(f'{diagram}/{key} exceeds the node height: {title_lines + detail_lines}')
            y = (y1 + y2 - sum(line_heights)) / 2
            lines = [(text, self.bold) for text in title_lines] + [(text, self.font) for text in detail_lines]
            for (text, font), height in zip(lines, line_heights, strict=True):
                self.draw.text(((x1 + x2) / 2, y + height / 2), text, fill=INK, font=font, anchor='mm')
                y += height
        self.image.save(output / f'{diagram}.png', dpi=(254, 254), optimize=True)


DIAGRAMS = {
    'research': (
        [[('source', 'Ảnh và nhãn công khai', 'Kiểm tra nguồn, loại ảnh trùng và khóa phân hoạch theo nhóm')],
         [('det', 'Phát hiện trên toàn ảnh', 'Baseline YOLOv8n và đối chứng YOLO26n'),
          ('roi', 'Phân loại trên vùng nướu', 'Trích cặp ROI cận và ROI ngữ cảnh')],
         [('boxes', 'Hộp dự đoán', 'So sánh AP và rà lỗi định vị'),
          ('features', 'Mô hình phân loại', 'CNN, ResNet18, hợp nhất ROI và DINOv3')],
         [('evaluation', 'Tổng hợp bằng chứng', 'Đối chiếu theo tác vụ, tập đánh giá và nguồn ảnh')],
         [('app', 'Nguyên mẫu Android ngoại tuyến', 'Kiểm chứng suy luận, hiển thị khung và lưu lịch sử')]],
        [('source', 'det'), ('source', 'roi'), ('det', 'boxes'), ('roi', 'features'),
         ('boxes', 'evaluation'), ('features', 'evaluation'), ('evaluation', 'app')]),
    'data_split': (
        [[('source', 'Dữ liệu gốc được lưu nguyên trạng', 'Kiểm tra ảnh, lớp nhãn, kích thước và tọa độ hộp')],
         [('reject', 'Ảnh hoặc nhãn sai', 'Cách ly và lưu lý do'),
          ('accept', 'Ảnh và nhãn hợp lệ', 'Chuẩn hóa RGB và tọa độ hộp')],
         [('group', 'Nhóm ảnh trùng và khóa phân hoạch', 'Các ảnh trong cùng nhóm chỉ thuộc một tập')],
         [('train', 'Train', 'Tăng cường ảnh và học'), ('val', 'Validation', 'So sánh và chọn mô hình'),
          ('test', 'Test', 'Giữ riêng cho đánh giá')],
         [('roi', 'ROI kế thừa tập của ảnh nguồn', 'Chỉ trích ROI từ train và validation trong giai đoạn nghiên cứu')]],
        [('source', 'reject'), ('source', 'accept'), ('accept', 'group'), ('group', 'train'),
         ('group', 'val'), ('group', 'test'), ('train', 'roi'), ('val', 'roi')]),
    'residual': (
        [[('input', 'Tensor đầu vào x', '')],
         [('conv', 'Nhánh tích chập', 'Conv 3×3 → BN → ReLU\nConv 3×3 → BN'),
          ('skip', 'Nhánh tắt', 'Giữ x hoặc chiếu bằng Conv 1×1 khi đổi kích thước')],
         [('out', 'Cộng hai nhánh rồi áp dụng ReLU', 'Đầu ra của khối residual')]],
        [('input', 'conv'), ('input', 'skip'), ('conv', 'out'), ('skip', 'out')]),
    'roi_inputs': (
        [[('source', 'Ảnh thuộc train hoặc validation', 'Dùng hộp chú thích đã kiểm tra')],
         [('local', 'ROI cận', 'Cắt theo hộp gốc'), ('context', 'ROI ngữ cảnh', 'Mở rộng hộp với hệ số 1,5')],
         [('local224', 'Đầu vào cận 224 × 224', 'Đổi kích thước ảnh RGB'),
          ('context224', 'Đầu vào ngữ cảnh 224 × 224', 'Đệm xám khi cần rồi đổi kích thước')],
         [('pair', 'Cặp ROI dùng cùng nhãn và cùng phân hoạch', 'Kế thừa từ ảnh nguồn')]],
        [('source', 'local'), ('source', 'context'), ('local', 'local224'), ('context', 'context224'),
         ('local224', 'pair'), ('context224', 'pair')]),
    'training_step': (
        [[('sample', 'Lấy minibatch', 'Tăng cường ảnh train'), ('forward', 'Lan truyền xuôi', 'Tính logits của ba lớp')],
         [('update', 'Cập nhật trọng số', 'Áp dụng gradient rồi lặp với batch kế'), ('loss', 'Tính mất mát', 'So với nhãn, rồi tính gradient')],
         [('validation', 'Cuối mỗi epoch', 'Đánh giá trên validation cố định'), ('save', 'Lưu checkpoint', 'Chọn theo macro-F1 validation')]],
        [('sample', 'forward'), ('forward', 'loss'), ('loss', 'update'), ('update', 'validation'),
         ('validation', 'save')]),
    'roi_experiments': (
        [[('source', 'Cặp ROI nướu đã xác minh', 'Vùng cận và vùng ngữ cảnh từ cùng ảnh')],
         [('cnn', '06.1 CNN', 'Tự xây dựng'), ('res', '06.2 ResNet18', 'Khởi tạo ngẫu nhiên'),
          ('pt', '06.3 ResNet18', 'Khởi tạo ImageNet')],
         [('fusion', '07. Hợp nhất ngữ cảnh và học thứ bậc', 'So sánh với các mô hình cơ sở')],
         [('imbalance', '08–09. Độ phân giải và cân bằng lớp', 'Cắt lại từ ảnh nguồn, xem lỗi theo lớp và thử trọng số')],
         [('result', 'Cross-entropy cân bằng', '57,40% macro-F1 trên validation'),
          ('probe', 'Đặc trưng tiền huấn luyện', 'Đo khả năng phân loại từng lớp')]],
        [('source', 'cnn'), ('source', 'res'), ('source', 'pt'), ('cnn', 'fusion'), ('res', 'fusion'),
         ('pt', 'fusion'), ('fusion', 'imbalance'), ('imbalance', 'result'), ('imbalance', 'probe')]),
    'calculus': (
        [[('source', 'Chọn dạng ảnh đánh giá cao răng', '')],
         [('crop', 'Ảnh cận', '127 ảnh'), ('full', 'Ảnh đầy đủ', '26 ảnh'),
          ('group', 'Tập chia nhóm', '239 ảnh đầy đủ')],
         [('crop_score', 'Extra-COCO YOLO26s', '81,11% mAP50'), ('full_score', 'Mixed YOLO26s', '54,50% mAP50'),
          ('group_score', 'YOLOv8s', '49,33% mAP50')],
         [('report', 'Ghi cùng lúc mô hình, dạng ảnh và tập đánh giá', 'Ba phép đo dùng các tập và trường nhìn khác nhau')]],
        [('source', 'crop'), ('source', 'full'), ('source', 'group'), ('crop', 'crop_score'), ('full', 'full_score'),
         ('group', 'group_score'), ('crop_score', 'report'), ('full_score', 'report'), ('group_score', 'report')]),
    'alignment': (
        [[('eval', 'Đối chiếu trên tập nguồn cố định của từng nhãn', '')],
         [('crowding', 'Chen chúc', '1.357 ảnh GigiKita'), ('spacing', 'Khe thưa', '477 ảnh nguồn')],
         [('addon', 'Thêm ảnh FIPDZ', 'Chỉ thêm vào tập train của YOLO26s'),
          ('context', 'Thử thêm crop ngữ cảnh', 'AP50 tăng, recall giảm 1,86 điểm %')],
         [('pick_c', 'Chọn YOLO26s kèm FIPDZ', '69,76% mAP50'),
          ('pick_s', 'Giữ đối chứng CIoU–NWD', 'Đạt ngưỡng recall, 60,68% mAP50')]],
        [('eval', 'crowding'), ('eval', 'spacing'), ('crowding', 'addon'), ('spacing', 'context'),
         ('addon', 'pick_c'), ('context', 'pick_s')]),
    'roi_fusion': (
        [[('local', 'Ảnh cận', 'ROI bám sát hộp'), ('context', 'Ảnh ngữ cảnh', 'ROI mở rộng')],
         [('encoder', 'ResNet18 dùng chung trọng số', 'Mã hóa độc lập hai ảnh')],
         [('zlocal', 'Vector cận', '512 đặc trưng'), ('zcontext', 'Vector ngữ cảnh', '512 đặc trưng')],
         [('gate', 'Nối hai vector để tính cổng', 'Cổng học trọng số cho từng chiều của đặc trưng')],
         [('weighted', 'Trộn có trọng số theo từng chiều', 'Chuyển vector hợp nhất đến đầu phân loại ba lớp')]],
        [('local', 'encoder'), ('context', 'encoder'), ('encoder', 'zlocal'), ('encoder', 'zcontext'),
         ('zlocal', 'gate'), ('zcontext', 'gate'), ('gate', 'weighted')]),
    'dino_features': (
        [[('crop', 'Chuẩn hóa ROI', 'Ảnh đầu vào 224 × 224'),
          ('patch', 'Chia patch và tạo token', '196 patch, kèm token đặc biệt')],
         [('encoder', 'Encoder DINOv3 đã tiền huấn luyện', '12 khối Transformer')],
         [('cls', 'Token CLS', 'Vector toàn ảnh, 384 phần tử'),
          ('spatial', 'Trung bình các token patch', '196 × 384 → vector 384 phần tử')],
         [('a', 'Cách đọc 1: dùng riêng CLS', 'Đầu vào 384 chiều'),
          ('b', 'Cách đọc 2: CLS + patch', 'Nối hai vector, 768 chiều')],
         [('predict', 'Huấn luyện bộ phân loại có giám sát', 'Ba lớp vùng nướu')]],
        [('crop', 'patch'), ('patch', 'encoder'), ('encoder', 'cls'), ('encoder', 'spatial'), ('cls', 'a'),
         ('cls', 'b'), ('spatial', 'b'), ('a', 'predict'), ('b', 'predict')]),
    'dino_adaptation': (
        [[('encoder', 'DINOv3 ViT-S/16', 'Cùng khởi tạo tiền huấn luyện, cùng bài toán ba lớp')],
         [('frozen', 'Encoder đóng băng', 'Giữ toàn bộ encoder'),
          ('partial', 'Tinh chỉnh một phần', 'Mở hai block cuối và lớp chuẩn hóa')],
         [('head_a', 'Cập nhật đầu tuyến tính', '384 đặc trưng → 3 lớp'),
          ('head_b', 'Cập nhật cùng đầu tuyến tính', 'Giữ các lớp encoder còn lại')],
         [('eval', 'So sánh cùng giao thức validation', 'Đọc macro-F1 và recall của lớp hiếm')]],
        [('encoder', 'frozen'), ('encoder', 'partial'), ('frozen', 'head_a'), ('partial', 'head_b'),
         ('head_a', 'eval'), ('head_b', 'eval')]),
    'android': (
        [[('input', 'Chụp ảnh hoặc chọn từ thư viện', 'Người dùng chọn một trong hai chế độ')],
         [('health', 'Bệnh răng', 'Sâu răng, cao răng và vùng nướu'),
          ('smile', 'Thẩm mỹ răng', 'Chen chúc và khe thưa')],
         [('infer', 'Chạy các mô hình ONNX trên thiết bị', 'Khôi phục tọa độ khung về ảnh người dùng')],
         [('history', 'Xem kết quả và lịch sử', 'Ảnh và các khung được lưu trong ứng dụng'),
          ('review', 'Đồng ý chia sẻ ca', 'Phòng khám tiếp nhận qua LAN')]],
        [('input', 'health'), ('input', 'smile'), ('health', 'infer'), ('smile', 'infer'), ('infer', 'history'),
         ('history', 'review')]),
    'export': (
        [[('weights', 'Chốt checkpoint và lưu hash', 'Ghi định danh trọng số và kích thước đầu vào')],
         [('fp', 'Xuất ONNX FP32', 'Kiểm tra tương đương với trọng số gốc'),
          ('int', 'Thử lượng tử hóa INT8 tĩnh', 'Hiệu chuẩn bằng ảnh train')],
         [('select', 'So sánh kích thước, số khung và tốc độ CPU', 'Chọn FP32 cho năm mô hình đóng gói')],
         [('app', 'Kiểm chứng trên giả lập', 'Chạy đúng nhóm và lưu ngoại tuyến'),
          ('future', 'Đánh giá trên máy thật', 'Đo độ trễ, kiểm tra camera và ảnh độc lập')]],
        [('weights', 'fp'), ('weights', 'int'), ('fp', 'select'), ('int', 'select'), ('select', 'app'),
         ('app', 'future')]),
    'clinic': (
        [[('local', 'Ứng dụng lưu kết quả trên thiết bị', 'Bệnh nhân chọn ca và đồng ý chia sẻ')],
         [('share', 'Gửi ảnh và vùng đánh dấu qua LAN', 'API mã hóa lại JPEG và bỏ EXIF')],
         [('clinic', 'Phòng khám tiếp nhận', 'Xem ca và ghi phản hồi'),
          ('visit', 'Đề xuất lịch hẹn', 'Ghi nhận lịch cho ca đã chia sẻ')],
         [('track', 'Bệnh nhân theo dõi ca', 'Đọc phản hồi và xác nhận lịch trong ứng dụng')]],
        [('local', 'share'), ('share', 'clinic'), ('clinic', 'visit'), ('visit', 'track')]),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font-dir', type=Path, default=Path('C:/Windows/Fonts'))
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()
    fonts = (ImageFont.truetype(str(args.font_dir / 'arial.ttf'), 40),
             ImageFont.truetype(str(args.font_dir / 'arialbd.ttf'), 46))
    args.output.mkdir(parents=True, exist_ok=True)
    for key, (rows, edges) in DIAGRAMS.items():
        Flowchart(fonts, rows).save(key, edges, args.output)


if __name__ == '__main__':
    main()

# Caro AI: Dual-View Comparison Engine

Dự án xây dựng trò chơi cờ Caro (Gomoku) kích thước $9 \times 9$, thắng khi đạt 4 quân liên tiếp (không chặn hai đầu), hỗ trợ giao diện so sánh song song thời gian thực (Dual-View) giữa hai thuật toán tìm kiếm đối kháng: **Minimax** truyền thống và **Alpha-Beta Pruning**.

Dự án được viết hoàn toàn bằng **Python**, sử dụng thư viện **Pygame** cho phần đồ họa và **NumPy** để tối ưu hóa tính toán trạng thái ma trận bàn cờ.

---

## 1. Cấu trúc thư mục dự án

```text
├── source_code/
│   ├── __init__.py
│   ├── main.py          # File khởi chạy giao diện trò chơi và quản lý luồng game (State Machine)
│   ├── game.py          # Lớp Board biểu diễn trạng thái, sinh nước đi, kiểm tra kết thúc
│   ├── ai.py            # Cài đặt thuật toán Minimax, Alpha-Beta Pruning và hàm Heuristic
│   ├── ui.py            # Quản lý giao diện đồ họa Pygame (Menu, Dual-View, Benchmark)
│   ├── config.py        # Các cấu hình hệ thống (kích thước ô cờ, độ sâu tìm kiếm, ký hiệu)
│   └── benchmark.py     # Script chạy kiểm thử tự động trên 5 kịch bản thiết lập sẵn
├── mssv1_mssv2_mssv3_Report.md # Báo cáo kỹ thuật dự án (Markdown)
├── requirements.txt     # Danh sách thư viện phụ thuộc
└── README.md            # Tài liệu hướng dẫn sử dụng dự án (File này)
```

---

## 2. Hướng dẫn cài đặt và sử dụng

### Yêu cầu hệ thống
*   Python từ phiên bản **3.8** trở lên.

### Các bước cài đặt
1.  Mở terminal tại thư mục gốc của dự án.
2.  Cài đặt các thư viện phụ thuộc thông qua `requirements.txt`:
    ```bash
    pip install -r requirements.txt
    ```

### Cách khởi chạy ứng dụng chơi game
Để bắt đầu chơi game tương tác với giao diện đồ họa Dual-View:
```bash
python source_code/main.py
```

### Cách chạy benchmark thực nghiệm tự động
Để chạy đo đạc hiệu năng của Minimax và Alpha-Beta trên 5 trạng thái mẫu được định cấu hình sẵn ở các độ sâu 1, 2, 3:
```bash
python source_code/benchmark.py
```
*   **Kết quả đầu ra:** Kết quả sẽ được in dạng bảng căn lề chuẩn trên Terminal, đồng thời xuất ra file CSV `benchmark_results.csv` tại thư mục gốc để làm số liệu báo cáo.

---

## 3. Các tính năng nổi bật của ứng dụng

### A. Giao diện song song thời gian thực (Dual-View UI)
*   **Đồng bộ hóa bàn cờ:** Màn hình chơi game chia làm 2 nửa: Minimax bên trái và Alpha-Beta bên phải. Khi người chơi đánh quân X (màu xanh dương) ở một trong hai bên, quân cờ lập tức đồng bộ sang bàn cờ đối diện.
*   **Thống kê thời gian thực:** Ngay dưới mỗi bàn cờ, hệ thống hiển thị chính xác các thông số đo đạc nước đi của AI vừa thực hiện:
    *   *Nodes:* Số lượng trạng thái đã duyệt qua trên cây quyết định.
    *   *Time:* Thời gian chạy tính bằng mili-giây (ms).
    *   *Score:* Điểm số đánh giá tĩnh của thế cờ hiện tại.

### B. Cơ chế kiểm soát nhịp độ trận đấu
*   **Nút AI MOVE (Màu xanh lá cây tươi):** Khi đến lượt máy, AI sẽ không tự động đi mà nút **AI MOVE** sẽ sáng màu xanh lá cây tươi để mời gọi nhấp chuột. AI chỉ thực hiện tính toán nước đi khi người chơi nhấp vào nút này. Điều này giúp người chơi chủ động phân tích các thông số hiệu năng của nước đi trước đó mà không bị cuốn theo nhịp độ của máy.
*   **Hoàn tác (Undo):** Cho phép rút lại nước đi một cách đồng bộ trên cả hai bàn cờ. Nếu máy chưa thực hiện lượt đi, hoàn tác 1 nước đi của người chơi; nếu máy đã đi, hoàn tác cả 2 nước đi (của máy và của người).
*   **Độ sâu tìm kiếm động (Search Depth):** Cho phép chuyển đổi linh hoạt độ sâu tìm kiếm từ `1` đến `4` ngay trong trận đấu bằng các nút bấm số trên thanh tiêu đề.

### C. Màn hình tổng kết hiệu năng (Benchmark Screen)
*   Khi ván đấu kết thúc (Thắng/Thua/Hòa), ứng dụng tự động chuyển sang màn hình tổng kết để so sánh các chỉ số tích lũy của cả ván đấu giữa hai thuật toán:
    *   *Tổng số nước đi đã thực hiện của mỗi bên.*
    *   *Tổng số Node đã duyệt.*
    *   *Thời gian xử lý trung bình cho mỗi nước đi.*
    *   *Tỷ lệ phần trăm giảm thiểu không gian trạng thái* của Alpha-Beta Pruning so với Minimax.
*   Hỗ trợ phím tắt nhanh **`S`** để lưu trữ nhanh ảnh chụp màn hình Pygame vào thư mục `screenshots/`.

---

## 4. Chi tiết cài đặt thuật toán & Tối ưu hóa

### A. Giới hạn vùng sinh nước đi (Chebyshev Distance)
Để giải quyết bài toán bùng nổ tổ hợp trên lưới bàn cờ rộng lớn, thuật toán chỉ sinh nước đi mới tại các ô trống nằm trong bán kính **Chebyshev $\le 2$** (2 ô xung quanh các quân cờ đã được đánh).
*   Giảm hệ số phân nhánh trung bình từ 81 xuống dưới $20 \sim 30$.
*   Được cài đặt trong hàm `get_valid_moves()` của lớp `Board` (`game.py`).

### B. Công thức Heuristic đánh giá trạng thái tĩnh
Điểm số thế cờ của mỗi cửa sổ trượt độ dài 4 ($w$) được phân bổ theo quy tắc:
*   **AI có 4 quân:** $+100,000$ điểm.
*   **Người chơi có 4 quân:** $-100,000$ điểm.
*   **AI có 3 quân + 1 ô trống:** $+1,000$ điểm.
*   **Người chơi có 3 quân + 1 ô trống:** $-2,000$ điểm (phạt nặng hơn để AI ưu tiên chặn đường đối thủ trước).
*   **AI có 2 quân + 2 ô trống:** $+100$ điểm.
*   **Người chơi có 2 quân + 2 ô trống:** $-150$ điểm.
*   **Trường hợp khác:** $0$ điểm.

Tổng điểm của bàn cờ là tổng điểm của mọi cửa sổ trượt độ dài 4 khả dĩ theo 4 hướng: ngang, dọc, chéo chính và chéo phụ.

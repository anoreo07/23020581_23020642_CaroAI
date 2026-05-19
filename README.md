# Caro AI

Đây là mã nguồn trò chơi cờ Caro (9x9, thắng bằng 4 quân liên tiếp) tích hợp giao diện so sánh trực quan thời gian thực (Dual-View Comparison UI) giữa thuật toán **Minimax** và **Alpha-Beta Pruning**.

## 1. Cấu trúc thư mục

- `source_code/`: Thư mục chứa toàn bộ mã nguồn trò chơi.
  - `main.py`: File khởi chạy giao diện trò chơi và quản lý luồng game.
  - `game.py`: Logic bàn cờ, biểu diễn trạng thái, sinh nước đi và kiểm tra kết thúc.
  - `ai.py`: Cài đặt hai thuật toán tìm kiếm Minimax và Alpha-Beta Pruning.
  - `ui.py`: Các thành phần đồ họa Pygame (Màn hình Menu, Chơi game Dual-View, Kết quả Benchmark).
  - `config.py`: Các thông số cấu hình chung.
- `requirements.txt`: Các thư viện cần thiết.
- `mssv1_mssv2_mssv3_Report.md`: Báo cáo kỹ thuật chi tiết.

## 2. Hướng dẫn cài đặt

Bạn cần cài đặt **Python 3.8** trở lên. Mở terminal tại thư mục gốc của dự án và chạy lệnh sau để cài đặt các thư viện phụ thuộc (`numpy` và `pygame`):

```bash
pip install -r requirements.txt
```

## 3. Cách chạy chương trình

Chạy file thực thi chính từ thư mục gốc của dự án:

```bash
python source_code/main.py
```

## 4. Luồng vận hành & Các tính năng giao diện

Chương trình sẽ hoạt động qua 3 màn hình trạng thái (State Machine):

### A. Màn hình Menu chính (Main Menu)
*   Hiển thị tiêu đề game và 2 nút tương tác có hiệu ứng hover:
    *   **PLAY GAME**: Bắt đầu màn hình so sánh thời gian thực.
    *   **EXIT**: Thoát chương trình.

### B. Màn hình Chơi Game (Dual-View Screen)
*   **Giao diện chia đôi**:
    *   Bên trái là bàn cờ điều phối bởi thuật toán **Minimax**.
    *   Bên phải là bàn cờ điều phối bởi thuật toán **Alpha-Beta Pruning**.
*   **Đồng bộ hóa**: Khi bạn nhấp chuột trái đặt quân X màu xanh ở bất kỳ bàn cờ nào, bàn cờ còn lại sẽ tự động đồng bộ hóa quân cờ đó ngay lập tức. Cả hai AI sẽ chạy song song trên bàn cờ của mình và thực hiện nước đi O màu đỏ phản hồi cùng lúc.
*   **Thống kê thời gian thực**: Bên dưới mỗi bàn cờ hiển thị tức thời các chỉ số đo đạc của nước đi vừa rồi:
    *   *Nodes*: Số trạng thái AI đã duyệt qua.
    *   *Time*: Thời gian xử lý tính bằng mili-giây (ms).
    *   *Score*: Điểm đánh giá thế cờ hiện tại.
*   **Thanh điều khiển phía dưới**:
    *   **RESET**: Làm mới trò chơi, thiết lập lại trạng thái 2 bàn cờ từ đầu.
    *   **UNDO**: Quay lại 1 lượt chơi. Nếu AI chưa đi, hoàn tác 1 nước đi của người; nếu AI đã đi, hoàn tác cả 2 nước đi của người và máy trên cả 2 bàn cờ.
    *   **AI MOVE (Nút màu xanh lá cây)**: Kích hoạt nước đi của máy. Sau khi người chơi đánh quân X, AI sẽ chưa đi ngay mà nút **AI MOVE** sẽ sáng màu xanh lá cây tươi. Chỉ khi bạn nhấn vào nút này, AI mới tính toán và thực hiện nước đi O phản hồi trên cả 2 bàn cờ.
    *   **Search Depth (1 - 4)**: Nhấn các nút số `1`, `2`, `3`, `4` để thay đổi độ sâu tìm kiếm trực tiếp.

### C. Màn hình Benchmark kết quả (Benchmark Screen)
*   Khi ván đấu kết thúc (Hòa hoặc có người thắng), game tự động chuyển sang màn hình này.
*   Hiển thị một bảng so sánh tổng kết hiệu năng của cả ván đấu vừa diễn ra:
    *   *Tổng số nước đi đã thực hiện*.
    *   *Tổng số Node đã duyệt* qua của mỗi thuật toán.
    *   *Thời gian phản hồi trung bình* mỗi lượt.
    *   *Hiệu suất cắt tỉa* (phần trăm số node Alpha-Beta giảm được so với Minimax).
*   Nhấn **PLAY AGAIN** để bắt đầu ván mới hoặc **MAIN MENU** để quay lại màn hình chính.

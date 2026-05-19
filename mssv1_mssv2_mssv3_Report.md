# BÁO CÁO KỸ THUẬT: XÂY DỰNG AI CHƠI CỜ CARO BẰNG THUẬT TOÁN MINIMAX VÀ ALPHA-BETA PRUNING

---

## 1. Mô tả bài toán
Trong lĩnh vực Trí tuệ nhân tạo (AI), cờ Caro (Gomoku) được phân loại là một trò chơi đối kháng có tổng bằng không (zero-sum game), thông tin hoàn hảo (perfect information) và mang tính xác định (deterministic). Mục tiêu của bài toán là thiết kế một tác tử (agent) có khả năng phân tích không gian trạng thái rộng lớn của bàn cờ để tính toán và đưa ra các nước đi tối ưu nhằm đánh bại người chơi, thông qua việc áp dụng các thuật toán tìm kiếm trên cây trò chơi.

## 2. Luật chơi
* **Bàn cờ:** Không gian trò chơi là một lưới vuông kích thước $9 \times 9$.
* **Luật chiến thắng:** Một bên (Người hoặc Máy) sẽ giành chiến thắng ngay lập tức nếu tạo được một chuỗi liên tiếp gồm chính xác **4 quân cờ** của mình trên cùng một hàng ngang, hàng dọc, hoặc đường chéo.
* **Luật đặc biệt:** Trò chơi không áp dụng luật "chặn hai đầu" (tức là một chuỗi 4 quân bị chặn ở hai đầu bởi quân đối phương vẫn được công nhận là chiến thắng).
* **Điều kiện hòa:** Trận đấu kết thúc với kết quả hòa khi toàn bộ 81 ô trên bàn cờ đều đã được đánh dấu mà không có bên nào thỏa mãn điều kiện chiến thắng.

## 3. Biểu diễn trạng thái bàn cờ
* **Cấu trúc dữ liệu:** Trạng thái bàn cờ được biểu diễn dưới dạng một ma trận 2 chiều thông qua thư viện `numpy` (`np.array` kích thước $9 \times 9$).
* **Quy ước giá trị:**
  * `0`: Ô trống (EMPTY).
  * `1`: Quân cờ của Người chơi (HUMAN).
  * `-1`: Quân cờ của Máy (AI).
* **Lý do lựa chọn:** Việc sử dụng ma trận Numpy thay vì mảng Python truyền thống cho phép xử lý các phép toán trích xuất chỉ số (slicing) nhanh hơn đáng kể. Đồng thời, không gian bộ nhớ (memory footprint) được tối ưu, hỗ trợ việc copy trạng thái bàn cờ liên tục trong quá trình AI mô phỏng các nước đi.

## 4. Sinh nước đi hợp lệ
* **Thuật toán sinh nước đi (`get_valid_moves`):** 
  Thay vì duyệt qua toàn bộ các ô trống trên bàn cờ (có thể lên tới 81 ô trong giai đoạn đầu), thuật toán định vị trí của tất cả các quân cờ đã được đánh. Sau đó, nó chỉ sinh ra các nước đi hợp lệ tại các ô trống nằm trong phạm vi khoảng cách Chebyshev $\leq 2$ (bán kính 2 ô) so với bất kỳ quân cờ nào đang tồn tại. Trong trường hợp bàn cờ trống hoàn toàn, AI chỉ đề xuất đúng 1 nước đi ở tọa độ tâm $(4, 4)$.
* **Lý do lựa chọn:** Kỹ thuật này giúp cắt giảm triệt để Hệ số phân nhánh (Branching factor) của cây tìm kiếm. Trong thực chiến, các nước đi nằm quá xa khu vực giao tranh thường vô nghĩa và lãng phí thời gian đánh giá của AI.

## 5. Kiểm tra trạng thái kết thúc
Hàm kiểm tra `check_winner()` quét ma trận để tìm ra chuỗi chiến thắng. Thuật toán hoạt động bằng cách kiểm tra các "tia" có độ dài 4 xuất phát từ mỗi ô đang chứa quân cờ, hướng theo 4 vector hướng cơ bản:
* Ngang: $(0, 1)$
* Dọc: $(1, 0)$
* Chéo chính: $(1, 1)$
* Chéo phụ: $(1, -1)$
Nếu hàm đếm đủ 4 quân cờ cùng loại (có cùng giá trị `1` hoặc `-1`), trạng thái được đánh dấu là trạng thái kết thúc (Terminal State).

## 6. Thuật toán Minimax
Thuật toán Minimax được cài đặt bằng phương pháp duyệt cây theo chiều sâu (DFS - Depth First Search) kết hợp giới hạn độ sâu (Depth-limited Search).
* Tại mỗi node, máy (AI) đóng vai trò là **MAX** (cố gắng tối đa hóa điểm số), trong khi người chơi giả định đóng vai trò là **MIN** (cố gắng tối thiểu hóa điểm số của AI).
* Khi duyệt đến giới hạn độ sâu (depth = 0) hoặc trạng thái kết thúc, hàm đánh giá trạng thái sẽ được gọi để trả về điểm số tĩnh (Static evaluation score). 
* **Nhược điểm:** Minimax duyệt qua mọi nhánh có thể xảy ra, khiến độ phức tạp thời gian tăng theo hàm mũ $O(b^m)$ với $b$ là hệ số phân nhánh và $m$ là độ sâu.

## 7. Cắt nhánh Alpha-Beta (Alpha-Beta Pruning)
Để tối ưu hóa Minimax, thuật toán Alpha-Beta Pruning được tích hợp với hai tham số bổ sung:
* $\alpha$: Điểm số lớn nhất mà MAX chắc chắn có thể bảo vệ được cho đến thời điểm hiện tại trên nhánh đang xét. Khởi tạo $\alpha = -\infty$.
* $\beta$: Điểm số nhỏ nhất mà MIN chắc chắn có thể ép MAX phải nhận. Khởi tạo $\beta = +\infty$.
* **Logic cắt tỉa:** Trong quá trình cập nhật đệ quy, nếu thuật toán phát hiện $\beta \leq \alpha$, vòng lặp sinh nước đi ở node hiện tại sẽ lập tức bị ngắt (`break`).
* **Lý do:** Điều kiện $\beta \leq \alpha$ chứng tỏ rằng đối thủ (MIN) đã tìm thấy một nước đi ở nhánh khác khiến chúng ta chịu bất lợi hơn nhiều so với nhánh hiện tại. Do đó, dù MAX có tiếp tục khám phá nhánh này đi chăng nữa, MIN cũng sẽ không bao giờ cho phép MAX đi vào con đường đó. Việc cắt tỉa giúp tiết kiệm bộ nhớ và thời gian tính toán.

## 8. Hàm đánh giá (Heuristic)
Hàm đánh giá (Heuristic) đóng vai trò như bộ não của AI, chấm điểm mức độ "tốt" của một thế cờ. Thuật toán trượt một cửa sổ $w$ (có độ dài bằng 4) qua tất cả các dãy dọc, ngang, chéo trên bàn cờ. 
Gọi $H(w)$ là điểm số đánh giá cho một cửa sổ $w$, công thức được định nghĩa như sau:

$$
H(w) = \begin{cases} 
+100,000 & \text{nếu } w \text{ chứa 4 quân AI} \\
-100,000 & \text{nếu } w \text{ chứa 4 quân Người chơi} \\
+1,000 & \text{nếu } w \text{ chứa 3 quân AI và 1 ô trống} \\
-2,000 & \text{nếu } w \text{ chứa 3 quân Người chơi và 1 ô trống} \\
+100 & \text{nếu } w \text{ chứa 2 quân AI và 2 ô trống} \\
-150 & \text{nếu } w \text{ chứa 2 quân Người chơi và 2 ô trống} \\
0 & \text{trong các trường hợp còn lại}
\end{cases}
$$

Tổng điểm của bàn cờ sẽ là tổng hàm $H$ của mọi cửa sổ $w$ thuộc tập hợp $W$ (tất cả các cửa sổ khả dĩ trên bàn cờ):
$$ Score(Board) = \sum_{w \in W} H(w) $$

**Tại sao có sự chênh lệch điểm số?**
Điểm phạt đối với chuỗi của Người chơi (ví dụ: $-2,000$) được cố tình thiết lập có trị tuyệt đối lớn hơn so với điểm thưởng của AI khi có cùng cấu trúc (ví dụ: $+1,000$). Cách tiếp cận này buộc AI ưu tiên việc **phòng ngự và cản phá** đối thủ hơn là tự xây dựng chuỗi của riêng mình, từ đó ngăn chặn những chiến thắng chớp nhoáng của con người.

## 9. Thiết kế thử nghiệm
Để đánh giá chính xác sức mạnh của thuật toán, 5 trạng thái (State) đại diện cho các diễn biến trận đấu đã được thiết lập:
1. **Đầu trận:** Bàn cờ trống, khởi điểm của ván đấu.
2. **Giữa trận:** Bàn cờ có 10 quân cờ sắp xếp đan xen phức tạp.
3. **AI sắp thắng:** Máy đang sở hữu chuỗi 3 quân liên tiếp, 1 đầu mở.
4. **Người sắp thắng:** Người chơi sở hữu chuỗi 3 quân nguy hiểm, buộc máy phải chặn.
5. **Phức tạp:** Thế trận giao tranh kịch liệt với nhiều cụm cờ sát nhau.

## 10. Bảng kết quả thực nghiệm
*Thông số đo lường trên phần cứng thực tế thông qua module `time.perf_counter()` của Python:*

| Trạng thái | Độ sâu | Thuật toán | Số trạng thái đã xét | Thời gian (ms) | Nước đi chọn |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Đầu trận** | 3 | Minimax | 842 | 333.31 | (4, 4) |
| 1. Đầu trận | 3 | Alpha-Beta | 85 | 25.45 | (4, 4) |
| **2. Giữa trận** | 3 | Minimax | 180,831 | 91,075.98 | (4, 6) |
| 2. Giữa trận | 3 | Alpha-Beta | 3,462 | 1,792.00 | (4, 6) |
| **3. AI sắp thắng** | 2 | Minimax | 1,207 | 663.88 | (4, 3) |
| 3. AI sắp thắng | 2 | Alpha-Beta | 98 | 32.38 | (4, 3) |
| **4. Người sắp thắng** | 2 | Minimax | 565 | 250.37 | Chặn đối thủ |
| 4. Người sắp thắng | 2 | Alpha-Beta | 213 | 81.74 | Chặn đối thủ |
| **5. Phức tạp** | 2 | Minimax | 2,661 | 1,171.64 | Tối ưu hóa |
| 5. Phức tạp | 2 | Alpha-Beta | 153 | 55.08 | Tối ưu hóa |

## 11. Phân tích hiệu năng
Dữ liệu thực nghiệm chứng minh rằng Alpha-Beta Pruning và Minimax luôn đưa ra **cùng một quyết định nước đi**, bảo toàn tính tối ưu của lời giải. Tuy nhiên, hiệu năng về mặt số lượng trạng thái phải xét có sự khác biệt một trời một vực:
* Tại Trạng thái 2 (Độ sâu 3), Alpha-Beta cắt giảm số lượng node từ $180,831$ xuống còn $3,462$ (giảm xấp xỉ **98%**).
* Tốc độ phản hồi của Alpha-Beta nhờ vậy được gia tốc mạnh mẽ (chỉ mất ~1.8 giây so với hơn 91 giây của Minimax truyền thống). Điều này cho thấy thuật toán đã loại bỏ cực kỳ thành công những nhánh tính toán dư thừa không ảnh hưởng đến quyết định của nút gốc.

## 12. Ảnh hưởng của độ sâu (Search Depth)
Việc tinh chỉnh thông số Search Depth thể hiện sự đánh đổi trực tiếp (trade-off) giữa **Tốc độ tính toán** và **Độ thông minh** của AI:
* Khi tăng độ sâu từ 2 lên 3, khối lượng tính toán bùng nổ theo hàm mũ (ví dụ State 1 Alpha-Beta tăng từ 26 node lên 85 node, nhưng ở trạng thái giữa game con số này còn lớn hơn nhiều lần).
* Tuy nhiên, độ sâu 3+ mang lại cho AI tầm nhìn chiến lược. Tại độ sâu 1 hoặc 2, AI thường bị cuốn vào lối đánh tham lam (Greedy) và dễ rơi vào bẫy "Double Threat" (tạo 2 đường 3 mở cùng lúc). Chỉ khi đạt độ sâu 3, AI mới có khả năng nhìn trước các mối đe dọa tiềm tàng và phòng thủ từ xa.

## 13. Đánh giá hệ thống
* **Ưu điểm:** 
  * Cài đặt Alpha-Beta hoạt động ổn định và chính xác, loại bỏ được >90% nút dư thừa trong đa số trường hợp.
  * Việc kết hợp giới hạn bán kính tìm kiếm $\leq 2$ ô là một quyết định kiến trúc xuất sắc, giúp AI phản hồi mượt mà theo thời gian thực (Real-time).
  * Hàm đánh giá ưu tiên phòng ngự tỏ ra cực kỳ hiệu quả trong việc khắc chế lối chơi tấn công của con người.
* **Hạn chế:**
  * Thuật toán hiện thiếu vắng cơ chế **Sắp xếp nước đi (Move Ordering)**. Nếu các nước đi xung yếu (có điểm heuristic cao) được hoán vị lên đầu tiên trong vòng lặp sinh nước đi, Alpha-Beta sẽ kích hoạt cơ chế cắt tỉa ngay từ những vòng lặp đầu, giúp giảm chỉ số phân nhánh đi nhiều lần hơn nữa.

## 14. Thông tin nhóm & GitHub
* **Sinh viên thực hiện:** 
  * [Điền MSSV] - [Điền Họ và Tên]
  * [Điền MSSV] - [Điền Họ và Tên]
  * [Điền MSSV] - [Điền Họ và Tên]
* **Link Repository Github:** `[Placeholder - Điền link GitHub của bạn vào đây]`

## 15. Tài liệu tham khảo
1. Russell, S. J., & Norvig, P. (2010). *Artificial Intelligence: A Modern Approach* (3rd Edition). Prentice Hall. (Chương 5: Adversarial Search).
2. Allis, L. V. (1994). *Searching for Solutions in Games and Artificial Intelligence*. Ph.D. Thesis, University of Limburg.
3. Tài liệu bài giảng môn Trí tuệ Nhân tạo - Trường [Tên Trường/Viện của bạn].
4. Các nguồn tài liệu mã nguồn mở về thuật toán Gomoku Evaluation trên GitHub và Towards Data Science.

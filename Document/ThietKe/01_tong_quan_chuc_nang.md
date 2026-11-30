# 01 — Tổng quan & Chức năng

## 1. Bài toán

Mỗi kỳ thi, phòng khảo thí phải xếp hàng chục đến hàng trăm môn vào các ca thi sao cho **không sinh viên nào phải thi hai môn cùng lúc**, dùng càng ít ca càng tốt, và mỗi ca đủ phòng cho sinh viên. Làm bằng tay trên Excel dễ sót trùng lịch và phải làm lại từ đầu mỗi khi dữ liệu thay đổi.

**ExamGraph** mô hình hóa bài toán thành **tô màu đồ thị**: mỗi môn là một đỉnh, hai môn có chung sinh viên thì nối một cạnh, mỗi màu là một ca thi. Ứng dụng tự cài đặt Welsh–Powell và DSATUR, trực quan hóa từng bước chạy, cho người dùng tự xếp thử có kiểm tra và gợi ý, rồi xuất lịch thi hoàn chỉnh.

## 2. Người dùng

| Người dùng | Nhu cầu chính |
| :--- | :--- |
| **Cán bộ khảo thí** (người xếp lịch) | Nạp dữ liệu, thiết lập kỳ thi, chạy thuật toán, kiểm tra và chỉnh lịch, xuất Excel |
| **Sinh viên** | Tra cứu lịch thi của mình theo MSSV, đưa lịch vào điện thoại |
| **Người học / người chấm đồ án** | Xem thuật toán chạy từng bước, so sánh hai thuật toán, hiểu vì sao lịch hợp lệ |

Ứng dụng **không có đăng nhập** (xem lý do ở file 06).

## 3. Tám trang của ứng dụng

| # | Trang | Mục đích | Chức năng |
| :---: | :--- | :--- | :--- |
| 1 | Tổng quan | Nhìn nhanh bộ dữ liệu và quy trình 4 bước, bắt đầu xếp lịch | — |
| 2 | Dữ liệu | Đưa bài toán vào hệ thống | F01, F10 |
| 3 | Thiết lập | Khai báo ca, giờ, phòng, giới hạn K, khóa ca | F11 |
| 4 | Đồ thị & Mô phỏng | Xem mô hình đồ thị và thuật toán chạy từng bước | F02, F03, F04, F06, F07, F13 |
| 5 | Tự xếp lịch | Tự xếp như chơi Sudoku, có kiểm tra và gợi ý | F12 |
| 6 | So sánh | Đánh giá hai thuật toán bằng số liệu | F08, F14 |
| 7 | Lịch thi | Lịch hoàn chỉnh có phòng, chỉnh tay, tra cứu, xuất file | F05, F09, F15 |
| 8 | Hướng dẫn | Cách dùng ứng dụng | — |

## 4. Mười lăm chức năng theo nhóm

### 4.1. Đưa dữ liệu vào
- **F01 – Nhập dữ liệu Excel/CSV:** tải file đăng ký thi và danh sách phòng, xem trước, báo lỗi theo dòng, tự bỏ dòng trùng.
- **F10 – Tạo bài toán:** chọn 1 trong 4 bộ dữ liệu (Nhỏ, Vừa, Lớn, Bẫy) hoặc sinh ngẫu nhiên theo số môn, số sinh viên, mức xung đột.
- **F11 – Thiết lập kỳ thi:** số ca/ngày, giờ từng ca, số ca tối đa K, phòng và sức chứa, khóa môn vào ca cố định.

### 4.2. Mô hình & Thuật toán
- **F02 – Dựng đồ thị xung đột:** đỉnh, cạnh, trọng số (số SV chung), bậc, mật độ.
- **F03 – Thành phần liên thông (BFS):** tìm các cụm môn độc lập, có thể thi song song.
- **F04 – Tô màu Welsh–Powell & DSATUR:** xếp ca không trùng, ghi nhật ký từng bước.
- **F05 – Phân phòng theo sức chứa:** xếp môn vào phòng trong từng ca, cảnh báo thiếu phòng.

### 4.3. Trực quan hóa
- **F06 – Đồ thị tương tác:** phóng to, kéo đỉnh, bấm xem chi tiết môn và cạnh.
- **F07 – Mô phỏng từng bước:** phát lại thuật toán, bảng Bậc / $d_{sat}$ / Màu, lời giải thích từng bước.
- **F13 – "Vì sao không thể ít ca hơn?":** tìm và tô nổi nhóm môn đôi một trùng sinh viên (clique), cho biết lịch đã tối ưu hay chưa.

### 4.4. Tương tác & Đánh giá
- **F12 – Tự xếp lịch:** kéo thả môn vào ca; Kiểm tra; trả lời "xếp được trong K ca không"; Gợi ý bước tiếp theo.
- **F08 – So sánh thuật toán:** số ca, thời gian chạy, số phòng của hai thuật toán; phần "Vì sao không chọn cách khác".
- **F14 – Thử nhiều thứ tự ngẫu nhiên:** biểu đồ phân bố số ca khi tô theo 100 thứ tự ngẫu nhiên.

### 4.5. Kết quả lịch thi
- **F09 – Thời khóa biểu thi:** lưới Ngày × Ca × Phòng, kéo đổi ca có kiểm tra trùng, tra cứu MSSV, xuất Excel.
- **F15 – Xuất lịch cá nhân `.ics` + mã QR:** đưa lịch thi vào Google Calendar/điện thoại.

Chi tiết từng chức năng: thư mục [`chuc_nang/`](chuc_nang/README.md).

## 5. Đáp ứng lưu ý cuối kỳ của giảng viên

| Yêu cầu | Cách đáp ứng |
| :--- | :--- |
| Không nộp nhiều code, ưu tiên trực quan hóa | Đầu tư F06, F07, F13; báo cáo dùng lưu đồ và mã giả, chỉ chèn đoạn code lõi ngắn |
| Hình ảnh minh họa rõ ràng | Đồ thị tô màu theo ca, bảng $d_{sat}$ từng bước, biểu đồ so sánh |
| Tham khảo ứng dụng thực tế, thêm chức năng thực tế | Khóa ca, cảnh báo thiếu phòng, cảnh báo thi dồn, chỉnh tay có kiểm tra, tra cứu MSSV, xuất Excel và `.ics` |
| Phản biện "vì sao không chọn trường hợp khác" | F08 (mục "Vì sao không chọn cách khác"), F14, F13, bộ dữ liệu Bẫy |
| Tạo trò chơi (gợi ý Sudoku) | F10 |
| Kiểm tra trò chơi | F12 – Kiểm tra; F09 – kiểm tra khi đổi ca |
| Màn chơi giải được không | F12 – Xếp được trong K ca (Được / Không / Chưa kết luận), F13 |
| Gợi ý bước tiếp theo | F12 – Gợi ý (một bước DSATUR trên lịch đang xếp), F07 |

## 6. Ngoài phạm vi

- Không xếp thời khóa biểu học, không xếp giám thị (có thể là hướng phát triển).
- Không có tài khoản, phân quyền.
- Không tối ưu hóa đa mục tiêu (ví dụ vừa ít ca vừa giãn cách tối ưu); giãn cách chỉ ở mức cảnh báo.
- Không dùng dữ liệu sinh viên thật trên GitHub và bản deploy.

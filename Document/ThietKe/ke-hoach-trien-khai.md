

# KẾ HOẠCH TRIỂN KHAI & PHÂN CÔNG ĐỒ ÁN LÝ THUYẾT ĐỒ THỊ

* **Tên đề tài:** Ứng dụng Xếp lịch thi tập trung cho sinh viên bằng thuật toán tô màu đồ thị (Welsh-Powell & DSATUR).
* **Môn học:** 2511COMP170105 - Lý thuyết đồ thị và Ứng dụng.
* **Thời hạn nộp:** Chậm nhất trước buổi thuyết trình cuối kỳ **03 ngày**.
* **Tech Stack đã chốt:**
  * **Backend:** Python + FastAPI.
  * **Frontend:** React + TypeScript + Vite + TailwindCSS + Thư viện vẽ đồ thị `Cytoscape.js`.
  * **Database:** SQLite (gọn nhẹ, không cần cài đặt môi trường phức tạp; sẵn sàng mở rộng PostgreSQL nếu cần).

---

## 1. MỤC TIÊU CỐT LÕI CỦA DỰ ÁN
1. **Toán học & Thuật toán:** Tự cài đặt từ đầu (Zero-library coloring) 2 thuật toán **Welsh-Powell** và **DSATUR**, kết hợp **BFS** (tìm thành phần liên thông) và thuật toán phân bổ phòng thi **(First-Fit Decreasing)** có ràng buộc sức chứa **(Bin Packing Problem)**.
2. **Sản phẩm Web:**
   * Trực quan hóa đồ thị xung đột môn học.
   * Chế độ **Mô phỏng từng bước (Step-by-step)** có animation đổi màu và giải thích chỉ số $d_{sat}$.
   * Dashboard so sánh đối kháng hiệu năng & số ca thi (Benchmark).
   * Xuất thời khóa biểu thi dạng lưới (Timetable) và file Excel.
3. **Báo cáo & Bảo vệ:** Báo cáo Word chuẩn 100% format HCMUE, video demo gắn QR Code ở đầu các chương và vượt qua vòng hỏi thi Q&A (tránh rủi ro bị 0 điểm).

---

## 2. PHÂN CÔNG NHIỆM VỤ THÀNH VIÊN (TEAM ASSIGNMENT)

*(Bảng này được thiết kế đúng format để đưa thẳng vào Trang v của Báo cáo cuối kỳ)*

| STT | Thành viên & Vai trò | Nhiệm vụ kỹ thuật chính (Code/System) | Nhiệm vụ báo cáo & Sản phẩm bàn giao |
| :---: | :--- | :--- | :--- |
| **1** | **Quân**<br/>*(Nhóm trưởng / Lead Backend)* | - Thiết kế kiến trúc Backend (FastAPI) & CSDL SQLite.<br/>- Tự cài đặt **Core Thuật toán**: Welsh-Powell, DSATUR (lưu vết log từng bước `step_by_step`), BFS tìm TPLT.<br/>- Xử lý logic gán phòng thi theo sức chứa.<br/>- Viết các RESTful API endpoints.<br/>- Chủ trì review code thuật toán cho cả nhóm để chuẩn bị Q&A. | - Viết Chương 3 (Đề xuất mô hình toán học & lưu đồ xử lý).<br/>- Phụ trách mã nguồn thư mục `Source/backend`. |
| **2** | **Huy**<br/>*(Frontend Core / Visualization)* | - Khởi tạo dự án Vite + React + TS + TailwindCSS.<br/>- Tích hợp thư viện **Cytoscape.js** dựng đồ thị tương tác (zoom, pan, drag node).<br/>- Code **Trình mô phỏng từng bước** (Controller: Play, Pause, Next Step, Back Step, đổi tốc độ).<br/>- Hiệu ứng phát sáng đỉnh đang xét, cạnh xung đột và đổi màu nút theo thời gian thực. | - Viết mục *4.1.1. Công cụ Frontend & Thư viện đồ họa* trong Báo cáo.<br/>- Đảm bảo tính mượt mà khi demo trực quan. |
| **3** | **Nhật**<br/>*(Frontend UI/UX & Features)* | - Thiết kế Layout & Giao diện hiện đại (Sidebar, Header, Tabs).<br/>- Làm màn hình **Dashboard So sánh Benchmark** (biểu đồ Chart.js/Recharts: so sánh số ca thi, thời gian chạy ms).<br/>- Làm màn hình **Thời khóa biểu thi (Timetable Matrix)** theo Ngày/Ca và chức năng tra cứu theo MSSV.<br/>- Xử lý Upload file Excel và nút Export Lịch thi. | - Chụp toàn bộ ảnh giao diện Web đưa vào mục *4.2. Thực nghiệm chương trình* trong Báo cáo.<br/>- Hỗ trợ viết Slide thuyết trình (`.pptx`). |
| **4** | **Hiếu**<br/>*(Backend Support & Data / Testing)* | - Viết script sinh dữ liệu mẫu (.xlsx/JSON): Tạo 4 bộ dataset (Nhỏ 10 môn, Vừa 40 môn, Lớn 150 môn, và **Bộ dữ liệu bẫy** khiến Welsh-Powell tốn nhiều màu hơn DSATUR).<br/>- Viết module đọc/ghi Excel bằng `pandas`/`openpyxl` kết nối vào FastAPI.<br/>- Viết Unit Test kiểm thử tính đúng đắn (Zero-Conflict).<br/>- Đóng gói file chạy 1-click (`run_app.bat` / Docker) cho thư mục `Release`. | - Thống kê số liệu thực nghiệm, lập bảng so sánh Benchmark đưa vào Báo cáo (Bảng 4.2).<br/>- Quản lý thư mục `Release/`. |
| **5** | **Vinh**<br/>*(Documentation Lead & Media)* | - Phụ trách toàn diện **File Báo cáo Word**: canh lề (3-3.5-3.5-2), font Times New Roman 13pt, dãn dòng 1.5, trích dẫn IEEE.<br/>- Viết nội dung: Mở đầu, Chương 1 (10 Định nghĩa + thuật toán lý thuyết), Chương 2 (Thực tế bài toán), Chương 5 (Kết luận).<br/>- Vẽ các **Lưu đồ thuật toán (Flowcharts)** trên Draw.io.<br/>- Viết File Hướng dẫn sử dụng (HDSD).<br/>- Soạn kịch bản, quay & dựng **Video thuyết trình của nhóm**, tạo mã QR dán vào Báo cáo. | - Hoàn thiện toàn bộ thư mục `Document/` (File Word, Slide PPT, File HDSD, Video MP4).<br/>- Giám sát tiến độ nộp bài đúng hạn. |

---

## 3. LỘ TRÌNH TRIỂN KHAI (5 TUẦN)

```mermaid
flowchart LR
    W1["Tuần 1: Chốt mô hình<br/>& Viết Lý thuyết"] --> W2["Tuần 2: Code Core Thuật toán<br/>& Sinh dữ liệu mẫu"]
    W2 --> W3["Tuần 3: Ghép Web UI<br/>& Trực quan hóa Cytoscape"]
    W3 --> W4["Tuần 4: Đo Benchmark<br/>& Hoàn thiện Báo cáo Word"]
    W4 --> W5["Tuần 5: Quay Video<br/>Luyện Q&A & Nộp bài"]
```

* **Tuần 1 (Phân tích & Khung tài liệu):**
  * Quân chốt cấu trúc dữ liệu đồ thị; Vinh lập khung file Word, viết Mở đầu & Chương 1; Hiếu lên mẫu cấu trúc file Excel đầu vào.
* **Tuần 2 (Core Algorithm & Dataset):**
  * Quân code xong Welsh-Powell + DSATUR + Trả về log từng bước (JSON); Hiếu sinh xong 4 bộ dataset; Huy dựng khung React + Cytoscape cơ bản.
* **Tuần 3 (Tích hợp Web hoàn chỉnh):**
  * Ghép API giữa FastAPI và React; Huy hoàn thiện hiệu ứng Step-by-step; Nhật hoàn thiện giao diện Dashboard, Timetable, Import/Export Excel.
* **Tuần 4 (Thực nghiệm & Hoàn thiện văn bản):**
  * Hiếu chạy benchmark lấy bảng số liệu; Nhật chụp ảnh giao diện; Vinh hoàn thiện toàn bộ Báo cáo Word và viết HDSD; Hiếu đóng gói thư mục `Release`.
* **Tuần 5 (Truyền thông & Vấn đáp):**
  * Vinh dựng Video, lấy link YouTube gắn mã QR vào Báo cáo; Cả nhóm họp trực tuyến/trực tiếp, **chỉ vào từng dòng code thuật toán để giải thích chéo nhau** (đảm bảo ai cũng hiểu để bảo vệ). Nộp bài trước hạn 3 ngày.

---

## 4. QUY CÁCH NỘP BÀI & CÁC LƯU Ý SỐNG CÒN

> [!CAUTION]
> **ĐIỀU KIỆN TIÊN QUYẾT ĐỂ KHÔNG BỊ 0 ĐIỂM (THEO QUY ĐỊNH CỦA KHOA):**
> 1. **Tuyệt đối không dùng thư viện tô màu có sẵn:** Mọi logic của Welsh-Powell và DSATUR phải do Quân tự viết bằng code Python thuần.
> 2. **Hiểu sâu từng dòng code:** Giảng viên sẽ chỉ bất kỳ thành viên nào (kể cả bạn làm UI hay làm Word) giải thích một đoạn code thuật toán. Tất cả 5 thành viên đều phải hiểu nguyên lý $d_{sat}$ và luồng chạy của thuật toán!

### Quy cách đóng gói Link nộp bài (Google Drive / GitHub)
Link nộp bài bắt buộc phải có đúng **3 thư mục**:
1. `Document/`:
   * File Báo cáo định dạng Word (`.docx`) chuẩn font Times New Roman 13pt, dãn dòng 1.5, lề: trên 3cm, dưới 3.5cm, trái 3.5cm, phải 2cm.
   * File Slide thuyết trình (`.pptx`).
   * File Hướng dẫn sử dụng (`.pdf` hoặc `.docx`).
   * File Video thuyết trình của nhóm (`.mp4`).
2. `Source/`: Chứa toàn bộ mã nguồn sạch của Backend (Python) và Frontend (React Vite).
3. `Release/`:
   * Chứa file thực thi 1-click `run_app.bat` (tự khởi động Backend & mở trình duyệt Web cục bộ).
   * Kèm file text ghi link Web đã được deploy online (Render/Vercel) để thầy cô có thể bấm vào test ngay.

---

## 5. TIÊU CHÍ BỔ SUNG CHO SẢN PHẨM & BẢN WORD (THEO LƯU Ý CUỐI KỲ)

### 5.1. Nâng cấp Sản phẩm thực tế, Trực quan hóa & Phản biện học thuật
1. **Ưu tiên trực quan hóa, tránh code rườm rà:**
   * Giữ mã nguồn gọn, sạch, dễ giải thích từng dòng khi vấn đáp Q&A; không ôm đồm hạ tầng phức tạp làm lu mờ trọng tâm thuật toán.
   * Tập trung tối đa vào **trực quan hóa đồ thị xung đột (`Cytoscape.js`)**, ảnh minh họa rõ ràng và chế độ mô phỏng `Step-by-step` thể hiện trực tiếp đỉnh đang xét, cạnh xung đột và biến thiên chỉ số $d_{sat}$.
2. **Thêm các chức năng gắn với nghiệp vụ thực tế (Phòng Khảo thí / Đào tạo):**
   * **Khóa ca cố định:** Cho phép chỉ định trước một số môn thi đặc thù phải rơi vào ca/ngày cố định trước khi chạy tô màu.
   * **Cảnh báo quá tải & thiếu phòng thi:** Đối chiếu tổng thí sinh của từng ca với tổng sức chứa phòng hiện có; cảnh báo và gợi ý tách ca hoặc phân bổ lại phòng nếu vượt tải.
   * **Chỉnh sửa thủ công & kiểm tra xung đột tức thì:** Cho phép đổi ca/đổi phòng trực tiếp trên thời khóa biểu và kiểm tra điều kiện *Zero-Conflict* ngay lập tức.
   * **Giãn cách ca thi:** Hạn chế hoặc cảnh báo tình trạng một sinh viên phải thi nhiều môn liên tiếp trong cùng một buổi/ngày.
3. **Áp dụng tư duy hoàn thiện sản phẩm 4 bước (tham chiếu gợi ý Sudoku của giảng viên):**
   * *(Ghi chú: Nếu làm ứng dụng Sudoku cần đủ 4 chức năng: tạo trò chơi, kiểm tra trò chơi, kiểm tra màn chơi giải được không và gợi ý các bước giải tiếp theo. Với đề tài **Xếp lịch thi**, nhóm ánh xạ tương đương 4 lớp chức năng sau):*
     1. **Tạo bài toán trực quan:** Sinh dữ liệu môn học – sinh viên mẫu theo nhiều mức mật độ xung đột ngay trên giao diện Web (không phụ thuộc hoàn toàn vào file Excel nhập ngoài).
     2. **Kiểm tra hợp lệ (Validate):** Kiểm tra một phương án lịch thi có bị trùng sinh viên trong cùng ca hoặc vượt sức chứa phòng hay không.
     3. **Kiểm tra tính khả thi (Giải được không):** Khi nhà trường giới hạn tối đa $K$ ca thi hoặc $P$ phòng, hệ thống xác định xem lịch có xếp được không; nếu không, chỉ ra cụm môn xung đột gây nghẽn.
     4. **Gợi ý các bước giải tiếp theo:** Chế độ `Step-by-step` giải thích rõ vì sao ở bước hiện tại thuật toán chọn môn này xếp vào ca này mà không thể xếp vào ca khác.
4. **Chuẩn bị luận điểm phản biện *"Tại sao không chọn các trường hợp khác"* (bổ sung vào Chương 3 & Q&A):**
   * **So với thuật toán khác:** Tại sao chọn **Welsh-Powell & DSATUR** thay vì Backtracking/vét cạn (bùng nổ thời gian khi số môn lớn) hay Greedy thuần (tốn nhiều ca thi hơn)? → Dùng Dashboard Benchmark và bộ dữ liệu bẫy để chứng minh thực nghiệm.
   * **So với mô hình đồ thị khác:** Tại sao mô hình hóa *Môn học = Đỉnh, Sinh viên học chung = Cạnh* (đồ thị vô hướng)?
   * **Tiền xử lý BFS tìm TPLT:** Tại sao cần tách các thành phần liên thông trước khi tô màu? (Cô lập cụm môn độc lập để xử lý và phân tích dễ hơn).
   * **So với nền tảng khác:** Tại sao chọn Web (FastAPI + React + `Cytoscape.js`) thay vì ứng dụng Desktop thuần? (Thuận tiện trực quan hóa tương tác và giảng viên mở kiểm thử ngay trên trình duyệt).

### 5.2. Quy chuẩn Trình bày & Kiểm duyệt bản Word
1. **Quy tắc đánh số đề mục, dấu chấm phẩy & Template của trường:**
   * Sử dụng đúng mẫu `TL_Mau tieu luandocx.docx` và quy định trong `QUY ĐỊNH THỰC HIỆN ĐỒ ÁN LÝ THUYẾT ĐỒ THỊ.pdf`.
   * Dùng **hệ thống số Ả-rập** (`1, 2, 3...`), **không dùng số La Mã** cho các chương và đề mục (số La Mã chỉ dùng đánh số trang phần đầu `i, ii, iii...`).
   * Các mục và tiểu mục đánh số theo nhóm 2 hoặc 3 chữ số, **ngăn cách và kết thúc bằng dấu chấm**; không đặt dấu hai chấm `:` hay chấm phẩy `;` sau chỉ số/tên đề mục:
     * `CHƯƠNG 1. ...` / `CHƯƠNG 2. ...`
     * `2.1. ...` / `2.2. ...`
     * `2.1.1. ...` / `2.1.2. ...`
   * Đồng bộ định dạng caption (`Hình x.y`, `Bảng x.y`) với Mục lục và Danh mục hình ảnh/bảng biểu tự động.
2. **Không đưa đống code vào cuối mục hay Phụ lục:**
   * Trong Chương 1 và Chương 3 ưu tiên dùng **Lưu đồ (Flowchart)** và **Mã giả (Pseudocode)**.
   * Chỉ chèn **đoạn code ngắn gọn (khoảng 10–20 dòng lõi)** ngay tại các mục thuật toán quan trọng (ví dụ: hàm tính $d_{sat}$ trong DSATUR, vòng lặp gán màu Welsh-Powell, logic Bin Packing phòng thi). Không dán nguyên file giao diện/API dài dòng vào Word; toàn bộ mã nguồn dẫn qua link GitHub/Google Drive ở Phụ lục.
3. **Trích dẫn chuẩn khoa học & minh bạch AI:**
   * Trích dẫn thống nhất theo chuẩn **IEEE** (hoặc APA); mọi tài liệu trong mục `TÀI LIỆU THAM KHẢO` đều phải có trích dẫn `[1]`, `[2]`... tương ứng trong bài viết.
   * Bổ sung trích dẫn bài báo gốc của **Welsh-Powell (1967)** và **DSATUR (Brélaz, 1979)** bên cạnh giáo trình môn học.
   * **Ghi nhận công cụ AI tham khảo:** Nếu nhóm có sử dụng AI (ChatGPT, Gemini, Claude...) để tham khảo thuật toán, hỗ trợ tạo dữ liệu mẫu hoặc kiểm tra nội dung, phải **ghi rõ tên công cụ AI, phiên bản/nhà phát triển và phạm vi tham khảo** vào danh mục Tài liệu tham khảo.
4. **Duyệt lại bản Word qua AI trước khi nộp:**
   * Trước thời hạn nộp (chậm nhất **03 ngày** trước buổi thuyết trình), rà soát toàn bộ file Word qua AI để phát hiện và sửa sớm các lỗi:
     * Sai chính tả, gõ nhầm tên thuật toán hoặc thuật ngữ chuyên ngành (VD: nhầm BFS/DFS).
     * Lỗi đánh số thứ tự đề mục, thiếu/sai số `Hình x.y`, `Bảng x.y`.
     * Mâu thuẫn số liệu thực nghiệm giữa phần diễn giải và bảng Benchmark.
     * Văn phong chưa chuẩn khoa học (câu cụt, văn nói).

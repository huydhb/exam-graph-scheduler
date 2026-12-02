# 08 — Lộ trình & Phân công

Các quyết định kỹ thuật và lý do nằm trong [`ke_hoach_trien_khai.md`](ke_hoach_trien_khai.md). File này theo dõi **ai làm gì, tuần nào, tới đâu rồi**.

## 1. Vai trò

| Thành viên | Vai trò | Chức năng chính | Phần báo cáo |
| :--- | :--- | :--- | :--- |
| **Lê Hoàng Quân** (nhóm trưởng) | Backend & Thuật toán | F02, F03, F04, F05; thuật toán của F12, F13, F14; API | Chương 3 |
| **Đặng Hoàng Bảo Huy** | Frontend: Đồ thị & Mô phỏng | F06, F07; giao diện F13 | Mục 4.1.1 |
| **Hoàng Minh Nhật** | Frontend: Giao diện & Chức năng | Tổng quan, F01/F10 (giao diện), F11, F12, F08, F14 (biểu đồ), F09, F15 | Mục 4.2, hỗ trợ slide |
| **Phạm Gia Minh Hiếu** | Dữ liệu, Kiểm thử, Đóng gói | F10 (dữ liệu), F01 (đọc file), xuất Excel, unit test, `Release/` | Bảng 4.2 |
| **Phan Thành Vinh** | Tài liệu & Truyền thông | Nội dung trang Hướng dẫn | Mở đầu, Chương 1, 2, 5; HDSD; video |

Ký hiệu trạng thái: `XONG` · `ĐANG LÀM` · `CHƯA`

## 2. Việc theo tuần

### Tuần 0 — Khởi tạo (đã xong 30/11/2026)

| Thành viên | Việc | Trạng thái |
| :--- | :--- | :---: |
| Huy | Khung repo: React + Vite + Tailwind + Cytoscape, FastAPI + API health, `run_app.bat` | `XONG` |
| Huy | Design system, mockup giao diện | `XONG` |
| Nhật | Bản demo "Tự xếp lịch" bằng JavaScript (mẫu cho F12) | `XONG` |
| Cả nhóm | Kế hoạch thống nhất, đặc tả F01–F15, bộ tài liệu thiết kế | `XONG` |

### Tuần 1 — Chốt nền tảng

| Thành viên | Việc | Chức năng | Trạng thái |
| :--- | :--- | :---: | :---: |
| Quân | Chốt schema và tên trường API (file 04); xác nhận cách phá hòa DSATUR và quy định phòng (đã xác nhận 02/12/2026; schema đang chờ review ở PR `feat/quan-schema`) | — | `ĐANG LÀM` |
| Hiếu | Chốt mẫu file Excel; viết script sinh 4 bộ dữ liệu | F01, F10 | `CHƯA` |
| Nhật | Thêm trang Tự xếp lịch vào menu; dựng khung 8 trang; file màu ca dùng chung | — | `CHƯA` |
| Huy | Đồ thị đọc dữ liệu từ API thay cho dữ liệu minh họa | F06 | `CHƯA` |
| Vinh | Khung file Word; viết Mở đầu, Chương 1 | — | `CHƯA` |

### Tuần 2 — Thuật toán & Dữ liệu

| Thành viên | Việc | Chức năng | Trạng thái |
| :--- | :--- | :---: | :---: |
| Quân | Dựng đồ thị, BFS, Welsh–Powell, DSATUR có nhật ký; phân phòng | F02–F05 | `CHƯA` |
| Hiếu | Đọc Excel, làm sạch dữ liệu; test Zero-Conflict, Completeness, bộ Bẫy | F01 | `CHƯA` |
| Huy | Trình mô phỏng từng bước với nhật ký mẫu | F07 | `CHƯA` |
| Nhật | Trang Dữ liệu, Thiết lập | F01, F10, F11 | `CHƯA` |
| Vinh | Chương 2; lưu đồ thuật toán (Draw.io) | — | `CHƯA` |

### Tuần 3 — Ghép hoàn chỉnh

| Thành viên | Việc | Chức năng | Trạng thái |
| :--- | :--- | :---: | :---: |
| Quân | API kiểm tra, gợi ý, khả thi; API lịch theo MSSV, quy đổi ca → ngày giờ | F12, F09 | `CHƯA` |
| Huy | Hoàn thiện mô phỏng: bảng $d_{sat}$, khung bước hiện tại, phím tắt | F07 | `CHƯA` |
| Nhật | Trang Tự xếp lịch, Lịch thi, Tổng quan | F12, F09 | `CHƯA` |
| Hiếu | Xuất Excel; test Room Capacity | F09 | `CHƯA` |
| Vinh | Chương 3 (cùng Quân); file HDSD | — | `CHƯA` |

### Tuần 4 — Chức năng bổ sung & Thực nghiệm

| Thành viên | Việc | Chức năng | Trạng thái |
| :--- | :--- | :---: | :---: |
| Quân + Huy | Clique "Vì sao không thể ít ca hơn?" | F13 | `CHƯA` |
| Quân + Nhật | So sánh thuật toán, thử thứ tự ngẫu nhiên | F08, F14 | `CHƯA` |
| Nhật | Xuất `.ics` + mã QR; chụp ảnh giao diện cho mục 4.2 | F15 | `CHƯA` |
| Hiếu | Chạy benchmark 4 bộ, lập Bảng 4.2; đóng gói `Release/` | — | `CHƯA` |
| Vinh | Chương 4, 5; hoàn thiện Word | — | `CHƯA` |

### Tuần 5 — Deploy, Video, Vấn đáp

| Thành viên | Việc | Trạng thái |
| :--- | :--- | :---: |
| Huy + Hiếu | Deploy Vercel/Render, ghi `Release/web-link.txt`, kiểm tra QR | `CHƯA` |
| Vinh | Quay, dựng video; gắn link/QR vào báo cáo | `CHƯA` |
| Cả nhóm | Giải thích chéo từng dòng code thuật toán; rà soát Word theo checklist | `CHƯA` |
| Cả nhóm | Nộp bài trước buổi thuyết trình **3 ngày** | `CHƯA` |

## 3. Bảng theo dõi chức năng

| Mã | Chức năng | Backend | Frontend | Trạng thái |
| :---: | :--- | :--- | :--- | :---: |
| F01 | Nhập dữ liệu | Hiếu | Nhật | `CHƯA` |
| F02 | Dựng đồ thị | Quân | Huy | `CHƯA` |
| F03 | Thành phần liên thông | Quân | Huy | `CHƯA` |
| F04 | Tô màu WP & DSATUR | Quân | Huy | `CHƯA` |
| F05 | Phân phòng | Quân | Nhật | `CHƯA` |
| F06 | Đồ thị tương tác | — | Huy | `ĐANG LÀM` (khung có sẵn) |
| F07 | Mô phỏng từng bước | Quân (nhật ký) | Huy | `CHƯA` |
| F08 | So sánh thuật toán | Quân | Nhật | `CHƯA` |
| F09 | Thời khóa biểu | Quân, Hiếu | Nhật | `CHƯA` |
| F10 | Tạo bài toán | Hiếu | Nhật | `ĐANG LÀM` (có dữ liệu minh họa) |
| F11 | Thiết lập kỳ thi | Quân | Nhật | `CHƯA` |
| F12 | Tự xếp lịch | Quân | Nhật | `ĐANG LÀM` (có bản demo) |
| F13 | Cận dưới clique | Quân | Huy | `CHƯA` |
| F14 | Thứ tự ngẫu nhiên | Quân | Nhật | `CHƯA` |
| F15 | Xuất `.ics` + QR | Quân (API) | Nhật | `CHƯA` |

## 4. Cách làm việc

- **Nhánh Git:** `main` (bản chung, được bảo vệ) và `feat/<ten>-<chuc-nang>` (ví dụ `feat/nhat-tu-xep-lich`); không dùng nhánh `dev`.
- **Quy trình:** cập nhật `main` → tạo nhánh riêng → code trong thư mục của mình (file 09) → chạy thử, chạy test → push nhánh → Pull Request vào `main` → người khác review và approve → Squash and merge. Chi tiết xem `QUY_TRINH_LAM_VIEC_GIT.md`.
- **Commit:** nhỏ, mỗi commit một việc; tiền tố `feat:`, `fix:`, `test:`, `docs:`, `refactor:`.
- **Họp nhanh** 2 lần/tuần (10 phút): đã làm gì, sắp làm gì, đang vướng gì. Cập nhật cột trạng thái trong file này sau mỗi buổi.
- **Dùng AI:** ghi lại công cụ và phạm vi đã dùng để đưa vào Tài liệu tham khảo; người push phải giải thích được code.

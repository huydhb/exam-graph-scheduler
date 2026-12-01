# 06 — An toàn & Toàn vẹn dữ liệu

## 1. Phạm vi

ExamGraph là công cụ hỗ trợ xếp lịch chạy trên máy cá nhân (`run_app.bat`), kèm một bản demo deploy để giảng viên thử. Rủi ro chính **không** nằm ở việc ai đăng nhập, mà ở ba điểm:

1. **Lịch thi sai** — sinh viên bị trùng giờ hoặc phòng quá tải.
2. **Dữ liệu đầu vào sai** — file Excel thiếu cột, trùng dòng, sai kiểu.
3. **Lộ dữ liệu cá nhân** — MSSV, họ tên sinh viên thật.

**Vì sao không làm đăng nhập/phân quyền:** đồ án tập trung vào thuật toán đồ thị; thêm tài khoản làm tăng nhiều code nhưng không tăng giá trị chấm điểm, và giảng viên cần mở thử ngay không qua bước đăng ký. Thay vào đó, nhóm **không đưa dữ liệu thật** lên bất kỳ đâu (mục 5).

## 2. Toàn vẹn lịch thi — kiểm chứng sau mỗi lần chạy

Mọi lịch (tự động, tự xếp, hay chỉnh tay) đều đi qua **một bộ kiểm chứng dùng chung** (`algorithms/validators.py`) trước khi lưu và hiển thị "hợp lệ":

| Ràng buộc | Cách kiểm tra | Nếu vi phạm |
| :--- | :--- | :--- |
| Không trùng lịch | Duyệt mọi cạnh $(u, v)$: $c(u) \ne c(v)$ | Liệt kê cặp môn + MSSV bị trùng |
| Đủ môn | Mọi môn có `color_id` | Liệt kê môn chưa xếp |
| Khóa ca | Môn bị khóa đúng ca đã chọn | Báo lỗi cấu hình |
| Giới hạn K | Số ca dùng ≤ K (nếu đặt) | Cảnh báo vượt K |
| Sức chứa phòng | Số SV mỗi phòng mỗi ca ≤ `capacity` | Cảnh báo phòng quá tải |
| Đủ chỗ ngồi | Tổng SV các phòng của một môn = sĩ số môn | Báo thiếu chỗ |
| Một SV một phòng | Mỗi `(môn, mssv)` có đúng một chỗ | Báo trùng chỗ |
| Giãn cách (mềm) | SV thi > N môn/ngày | Cảnh báo vàng, vẫn cho lưu |

Các ràng buộc trên đều có **unit test** (Zero-Conflict, Completeness, Room Capacity) chạy trên cả 4 bộ dữ liệu, và test riêng cho bộ Bẫy.

## 3. Kiểm tra dữ liệu đầu vào

| Nơi kiểm tra | Biện pháp |
| :--- | :--- |
| File tải lên (F01) | Chỉ nhận `.xlsx`, `.csv`; tối đa 5 MB; kiểm tra đủ sheet, đủ cột; báo lỗi theo số dòng |
| Từng dòng | `mssv`, `ma_mon` không rỗng; `suc_chua` là số nguyên dương; chuẩn hóa mã môn chữ hoa, bỏ khoảng trắng |
| Dòng trùng | Bỏ trùng `(mssv, ma_mon)`, ghi cảnh báo số dòng đã bỏ |
| Request API | Mọi body khai báo bằng Pydantic; sai kiểu → lỗi 422 có mô tả tiếng Việt |
| Thiết lập (F11) | Ca không chồng giờ, K ≥ 1, khóa ca không mâu thuẫn |
| Sinh ngẫu nhiên (F10) | Giới hạn số môn ≤ 300, số SV ≤ 10.000 để tránh treo máy |
| Thứ tự ngẫu nhiên (F14) | Giới hạn `1 <= n <= 1.000` qua FastAPI/Pydantic để tránh nghẽn CPU trên bản deploy |

## 4. Chống chèn công thức khi xuất Excel/CSV

Khi xuất file, mọi ô văn bản bắt đầu bằng `=`, `+`, `-`, `@`, ký tự tab hoặc xuống dòng được thêm tiền tố `'` để Excel coi là chữ, không chạy như công thức. Khi nhập, các giá trị này cũng chỉ được đọc như văn bản.

## 5. Bảo vệ dữ liệu sinh viên

- **GitHub chỉ chứa dữ liệu giả** do script F10 sinh ra (tên, MSSV giả). Không commit file đăng ký thi thật.
- `Source/backend/storage/` (file `.db`, file tải lên) nằm trong `.gitignore`.
- **Bản demo deploy chỉ nạp 4 bộ dữ liệu mẫu**, tắt chức năng lưu file tải lên lâu dài (xóa sau phiên).
- Tra cứu MSSV và mã QR trên bản deploy chỉ trả dữ liệu giả.
- Ảnh chụp màn hình trong báo cáo và video dùng bộ dữ liệu mẫu.

## 6. Cấu hình mạng

- Khi chạy máy cá nhân: backend chỉ lắng nghe `127.0.0.1:8000`; frontend gọi `/api` qua proxy của Vite nên **không cần mở CORS cho mọi nguồn**.
- Khi deploy (frontend và backend khác tên miền): chỉ cho phép CORS từ đúng tên miền frontend ghi trong `Release/web-link.txt`.

## 7. Hiển thị an toàn trên giao diện

- React tự thoát ký tự đặc biệt khi hiển thị chuỗi; **không dùng** `dangerouslySetInnerHTML` với dữ liệu lấy từ file người dùng (tên môn, họ tên).
- Nội dung file `.ics` được thoát các ký tự `,` `;` `\` và xuống dòng theo chuẩn iCalendar.

## 8. Phụ thuộc phần mềm

- Frontend cài bằng `npm ci` theo `package-lock.json`; backend có `requirements-lock.txt` ghi phiên bản đã kiểm tra.
- Chỉ thêm thư viện khi thật cần, ghi lý do vào file 07.

## 9. Tóm tắt rủi ro → biện pháp

| Rủi ro | Biện pháp chính | Mục |
| :--- | :--- | :---: |
| Sinh viên bị trùng giờ thi | Bộ kiểm chứng dùng chung + unit test | 2 |
| Phòng quá tải | Kiểm tra sức chứa sau phân phòng | 2 |
| File nhập sai, trùng dòng | Kiểm tra cột, dòng, bỏ trùng có cảnh báo | 3 |
| Mở file xuất ra bị chạy công thức | Thêm tiền tố `'` | 4 |
| Lộ dữ liệu sinh viên | Chỉ dùng dữ liệu giả trên GitHub và bản deploy | 5 |
| Gọi API từ nguồn lạ | Bind `127.0.0.1`, CORS chỉ tên miền frontend | 6 |
| Chèn mã vào giao diện | Không render HTML thô từ dữ liệu người dùng | 7 |

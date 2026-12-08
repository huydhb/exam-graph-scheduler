ExamGraph — Hướng dẫn chạy nhanh & đóng gói (Release/)
=======================================================

1. Yêu cầu môi trường (chỉ cần cài lần đầu)
   - Node.js 20.19+ (hoặc 22.12 LTS+)
   - Python 3.11 / 3.12+

2. Cài đặt phụ thuộc lần đầu (chạy tại thư mục gốc dự án)
   - Frontend:
       cd Source\frontend
       npm ci
   - Backend:
       cd Source\backend
       python -m venv .venv
       .venv\Scripts\python.exe -m pip install -r requirements.txt

3. Chạy ứng dụng bằng 1 lần bấm
   - Nhấp đúp file `Release\run_app.bat`.
   - Script tự kiểm tra cổng 8000/5173, khởi động Backend (http://127.0.0.1:8000),
     tự đặt `VITE_USE_MOCK=false` để Frontend (http://127.0.0.1:5173) gọi trực tiếp Backend thật
     (không cần tạo `.env.local` thủ công) và tự động mở trình duyệt khi sẵn sàng.
   - Tài liệu API tương tác (Swagger UI): http://127.0.0.1:8000/docs
   - Nhấn Ctrl+C tại cửa sổ lệnh để dừng sạch cả Frontend và toàn bộ tiến trình con Backend.
   - Nếu chạy không mở trình duyệt tự động:
       powershell -NoProfile -ExecutionPolicy Bypass -File Release\start-dev.ps1 -NoBrowser

4. Các thành phần trong thư mục Release/
   - `run_app.bat`, `start-dev.ps1`: Bộ khởi chạy nhanh một lần bấm cho Windows.
   - `sample-data/`: Bộ dữ liệu mẫu `.xlsx` (2 sheet `dang_ky` và `phong`) kèm file mẫu nhập liệu:
       * `mau_nhap_lieu.xlsx` — File mẫu chuẩn dùng để kiểm thử nhập dữ liệu (F01).
       * `bo_nho_small.xlsx`  — Bộ Nhỏ (10 môn, 100 SV, 18 cạnh).
       * `bo_vua_medium.xlsx` — Bộ Vừa (40 môn, 800 SV, 237 cạnh, mật độ 30.38%).
       * `bo_lon_large.xlsx`  — Bộ Lớn (150 môn, 3.000 SV, 3.355 cạnh, mật độ 30.02%).
       * `bo_bay_crown.xlsx`  — Bộ Bẫy đồ thị Crown 8 đỉnh (WP = 4 ca, DSATUR = 2 ca).
   - `web-link.txt`: Đường dẫn bản triển khai trực tuyến (cập nhật ở Tuần 5 sau khi deploy).
   - `app/`: Vị trí dành cho bản đóng gói build (không commit `dist`, `node_modules`, `.venv`).

# Hướng dẫn Deploy bản demo trực tuyến (Tuần 5 — Huy + Hiếu)

Tài liệu này hướng dẫn triển khai **Backend (FastAPI)** lên **Render** và **Frontend (React + Vite)** lên **Vercel**, cập nhật `Release/web-link.txt` và kiểm tra quét mã QR (F15) đúng quy định an toàn tại `Document/ThietKe/06_an_toan_va_toan_ven_du_lieu.md`.

---

## 1. Deploy Backend lên Render (FastAPI + SQLite mẫu)

1. Đăng nhập [Render](https://render.com) bằng GitHub → chọn **New + → Blueprint** (hoặc **Web Service**) và kết nối repository `huydhb/exam-graph-scheduler`.
2. Nếu chọn **Blueprint**, Render tự đọc cấu hình từ file `render.yaml` ở thư mục gốc repo:
   - **Root Directory:** `Source/backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/api/health`
3. Tạm để trống `EXAMGRAPH_CORS_ORIGINS` ở bước đầu, bấm **Deploy** và chờ trạng thái **Live**.
4. Mở thử `https://<ten-render-backend>.onrender.com/api/health` → xác nhận trả về JSON có `"service": "ExamGraph API"`.

*(Lưu ý: gói Free của Render tự ngủ sau 15 phút không có truy cập; trước buổi thuyết trình nên mở link trước 2 phút để hệ thống khởi động sẵn.)*

*(Mẹo giữ thức — Keep-Alive miễn phí):* Tạo 1 cronjob trên [cron-job.org](https://cron-job.org) gọi `GET https://<ten-render-backend>.onrender.com/api/health` mỗi **10 phút** (chỉnh Request timeout lên **30 giây** để tránh báo lỗi ở lần đánh thức đầu tiên). Lưu ý gói Render Free cấp **750 giờ chạy/tháng** dùng chung cho toàn bộ Web Service Free trong workspace (1 tháng tối đa 744 giờ, đủ giữ thức 24/7 cho 1 service duy nhất; nếu tài khoản có nhiều service thì chỉ nên bật cron ban ngày hoặc tắt sau khi nộp bài).

---

## 2. Deploy Frontend lên Vercel (React + Vite)

1. Đăng nhập [Vercel](https://vercel.com) → chọn **Add New… → Project** → chọn repository `huydhb/exam-graph-scheduler`.
2. Cấu hình dự án:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `Source/frontend` *(quan trọng — đã có sẵn `Source/frontend/vercel.json` cấu hình rewrite SPA để quét QR `/timetable?mssv=...` không bị 404)*
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Thêm đúng **3 biến môi trường (Environment Variables)**:
   | Biến | Giá trị mẫu | Ý nghĩa |
   | :--- | :--- | :--- |
   | `VITE_USE_MOCK` | `false` | Gọi Backend API thật thay vì dữ liệu mẫu cục bộ |
   | `VITE_API_BASE_URL` | `https://<ten-render-backend>.onrender.com` | Địa chỉ Backend Render (không có dấu `/` ở cuối) |
   | `VITE_PUBLIC_URL` | `https://<ten-vercel-frontend>.vercel.app` | Đường dẫn công khai để sinh mã QR ở F15 |

   > **Lưu ý quan trọng khi nhập biến `VITE_*` trên Vercel:**
   > - Cả 3 biến có tiền tố `VITE_` đều nhúng công khai vào bundle trình duyệt lúc build, nên ở mục **Type** bắt buộc chọn **`Config`** (không chọn `Secret`). Nếu lỡ lưu ở kiểu `Secret`, Vercel sẽ không cho đổi trực tiếp sang `Config` mà phải **xóa biến đó đi và tạo lại** với Type `Config`.
   > - `VITE_PUBLIC_URL` phải có đầy đủ `https://` và không có dấu `/` cuối để điện thoại quét mã QR (F15) mở thẳng trang tra cứu.
   > - Nếu sửa biến môi trường sau lần deploy đầu tiên, phải vào tab **Deployments → `...` → Redeploy** (bỏ chọn cache nếu cần) thì bản build mới mới nhận giá trị mới.
4. Bấm **Deploy** và lấy đường dẫn chính thức của Frontend (`https://<ten-vercel-frontend>.vercel.app`).

---

## 3. Siết CORS theo đúng tên miền Frontend & cập nhật `Release/web-link.txt`

1. Quay lại trang dịch vụ Backend trên **Render → Environment**:
   - Đặt `EXAMGRAPH_CORS_ORIGINS` = `https://<ten-vercel-frontend>.vercel.app` *(khớp chính xác, **không** dùng `*`, **không** có dấu `/` cuối)*.
   - Bấm **Save Changes** để Render tự redeploy với chính sách CORS chặt (tự động expose 2 header `Content-Disposition` và `X-Subject-Count` cho tính năng xuất Excel F09).
2. Cập nhật file `Release/web-link.txt` trên nhánh riêng và mở PR vào `main`, ghi đúng 1 dòng đường dẫn Frontend đã deploy:
   ```text
   https://<ten-vercel-frontend>.vercel.app
   ```

---

## 4. Checklist kiểm tra sau khi deploy (trước khi quay video & nộp bài)

- [ ] Mở trang web tại đường dẫn trong `Release/web-link.txt`, không có lỗi CORS trong Console trình duyệt.
- [ ] Trang **Dữ liệu**: nạp thành công 4 bộ mẫu (`small`, `medium`, `large`, `counterexample`); không tải lên dữ liệu sinh viên thật (file 06 mục 5).
- [ ] Trang **Đồ thị & Mô phỏng**: chạy **Welsh–Powell** (4 ca) và **DSATUR** (2 ca) trên Bộ Bẫy; chạy mô phỏng từng bước và nút *"Vì sao không thể ít ca hơn?"* (F13).
- [ ] Trang **So sánh**: chạy **So sánh** (F08) và **Thử 100 thứ tự ngẫu nhiên** (F14) ra số liệu thật.
- [ ] Trang **Lịch thi**:
  - [ ] Bấm **Xuất Excel** tải được file `.xlsx` đúng tên file, mở bằng Excel tiếng Việt không lỗi phông.
  - [ ] Tra cứu MSSV giả (ví dụ `SV0001`) → tải file `.ics` mở bằng Google Calendar / Outlook đúng giờ Việt Nam (`UTC+7`).
  - [ ] **Quét mã QR bằng điện thoại thật**: mở thẳng trang `/timetable?mssv=SV0001` (không bị lỗi 404) và hiển thị đúng lịch thi cá nhân.
- [ ] Gửi link bản deploy cho **Vinh** gắn vào đầu các chương báo cáo Word và quay video demo.

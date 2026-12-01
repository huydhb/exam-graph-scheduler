# F09 – Thời khóa biểu thi

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Lịch thi (`/timetable`) |
| **Phụ trách** | Nhật (giao diện), Quân (API lịch, kiểm tra khi đổi ca), Hiếu (xuất Excel) |
| **Ưu tiên** | Cao — sản phẩm cuối cùng phòng khảo thí và sinh viên dùng |
| **Liên quan** | F04 (ca), F05 (phòng), F11 (ngày giờ), F12 (bộ kiểm tra dùng chung), F15 (xuất `.ics`) |

## 1. Mục tiêu

Hiển thị lịch thi hoàn chỉnh theo **Ngày × Ca × Phòng**, cho phép chỉnh tay có kiểm tra trùng ngay lập tức, tra cứu lịch cá nhân theo MSSV và xuất Excel.

## 2. Quy đổi ca → ngày giờ

Với cấu hình F11 (ví dụ 3 ca/ngày, bỏ Chủ nhật): Ca 1–3 → ngày thi thứ nhất, Ca 4–6 → ngày thứ hai, …
Tính `so_ngay_thi = color_id // so_ca_moi_ngay`, sau đó tiến từng ngày từ `start_date` và chỉ đếm những ngày không thuộc `days_off` (không cộng ngày lịch thô rồi mới nhảy ngày nghỉ); `khung_gio = gio_ca[color_id % so_ca_moi_ngay]`.

## 3. Chức năng trên trang

| Chức năng | Mô tả |
| :--- | :--- |
| Lưới lịch | Cột = ngày, hàng = ca (có giờ); mỗi ô liệt kê môn, phòng, số SV; màu ô theo ca |
| Kéo đổi ca | Kéo một môn sang ô ca khác → gọi kiểm tra; nếu trùng: viền đỏ, hiện **danh sách MSSV bị trùng**, tô đỏ cạnh trên đồ thị (F06); người dùng chọn Giữ / Hoàn tác |
| Cảnh báo thi dồn | Đánh dấu vàng các SV thi > N môn/ngày (theo `max_exams_per_day` ở F11, mặc định 2); cảnh báo phụ hiển thị trên lưới khi SV thi 2 ca liền nhau |
| Cảnh báo phòng | Hiện cảnh báo thiếu phòng/chỗ từ F05 |
| Tra cứu MSSV | Nhập MSSV → chỉ hiện các môn của SV đó, kèm phòng; nút **Thêm vào lịch (.ics)** (F15) |
| Xuất Excel | Sheet `lich_thi` (ngày, ca, giờ, môn, phòng, số SV) và sheet `danh_sach_phong` (từng phòng: MSSV, họ tên) |

## 4. Lưu đồ khi kéo đổi ca

```mermaid
flowchart TD
    A["Kéo môn m sang ca c'"] --> B["Gọi POST /api/schedule/move (kiểm tra thử)"]
    B --> C{"Môn kề m nào đang ở ca c'?"}
    C -- Không --> D["Chấp nhận, phân phòng lại ca cũ và ca c'"]
    C -- Có --> E["Viền đỏ + danh sách MSSV trùng<br/>Tô đỏ cạnh vi phạm trên đồ thị"]
    E --> F{"Người dùng chọn?"}
    F -- Hoàn tác --> G["Trả m về ca cũ"]
    F -- Giữ --> H["Lưu lịch ở trạng thái 'có xung đột' + cảnh báo"]
    D --> I["Cập nhật cảnh báo thi dồn"]
```

## 5. Dữ liệu & API

- `GET /api/schedule` — lịch đầy đủ (định dạng ở F05).
- `POST /api/schedule/move` — body `{ "subject_id": "CTDL", "to_color": 2, "dry_run": true, "force": false }` → `{ "ok": false, "conflicts": [ { "with": "LTDT", "student_ids": ["SV0001", "..."] } ] }`. Khi `dry_run = true` chỉ kiểm tra thử; người dùng chọn **Giữ** bất chấp xung đột thì gửi `dry_run = false, force = true`. Môn đang bị khóa ca (`fixed_assignments` ở F11) trả HTTP 400 và không cho kéo đổi ca.
- `GET /api/students/{mssv}/schedule` — lịch cá nhân (dùng chung với F15).
- `GET /api/export/excel` — tải file `.xlsx`.

Bộ kiểm tra trùng dùng **chung một hàm** với F12 (`validators.py`).

## 6. Tiêu chí hoàn thành

- [ ] Lịch hiển thị khớp kết quả F04 + F05.
- [ ] Kéo sai ca: báo đúng các MSSV bị trùng; kéo đúng: phân phòng lại không vượt sức chứa.
- [ ] Tra cứu MSSV không tồn tại → thông báo rõ ràng.
- [ ] File Excel mở được, tiếng Việt không lỗi phông.

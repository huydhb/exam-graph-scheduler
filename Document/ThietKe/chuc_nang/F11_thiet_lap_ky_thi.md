# F11 – Thiết lập kỳ thi

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Thiết lập (`/settings`) |
| **Phụ trách** | Nhật (giao diện, kiểm tra form), Quân (lưu cấu hình, áp dụng vào thuật toán) |
| **Ưu tiên** | Trung bình — cần có trước F05, F09, F12, F15 |
| **Liên quan** | F04 (khóa ca), F05 (phòng), F09 và F15 (ngày giờ), F12 (giới hạn K) |

## 1. Mục tiêu

Khai báo các ràng buộc thực tế của kỳ thi: thi bao nhiêu ca mỗi ngày, giờ từng ca, tối đa bao nhiêu ca, có những phòng nào, môn nào bắt buộc thi ở ca cố định.

## 2. Các mục cấu hình

| Nhóm | Trường | Ràng buộc kiểm tra |
| :--- | :--- | :--- |
| Lịch | Ngày bắt đầu, ngày nghỉ (mặc định Chủ nhật) | Ngày hợp lệ; `len(days_off) < 7` (phải còn ít nhất 1 ngày thi mỗi tuần) |
| Ca | Số ca/ngày; giờ bắt đầu – kết thúc từng ca | Các ca **không chồng giờ**, giờ kết thúc > giờ bắt đầu |
| Giới hạn | Số ca tối đa **K** | K ≥ 1 |
| Phòng | Danh sách phòng: mã, sức chứa, tòa nhà; bật/tắt từng phòng | Sức chứa nguyên dương, mã không trùng |
| Khóa ca | Danh sách (môn, ca) bắt buộc | Hai môn khóa cùng ca không được có sinh viên chung; `0 <= color_id < K` (tức Ca 1..K) |
| Ràng buộc mềm | Cảnh báo khi SV thi > N môn/ngày (mặc định 2) | N ≥ 1 |

Giá trị mặc định: 3 ca/ngày, 07:30–09:30, 09:45–11:45, 13:30–15:30.

## 3. Dữ liệu & API

`GET /api/config` / `PUT /api/config`:

```json
{
  "start_date": "2026-12-14",
  "days_off": ["sunday"],
  "slots_per_day": 3,
  "slot_times": [ { "start": "07:30", "end": "09:30" }, { "start": "09:45", "end": "11:45" }, { "start": "13:30", "end": "15:30" } ],
  "max_slots": 6,
  "rooms": [ { "room_id": "A2-201", "capacity": 60, "building": "A2", "active": true } ],
  "fixed_assignments": [ { "subject_id": "GDTC", "color_id": 0 } ],
  "max_exams_per_day": 2
}
```

Lỗi kiểm tra trả về theo từng trường, ví dụ `{"detail": "Ca 2 và Ca 3 bị chồng giờ"}`.

## 4. Giao diện

- Form chia 4 khối: Lịch & ca, Phòng thi, Khóa ca, Cảnh báo.
- Bảng phòng có thêm/sửa/xóa; nút **Nhập từ file** dùng lại sheet `phong` của F01.
- Khóa ca: chọn môn + chọn ca; báo lỗi ngay nếu khóa hai môn trùng SV vào cùng ca.
- Thay đổi chưa lưu → nhắc trước khi rời trang.

## 5. Tiêu chí hoàn thành

- [ ] Không lưu được cấu hình có ca chồng giờ.
- [ ] Khóa ca được thuật toán F04 tôn trọng (môn khóa đúng ca).
- [ ] Đổi giờ ca → lịch F09 và file `.ics` F15 cập nhật theo.

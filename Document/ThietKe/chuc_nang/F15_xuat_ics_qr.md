# F15 – Xuất lịch cá nhân `.ics` + mã QR

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Lịch thi (`/timetable`), phần tra cứu MSSV |
| **Phụ trách** | Nhật (toàn bộ frontend), Quân (API lịch theo MSSV) |
| **Ưu tiên** | Trung bình — chức năng "giống thật", dễ demo trong video |
| **Liên quan** | F09 (tra cứu MSSV), F11 (ngày, giờ ca) |

## 1. Mục tiêu

Sinh viên nhập MSSV, xem lịch thi của mình và bấm **Thêm vào lịch** để đưa toàn bộ lịch thi vào Google Calendar, Outlook hoặc lịch điện thoại. Mã QR giúp mở nhanh trang tra cứu trên điện thoại.

## 2. Luồng sử dụng

1. Nhập MSSV → gọi `GET /api/students/{mssv}/schedule`.
2. Hiện danh sách môn: ngày, giờ, phòng.
3. Bấm **Thêm vào lịch (.ics)** → trình duyệt tải file `lich-thi-<mssv>.ics`.
4. Bấm **Mã QR** → hiện QR trỏ tới `<link deploy>/timetable?mssv=<mssv>&run_id=<run_id>` (hoặc kèm `dataset_id` khi xem trước).

**Ngoại lệ:** MSSV không có → "Không tìm thấy sinh viên". Lịch chưa xếp → "Chưa có lịch thi".

## 3. Định dạng file `.ics`

Sinh hoàn toàn ở frontend. Mỗi dòng kết thúc bằng `\r\n`. Giờ đổi sang **UTC** (tính bằng phép trừ 7 giờ trên đối tượng ngày–giờ thực tế từ giờ Việt Nam `UTC+7` để tự lùi ngày nếu có ca sớm trước 07:00) và thêm hậu tố `Z` để mọi ứng dụng lịch hiểu đúng mà không cần khai báo múi giờ.

```text
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//ExamGraph//Lich thi//VI
CALSCALE:GREGORIAN
BEGIN:VEVENT
UID:CTDL-SV0001@examgraph
DTSTAMP:20261201T010000Z
DTSTART:20261214T003000Z
DTEND:20261214T023000Z
SUMMARY:Thi Cấu trúc dữ liệu (CTDL)
LOCATION:Phòng A2-201
DESCRIPTION:Ca 1 - MSSV SV0001
END:VEVENT
END:VCALENDAR
```

*(Ví dụ: 07:30–09:30 ngày 14/12/2026 giờ Việt Nam = 00:30–02:30 UTC.)*

Ký tự `,` `;` `\` trong nội dung phải thêm dấu `\` phía trước.

## 4. Dữ liệu & API

`GET /api/students/{mssv}/schedule` (hỗ trợ `?run_id=...` để tra cứu đúng lần chạy gắn trong mã QR trên bản deploy; mặc định lấy `active_run_id`):

```json
{
  "mssv": "SV0001",
  "full_name": "Nguyễn Văn An",
  "exams": [
    { "subject_id": "CTDL", "subject_name": "Cấu trúc dữ liệu", "color_id": 0,
      "date": "2026-12-14", "start": "07:30", "end": "09:30", "room_id": "A2-201" }
  ]
}
```

Ngày giờ do backend quy đổi từ ca theo cấu hình F11; `room_id` có thể là `null` nếu ca thi hiện đang thiếu phòng.

## 5. Giao diện

- Ô nhập MSSV, danh sách môn của SV, nút **Thêm vào lịch** và **Mã QR**.
- QR dùng thư viện nhỏ (ví dụ `qrcode.react`), có nút tải ảnh QR.

> **Lưu ý:** QR chỉ quét được trên điện thoại khi trỏ tới **link web đã deploy** (ghi trong `Release/web-link.txt`). Với `localhost`, điện thoại không mở được — khi demo bằng máy cá nhân thì chỉ trình diễn phần tải `.ics`.

## 6. Tiêu chí hoàn thành

- [ ] File `.ics` nhập vào Google Calendar hiện đúng ngày, giờ, phòng.
- [ ] Tên môn tiếng Việt hiển thị đúng.
- [ ] QR quét bằng điện thoại mở đúng trang lịch của MSSV (trên link deploy).
- [ ] Đổi giờ ca ở F11 → file `.ics` tải lại có giờ mới.

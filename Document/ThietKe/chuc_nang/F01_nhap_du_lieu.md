# F01 – Nhập dữ liệu Excel/CSV

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Dữ liệu (`/datasets`) |
| **Phụ trách** | Hiếu (đọc file, kiểm tra, làm sạch — `backend/app/io`), Nhật (giao diện tải file, xem trước) |
| **Ưu tiên** | Cao — là đầu vào của mọi chức năng khác |
| **Liên quan** | F02 (dựng đồ thị), F10 (dữ liệu mẫu), F11 (danh sách phòng) |

## 1. Mục tiêu

Cho phép phòng khảo thí nạp danh sách sinh viên đăng ký thi và danh sách phòng từ file Excel/CSV, kiểm tra lỗi trước khi dùng, để dữ liệu đưa vào đồ thị luôn sạch.

## 2. Mẫu file đầu vào

File `.xlsx` gồm 2 sheet (hoặc 2 file `.csv` riêng, mã hóa UTF-8):

**Sheet `dang_ky`** — mỗi dòng là một lượt đăng ký:

| Cột | Bắt buộc | Ví dụ | Ghi chú |
| :--- | :---: | :--- | :--- |
| `mssv` | Có | `SV0001` | Giữ nguyên dạng chuỗi |
| `ho_ten` | Không | `Nguyễn Văn An` | |
| `ma_mon` | Có | `ctdl` → chuẩn hóa `CTDL` | Chữ hoa, bỏ khoảng trắng |
| `ten_mon` | Không | `Cấu trúc dữ liệu` | Lấy tên đầu tiên gặp cho mỗi mã |

**Sheet `phong`** — danh sách phòng:

| Cột | Bắt buộc | Ví dụ |
| :--- | :---: | :--- |
| `ma_phong` | Có | `A2-201` |
| `suc_chua` | Có | `60` (số nguyên > 0) |
| `toa_nha` | Không | `A2` |

File mẫu để tải về đặt tại `Source/datasets/templates/`.

## 3. Luồng sử dụng

1. Người dùng bấm **Tải file** và chọn file `.xlsx`/`.csv`.
2. Backend đọc file, kiểm tra cột, kiểm tra từng dòng, làm sạch.
3. Giao diện hiện **bảng xem trước** (20 dòng đầu), số liệu tổng (số SV, số môn, số lượt đăng ký, số phòng) và **danh sách lỗi/cảnh báo** kèm số dòng.
4. Nếu không có lỗi nghiêm trọng, người dùng bấm **Dùng bộ dữ liệu này** → dữ liệu được lưu làm bộ hiện hành.

**Ngoại lệ:**
- Sai định dạng file / thiếu sheet / thiếu cột bắt buộc → báo lỗi, không cho dùng.
- Dòng trùng `(mssv, ma_mon)` → tự bỏ, ghi **cảnh báo** "Đã bỏ N dòng trùng".
- Ô bắt đầu bằng `=`, `+`, `-`, `@` → coi là văn bản, thêm dấu `'` khi xuất lại (chống chèn công thức).
- `suc_chua` không phải số nguyên dương → lỗi dòng.

## 4. Lưu đồ

```mermaid
flowchart TD
    A["Chọn file .xlsx / .csv"] --> B{"Đúng định dạng<br/>và đủ sheet, cột?"}
    B -- Không --> E1["Báo lỗi cấu trúc file"]
    B -- Có --> C["Đọc từng dòng:<br/>chuẩn hóa mã môn, bỏ khoảng trắng"]
    C --> D{"Dòng hợp lệ?"}
    D -- Không --> L["Ghi lỗi kèm số dòng"]
    D -- Có --> T{"Trùng (mssv, ma_mon)?"}
    T -- Có --> W["Bỏ dòng, ghi cảnh báo"]
    T -- Không --> K["Giữ dòng"]
    L --> N["Tổng hợp"]
    W --> N
    K --> N
    N --> P["Trả về xem trước + lỗi + cảnh báo"]
    P --> Q{"Có lỗi nghiêm trọng?"}
    Q -- Có --> E2["Không cho dùng, yêu cầu sửa file"]
    Q -- Không --> S["Lưu làm bộ dữ liệu hiện hành"]
```

## 5. Dữ liệu & API

`POST /api/datasets/import` (multipart/form-data: `file` bắt buộc là `.xlsx` gồm 2 sheet `dang_ky` + `phong`, hoặc `.csv` cho `dang_ky`; `rooms_file` tùy chọn khi tải `.csv` riêng cho `phong` — nếu bỏ trống thì giữ danh sách phòng hiện có trong F11):

```json
{
  "dataset_id": "upload-20261201-01",
  "summary": { "students": 312, "subjects": 10, "enrollments": 1240, "rooms": 8 },
  "preview": [ { "row": 2, "mssv": "SV0001", "ma_mon": "CTDL", "ten_mon": "Cấu trúc dữ liệu" } ],
  "errors": [ { "row": 15, "column": "suc_chua", "message": "Sức chứa phải là số nguyên dương" } ],
  "warnings": [ { "message": "Đã bỏ 3 dòng trùng (mssv, ma_mon)" } ],
  "can_use": false
}
```

`POST /api/datasets/{dataset_id}/activate` → đặt làm bộ dữ liệu hiện hành.

Thư viện đọc file: `openpyxl` cho `.xlsx`, module `csv` chuẩn cho `.csv`. Giới hạn dung lượng file 5 MB.

## 6. Giao diện

- Vùng kéo thả file + nút **Tải file mẫu**.
- Bảng xem trước, 4 thẻ số liệu tổng, danh sách lỗi (đỏ) và cảnh báo (vàng) có số dòng.
- Trạng thái: chưa có file / đang đọc / có lỗi / sẵn sàng dùng.

## 7. Tiêu chí hoàn thành

- [ ] Đọc được cả `.xlsx` và `.csv` UTF-8 có tiếng Việt.
- [ ] Báo đúng số dòng khi thiếu dữ liệu hoặc sai kiểu.
- [ ] Bỏ dòng trùng và chuẩn hóa mã môn chữ hoa.
- [ ] File mẫu tải về mở được bằng Excel và nhập lại không lỗi.
- [ ] Có test cho 5 trường hợp: hợp lệ, thiếu cột, dòng trùng, sức chứa sai, ô bắt đầu bằng `=`.

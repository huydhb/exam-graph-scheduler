# F10 – Tạo bài toán (chọn bộ dữ liệu)

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Dữ liệu (`/datasets`), tab **Bộ dữ liệu** |
| **Phụ trách** | Hiếu (script dựng 4 bộ trong `backend/scripts`, `Source/datasets`), Nhật (giao diện chọn bộ dữ liệu) |
| **Ưu tiên** | Cao — cho người dùng có bài toán để thử ngay, không cần chuẩn bị file |
| **Liên quan** | F01 (cùng định dạng), F02, F08 |

## 1. Mục tiêu

Cho người dùng có ngay bài toán để thử mà không cần chuẩn bị file Excel: chọn 1 trong 4 bộ dữ liệu cố định rồi nạp làm bộ dữ liệu hiện hành. Muốn dùng bộ dữ liệu khác thì nhập file qua F01.

> Ứng dụng **không** có chức năng sinh dữ liệu ngẫu nhiên theo tham số. Bốn bộ cố định đủ cho minh họa, so sánh và đo hiệu năng; số liệu báo cáo nhờ vậy lặp lại được.

## 2. Bốn bộ dữ liệu cố định

| Bộ | Quy mô | Mục đích |
| :--- | :--- | :--- |
| **Nhỏ** | 10 môn, ~100 SV | Minh họa từng bước, quay video, kiểm tra tay |
| **Vừa** | 40 môn, ~800 SV, mật độ cạnh 25–35% | Quy mô cấp khoa |
| **Lớn** | 150 môn, ~3.000 SV | Đo hiệu năng, thử độ mượt của đồ thị |
| **Bẫy** | 8 môn: đồ thị Crown | Chứng minh DSATUR dùng ít ca hơn Welsh–Powell |

**Cách dựng bộ Bẫy:** 8 môn A1–A4, B1–B4; môn Ai và Bj có sinh viên chung **khi và chỉ khi i ≠ j** (mỗi cặp vài SV). Các môn trong file **xếp xen kẽ A1, B1, A2, B2, A3, B3, A4, B4**. Mọi môn đều bậc 3 nên Welsh–Powell xét theo thứ tự đầu vào và mỗi vòng chỉ tô được một cặp (Ai, Bi) → **4 ca**; DSATUR tô được thành hai phía → **2 ca** (tối ưu vì đồ thị hai phía).

> Nếu sắp lại môn theo mã (A1, A2, A3, A4, B1, …) thì Welsh–Powell cũng chỉ cần 2 ca và bộ Bẫy mất tác dụng — giữ đúng thứ tự xen kẽ.

## 3. Cách dựng bộ Nhỏ, Vừa, Lớn (script nội bộ)

Chỉ nhóm phát triển chạy script `backend/scripts/generate_datasets.py` **một lần** để tạo file; người dùng không gọi được từ giao diện hay API.

```text
1. Chia các môn thành vài "khoa"; mỗi khoa có môn chuyên ngành + vài môn đại cương dùng chung
2. Mỗi SV: chọn 1 khoa, lấy 2–4 môn của khoa
              + xác suất p1 học thêm 1 môn đại cương
              + xác suất p2 học thêm 1 môn khoa khác
   (chỉnh p1, p2 cho tới khi đạt mật độ mong muốn của từng bộ)
3. Dùng random.Random(seed) với seed cố định ghi trong script
4. In ra số cạnh và mật độ thực tế, ghi file vào Source/datasets/
```

Họ tên và MSSV trong các bộ đều là dữ liệu giả.

## 4. Giao diện

Theo màn **11 · F10 · Tạo bài toán** trên Figma:

- Thanh tab của trang Dữ liệu chỉ có **Nhập tệp** (F01) và **Bộ dữ liệu** (F10).
- Khối **Bộ dữ liệu** hiện 4 thẻ Nhỏ / Vừa / Lớn / Bẫy, mỗi thẻ ghi số môn, số SV, số cạnh hoặc mục đích.
- Bấm một thẻ để chọn, rồi bấm **Nạp bộ …**; thẻ đang dùng có nhãn **Đang chọn bộ …**.
- Thanh trên hiển thị nhãn **Dữ liệu** kèm tên bộ đang dùng (ví dụ "Bộ Nhỏ · 10 môn").

## 5. Dữ liệu & API

- `GET /api/datasets/samples` → danh sách 4 bộ kèm số môn, SV, cạnh.
- `POST /api/datasets/{dataset_id}/activate` → đặt bộ đã chọn làm bộ dữ liệu hiện hành (cập nhật `app_state.active_dataset_id`).
- File của 4 bộ cố định lưu tại `Source/datasets/{small,medium,large,counterexample}/` (thư mục `counterexample` là bộ Bẫy) cùng định dạng với F01.

## 6. Tiêu chí hoàn thành

- [ ] Chạy lại script với seed trong script → ra đúng các file đã commit.
- [ ] Bộ Vừa có mật độ trong khoảng 25–35%.
- [ ] Bộ Bẫy: Welsh–Powell 4 ca, DSATUR 2 ca (có test tự động).
- [ ] 4 bộ dữ liệu nhập lại qua F01 không lỗi.
- [ ] Nạp một bộ → trang Đồ thị, Thiết lập, Lịch thi đều đọc đúng bộ đó.

# F10 – Tạo bài toán (dữ liệu mẫu & sinh ngẫu nhiên)

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Dữ liệu (`/datasets`); nút "Dữ liệu minh họa" ở trang Đồ thị |
| **Phụ trách** | Hiếu (`backend/scripts`, `Source/datasets`), Nhật (giao diện chọn bộ, form sinh ngẫu nhiên) |
| **Ưu tiên** | Cao — cho người dùng có bài toán để thử ngay, không cần chuẩn bị file |
| **Liên quan** | F01 (cùng định dạng), F02, F08 |

## 1. Mục tiêu

Cho người dùng có ngay bài toán để thử mà không cần chuẩn bị file Excel: chọn 1 trong 4 bộ dữ liệu cố định, hoặc tự sinh bộ mới theo số môn, số sinh viên và mức độ xung đột.

## 2. Bốn bộ dữ liệu cố định

| Bộ | Quy mô | Mục đích |
| :--- | :--- | :--- |
| **Nhỏ** | 10 môn, ~100 SV | Minh họa từng bước, quay video, kiểm tra tay |
| **Vừa** | 40 môn, ~800 SV, mật độ cạnh 25–35% | Quy mô cấp khoa |
| **Lớn** | 150 môn, ~3.000 SV | Đo hiệu năng, thử độ mượt của đồ thị |
| **Bẫy** | 8 môn: đồ thị Crown | Chứng minh DSATUR dùng ít ca hơn Welsh–Powell |

**Cách dựng bộ Bẫy:** 8 môn A1–A4, B1–B4; môn Ai và Bj có sinh viên chung **khi và chỉ khi i ≠ j** (mỗi cặp vài SV). Các môn trong file **xếp xen kẽ A1, B1, A2, B2, A3, B3, A4, B4**. Mọi môn đều bậc 3 nên Welsh–Powell xét theo thứ tự đầu vào và mỗi vòng chỉ tô được một cặp (Ai, Bi) → **4 ca**; DSATUR tô được thành hai phía → **2 ca** (tối ưu vì đồ thị hai phía).

> Nếu sắp lại môn theo mã (A1, A2, A3, A4, B1, …) thì Welsh–Powell cũng chỉ cần 2 ca và bộ Bẫy mất tác dụng — giữ đúng thứ tự xen kẽ.

## 3. Sinh dữ liệu ngẫu nhiên

**Tham số:** số môn, số SV, số môn/SV (tối thiểu–tối đa), mức xung đột (Thấp / Vừa / Cao), `seed`.

```text
1. Chia các môn thành vài "khoa"; mỗi khoa có môn chuyên ngành + vài môn đại cương dùng chung
2. Mỗi SV: chọn 1 khoa, lấy 2–4 môn của khoa
              + xác suất p1 học thêm 1 môn đại cương
              + xác suất p2 học thêm 1 môn khoa khác
   (mức xung đột càng cao thì p1, p2 càng lớn)
3. Dùng random.Random(seed) để cùng seed luôn ra cùng dữ liệu
4. In ra số cạnh và mật độ thực tế
```

## 4. Dữ liệu & API

- `GET /api/datasets/samples` → danh sách 4 bộ kèm số môn, SV, cạnh.
- `POST /api/datasets/generate` — body `{ "subjects": 14, "students": 220, "per_student": [3, 5], "conflict_level": "medium", "seed": 42 }` → `dataset_id` và số liệu tổng.
- File của 4 bộ cố định lưu tại `Source/datasets/{small,medium,large,counterexample}/` (thư mục `counterexample` là bộ Bẫy) cùng định dạng với F01.

## 5. Tiêu chí hoàn thành

- [ ] Cùng `seed` → cùng dữ liệu.
- [ ] Bộ Vừa có mật độ trong khoảng 25–35%.
- [ ] Bộ Bẫy: Welsh–Powell 4 ca, DSATUR 2 ca (có test tự động).
- [ ] Bộ dữ liệu sinh ra nhập lại qua F01 không lỗi.

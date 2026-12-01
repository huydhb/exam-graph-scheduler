# F05 – Phân phòng theo sức chứa

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Lịch thi (`/timetable`) |
| **Phụ trách** | Quân (`algorithms/room_allocation.py`), Nhật (hiển thị phòng, cảnh báo) |
| **Ưu tiên** | Cao |
| **Liên quan** | F04 (môn theo ca), F11 (danh sách phòng), F09 (hiển thị) |

## 1. Mục tiêu

Sau khi tô màu, mỗi ca có một nhóm môn thi cùng lúc. F05 xếp các môn đó vào phòng cụ thể, không phòng nào vượt sức chứa, và cảnh báo khi ca nào thiếu phòng.

## 2. Quy định đã thống nhất

- Một môn **được chia ra nhiều phòng** trong cùng ca nếu đông hơn phòng lớn nhất.
- **Mỗi sinh viên chỉ ngồi một phòng.**
- **Mỗi phòng chứa một môn trong một ca** *(đề xuất — Quân xác nhận; nếu nhóm cho nhiều môn chung phòng thì thay bằng Bin Packing đầy đủ và sửa lại mục 3)*.

## 3. Thuật toán (First-Fit Decreasing theo môn)

```text
Với mỗi ca c:
    M = các môn của ca c, sắp theo sĩ số GIẢM dần        (Decreasing)
    P = các phòng đang bật (active = 1) còn trống, sắp theo sức chứa TĂNG dần
    Với mỗi môn m trong M:
        Tìm phòng đầu tiên p trong P có suc_chua(p) >= si_so(m)   (First-Fit)
        Nếu có: gán m -> p, bỏ p khỏi P
        Nếu không (môn quá đông):
            Lấy lần lượt các phòng LỚN nhất còn trống cho tới khi đủ chỗ
            Nếu hết phòng mà chưa đủ: vẫn xếp tối đa theo ghế còn lại,
                ghi cảnh báo "Ca c thiếu X chỗ (môn m)" và ghi nhận phần thiếu (shortage)
    Chia sinh viên theo thứ tự MSSV vào các phòng đã gán; SV chưa có ghế (nếu thiếu phòng) để room_id = null và bộ kiểm chứng (file 06) đánh dấu thiếu chỗ
```

- Vì phòng xét theo thứ tự tăng dần, phòng đầu tiên đủ chỗ chính là **phòng nhỏ nhất vừa đủ** → ít lãng phí ghế.
- Xếp môn đông trước để môn lớn không bị thiếu phòng do môn nhỏ chiếm mất.
- **Độ phức tạp** mỗi ca: $O(m\log m + p\log p + m \cdot p)$ với $m$ môn, $p$ phòng.

**Kiểm tra nhanh trước khi phân phòng:** tổng sĩ số các môn trong ca ≤ tổng sức chứa phòng, và số môn trong ca ≤ số phòng (theo quy định một phòng một môn). Nếu vi phạm → cảnh báo ngay, đề xuất: thêm phòng (F11), tăng số ca, hoặc chuyển một môn sang ca khác (dùng Gợi ý của F12).

## 4. Lưu đồ

```mermaid
flowchart TD
    A["Ca c: danh sách môn"] --> B["Sắp môn theo sĩ số giảm dần<br/>Sắp phòng theo sức chứa tăng dần"]
    B --> C["Lấy môn m tiếp theo"]
    C --> D{"Có phòng trống đủ chứa m?"}
    D -- Có --> E["Gán m vào phòng nhỏ nhất vừa đủ"]
    D -- Không --> F["Ghép các phòng lớn nhất còn trống"]
    F --> G{"Đủ chỗ?"}
    G -- Có --> H["Chia SV của m theo MSSV vào các phòng"]
    G -- Không --> W["Cảnh báo: ca c thiếu chỗ"]
    E --> I{"Còn môn?"}
    H --> I
    W --> I
    I -- Còn --> C
    I -- Hết --> Z["Kết quả phân phòng ca c"]
```

## 5. Dữ liệu & API

Kết quả nằm trong `GET /api/schedule`:

```json
{
  "slots": [
    { "color_id": 0, "date": "2026-12-14", "start": "07:30", "end": "09:30",
      "allocations": [
        { "subject_id": "MATH101", "room_id": "A2-201", "student_count": 60 },
        { "subject_id": "MATH101", "room_id": "A2-202", "student_count": 45 }
      ] }
  ],
  "warnings": [ { "color_id": 3, "message": "Ca 4 thiếu 25 chỗ ngồi" } ]
}
```

## 6. Tiêu chí hoàn thành

- [ ] Không phòng nào có số SV vượt sức chứa (test Room Capacity).
- [ ] Tổng SV của mỗi môn trên các phòng bằng đúng sĩ số môn.
- [ ] Mỗi sinh viên có đúng một phòng.
- [ ] Có cảnh báo đúng khi cố tình bớt phòng.

## 7. Câu hỏi Q&A có thể gặp

- *Vì sao xếp môn đông trước?* — Tránh trường hợp môn nhỏ chiếm phòng lớn rồi môn lớn không còn chỗ (đúng tinh thần First-Fit **Decreasing**).
- *Bài toán này có tối ưu không?* — Bin Packing tổng quát là NP-khó; FFD là heuristic nhanh và cho kết quả tốt trong thực tế.

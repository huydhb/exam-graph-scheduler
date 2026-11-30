# F04 – Tô màu đồ thị: Welsh–Powell & DSATUR

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Đồ thị & Mô phỏng (`/graph`) |
| **Phụ trách** | Quân (`algorithms/welsh_powell.py`, `algorithms/dsatur.py`) |
| **Ưu tiên** | Cao nhất — trọng tâm chấm điểm và Q&A |
| **Liên quan** | F02 (đầu vào), F11 (khóa ca), F07 (phát lại nhật ký), F05, F08, F12, F13 |

## 1. Mục tiêu

Gán cho mỗi môn một ca thi (màu) sao cho **hai môn có chung sinh viên không cùng ca**: với mọi cạnh $(u, v)$, $c(u) \ne c(v)$. Cố gắng dùng ít ca nhất có thể. Mỗi lần chạy trả về **nhật ký từng bước** để giao diện phát lại (F07).

> Bài toán tìm số màu nhỏ nhất $\chi(G)$ là NP-khó. Hai thuật toán dưới đây là **heuristic tham lam**: chạy nhanh, luôn cho lịch hợp lệ, nhưng số ca $k$ chỉ đảm bảo $\chi(G) \le k$.

## 2. Thuật toán Welsh–Powell

**Ý tưởng:** tô môn "khó" (bậc cao) trước; mỗi vòng tạo một ca mới và nhét vào đó càng nhiều môn không xung đột càng tốt.

```text
1. Sắp xếp đỉnh theo bậc giảm dần (bằng bậc: giữ thứ tự đầu vào)
2. c = 0
3. Trong khi còn đỉnh chưa tô:
       lop_c = set rỗng
       Với mỗi đỉnh v chưa tô, theo thứ tự đã sắp:
           Nếu v không kề đỉnh nào trong lop_c:
               color[v] = c ; thêm v vào lop_c ; ghi log
       c = c + 1
4. Số ca dùng = c
```

**Độ phức tạp:** sắp xếp $O(|V|\log|V|)$; mỗi vòng duyệt đỉnh và kiểm tra kề $O(|V| + |E|)$ → tổng $O(k(|V| + |E|))$ với $k$ là số ca.

## 3. Thuật toán DSATUR (Brélaz, 1979)

**Định nghĩa:** $d_{sat}(v)$ = số **màu khác nhau** đã xuất hiện ở các đỉnh kề với $v$.

**Ý tưởng:** luôn tô trước môn **ít lựa chọn ca nhất** (bị các môn kề "chiếm" nhiều ca khác nhau nhất), để tránh về sau bị kẹt phải mở ca mới.

```text
1. Mọi đỉnh chưa tô; d_sat(v) = 0
2. Trong khi còn đỉnh chưa tô:
       Chọn v chưa tô có d_sat(v) lớn nhất
           bằng nhau -> bậc trong đồ thị ban đầu lớn nhất
           vẫn bằng  -> đỉnh xuất hiện trước trong dữ liệu đầu vào
       mau_ke = { color[u] : u kề v, u đã tô }
       color[v] = số nhỏ nhất (0, 1, 2, ...) không thuộc mau_ke
       Ghi log (v, d_sat(v), color[v], lý do)
       Với mỗi u kề v chưa tô: cập nhật d_sat(u)
3. Số ca dùng = max(color) + 1
```

**Độ phức tạp:** cài đặt đơn giản (duyệt tìm max mỗi bước) $O(|V|^2 + |E|)$; đủ nhanh cho 150 môn. Để cập nhật $d_{sat}$ đúng, mỗi đỉnh giữ một `set` các màu kề.

> **Cách phá hòa** (bậc trong đồ thị ban đầu, rồi thứ tự đầu vào) là đề xuất trong kế hoạch — Quân xác nhận và **ghi rõ trong comment code**, vì kết quả thay đổi theo cách phá hòa.

## 4. Ví dụ chạy tay (đồ thị 4 môn ở F02)

Cạnh: A–B, A–C, B–C, C–D. Bậc: A=2, B=2, C=3, D=1.

**DSATUR:**

| Bước | d_sat (A, B, C, D) trước khi chọn | Chọn | Lý do | Gán |
| :---: | :--- | :---: | :--- | :---: |
| 1 | 0, 0, 0, 0 | C | Mọi d_sat = 0, C bậc lớn nhất (3) | Ca 1 |
| 2 | 1, 1, –, 1 | A | d_sat = 1 bằng nhau; A, B bậc 2 > D; A đứng trước B | Ca 2 |
| 3 | –, 2, –, 1 | B | d_sat(B) = 2 lớn nhất (kề Ca 1 và Ca 2) | Ca 3 |
| 4 | –, –, –, 1 | D | Còn lại D; kề C (Ca 1) → ca nhỏ nhất trống là Ca 2 | Ca 2 |

→ **3 ca**; vì A, B, C là tam giác nên 3 ca là tối ưu.

**Welsh–Powell:** thứ tự C(3), A(2), B(2), D(1). Ca 1: C (A, B, D đều kề C). Ca 2: A, rồi D (D không kề A). Ca 3: B. → **3 ca**.

**Ví dụ DSATUR thắng:** bộ dữ liệu Bẫy (đồ thị Crown 8 đỉnh, thứ tự đầu vào A1, B1, A2, B2…) — Welsh–Powell dùng **4 ca**, DSATUR dùng **2 ca** (xem F10).

## 5. Khóa ca cố định (từ F11)

Các môn bị khóa được **tô trước** với ca đã chọn (tiền tô màu), sau đó thuật toán tô các môn còn lại như bình thường, coi môn bị khóa như đỉnh đã tô. Nếu hai môn bị khóa cùng ca mà có cạnh nối → báo lỗi cấu hình, không chạy.

## 6. Dữ liệu & API

`POST /api/runs` — body `{ "algorithm": "dsatur" }` (hoặc `"welsh_powell"`):

```json
{
  "run_id": "run-07",
  "algorithm": "dsatur",
  "nodes": [ { "id": "C", "name": "...", "student_count": 3, "degree": 3, "color_id": 0, "room_id": null } ],
  "edges": [ { "source": "A", "target": "C", "weight": 1 } ],
  "steps": [
    { "step": 1, "algorithm": "dsatur", "active_node": "C", "dsat_value": 0, "assigned_color": 0,
      "explanation": "Mọi môn có d_sat = 0, chọn C vì bậc lớn nhất (3). Gán Ca 1." },
    { "step": 3, "algorithm": "dsatur", "active_node": "B", "dsat_value": 2, "assigned_color": 2,
      "explanation": "B có d_sat = 2 lớn nhất vì kề Ca 1 (C) và Ca 2 (A). Ca 1, Ca 2 đã bị chiếm nên gán Ca 3." }
  ],
  "metrics": { "colors_used": 3, "execution_time_ms": 0.21, "total_conflicts": 0, "is_valid": true }
}
```

- Trường `explanation` luôn nêu: **vì sao chọn môn này** và **vì sao không dùng được các ca nhỏ hơn**.
- `colors_used` là "số ca thuật toán dùng" (không đặt tên `chromatic_number` cho trường mới; nếu giữ tên cũ ở Thẻ 05 thì ghi chú rõ ý nghĩa).

## 7. Tiêu chí hoàn thành

- [ ] Ví dụ mục 4 ra đúng thứ tự và đúng ca như bảng.
- [ ] Bộ Bẫy: Welsh–Powell 4 ca, DSATUR 2 ca.
- [ ] Mọi bộ dữ liệu: 0 cạnh trùng ca (test Zero-Conflict), mọi môn đều có ca.
- [ ] Không import thư viện đồ thị; mỗi hàm ≤ ~40 dòng, có comment tiếng Việt.
- [ ] Nhật ký có đúng $|V|$ bước, mỗi bước 1 môn.

## 8. Câu hỏi Q&A có thể gặp

- *$d_{sat}$ khác bậc chỗ nào?* — Bậc đếm số **môn** kề (cố định); $d_{sat}$ đếm số **ca khác nhau** đã có ở các môn kề (thay đổi sau mỗi bước).
- *Vì sao chọn $d_{sat}$ lớn nhất?* — Môn đó còn ít ca trống nhất, để sau dễ bị kẹt phải mở ca mới.
- *DSATUR có luôn tối ưu không?* — Không. Tối ưu với đồ thị hai phía (ví dụ bộ Bẫy) nhưng không tối ưu với mọi đồ thị.
- *Vì sao "ca nhỏ nhất còn trống"?* — Để dồn môn vào ít ca nhất, hạn chế mở ca mới.
- *Hai thuật toán có cho lịch sai không?* — Không: mỗi lần gán đều loại các ca của môn kề, nên luôn hợp lệ.

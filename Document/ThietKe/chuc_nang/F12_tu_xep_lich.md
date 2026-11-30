# F12 – Tự xếp lịch: Kiểm tra & Gợi ý

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Tự xếp lịch (`/practice`) |
| **Phụ trách** | Nhật (giao diện kéo thả, hiển thị kết quả — `features/practice`), Quân (thuật toán kiểm tra, gợi ý, khả thi — `algorithms/validators.py`, `algorithms/hint.py`) |
| **Ưu tiên** | Cao — đáp ứng trực tiếp gợi ý Sudoku của giảng viên |
| **Liên quan** | F02, F04 (DSATUR), F09 (dùng chung bộ kiểm tra), F11 (giới hạn K), F13 (clique) |

## 1. Mục tiêu

Người dùng **tự xếp** từng môn vào ca như chơi Sudoku. Hệ thống:
1. **Kiểm tra** lịch đang xếp có hợp lệ không.
2. Trả lời **có xếp được trong K ca không**.
3. **Gợi ý bước tiếp theo** và giải thích vì sao.

| Sudoku | ExamGraph |
| :--- | :--- |
| Kiểm tra bàn chơi | Kiểm tra trùng sinh viên trong cùng ca |
| Màn chơi giải được không | Xếp được trong K ca không |
| Gợi ý bước tiếp theo | Nên xếp môn nào, vào ca nào, vì sao |

Bản demo HTML chạy thử (tính bằng JavaScript) đã có, dùng làm mẫu giao diện và logic.

## 2. Giao diện

- Cột trái: các môn **chưa xếp** (thẻ môn: mã, tên, sĩ số, bậc).
- Giữa: các cột **Ca 1 … Ca K**, kéo thả môn vào ca (hoặc bấm môn rồi bấm ca — dùng được trên điện thoại).
- Phải: đồ thị thu nhỏ (F06) tô theo lịch đang xếp, khung **Gợi ý**, khung **Kết quả kiểm tra**.
- Thanh trạng thái: số xung đột · số môn chưa xếp · số ca đang dùng / K.
- Nút: **Gợi ý**, **Áp dụng gợi ý**, **Kiểm tra**, **Xếp tự động phần còn lại** (DSATUR tiếp tục từ lịch đang có), **Hoàn tác**, **Làm lại**. Đếm số lần dùng gợi ý; xếp xong không xung đột hiện "Hoàn thành với n ca".

## 3. Kiểm tra (Validate)

- **Ngay khi thả:** nếu môn vừa thả có môn kề cùng ca → cả hai thẻ viền đỏ, rê chuột xem "Trùng với LTDT: 17 SV".
- **Khi bấm Kiểm tra**, trả về:
  - danh sách cặp môn xung đột (cùng ca, có cạnh) kèm số SV trùng;
  - các môn chưa xếp;
  - số SV thi quá N môn/ngày (ràng buộc mềm);
  - kết luận **xếp được trong K ca** (mục 4).

## 4. Xếp được trong K ca không? (3 mức)

```text
1. Chạy DSATUR trên toàn đồ thị -> k_ds
   Nếu k_ds <= K: ĐƯỢC  (trả lịch mẫu làm bằng chứng)
2. Tìm clique lớn nhất (F13) -> Q
   Nếu |Q| > K: KHÔNG ĐƯỢC  (các môn trong Q đôi một trùng nhau, cần |Q| ca khác nhau)
3. Nếu số môn nhỏ (<= ~30): quay lui thử mọi cách tô K màu, có giới hạn số bước
       Tìm được -> ĐƯỢC ; thử hết không được -> KHÔNG ĐƯỢC
4. Còn lại: CHƯA KẾT LUẬN ĐƯỢC
```

> Không bao giờ kết luận "không xếp được" chỉ vì DSATUR cần nhiều hơn K ca — DSATUR là heuristic.

## 5. Gợi ý bước tiếp theo (Hint)

```text
1. Nếu đang có xung đột:
       Lấy cặp xung đột nhiều SV nhất (u, v)
       Thử chuyển u hoặc v sang ca nhỏ nhất (<= K) không trùng môn kề
       -> "Chuyển X từ Ca a sang Ca b"
       Không chuyển được -> "Gỡ X về danh sách chờ hoặc tăng K"
2. Nếu hết môn chưa xếp: "Đã xếp xong, dùng n ca"
3. Ngược lại (đúng một bước DSATUR trên lịch đang xếp):
       Chọn môn chưa xếp có d_sat lớn nhất (bằng nhau: bậc lớn hơn, rồi thứ tự đầu vào)
       Ca đề xuất = ca nhỏ nhất <= K không bị môn kề chiếm
       Nếu không còn ca nào:
           Tìm ca s chỉ có MỘT môn kề Y chặn, và Y chuyển được sang ca khác
           -> "Chuyển Y sang Ca t, rồi xếp X vào Ca s"
           Không có -> "Cần mở thêm Ca K+1"
```

Ví dụ lời gợi ý: *"Nên xếp CTDL trước vì d_sat = 3: các môn trùng SV với nó đã chiếm 3 ca khác nhau, đây là môn còn ít lựa chọn nhất. Ca 4 là ca nhỏ nhất còn trống."*

Khung gợi ý kèm bảng các môn chưa xếp: $d_{sat}$, bậc, môn được chọn tô nổi.

## 6. Dữ liệu & API

Lịch đang xếp gửi lên dạng `{ "assignment": { "CTDL": 0, "LTDT": 1 }, "k": 5 }` (môn chưa xếp không có trong `assignment`).

- `POST /api/validate` → `{ "conflicts": [ { "a": "CTDL", "b": "LTDT", "students": 17 } ], "unassigned": ["VAN"], "heavy_students": 4 }`
- `POST /api/feasibility` → `{ "result": "yes" | "no" | "unknown", "reason": "...", "clique": [...], "sample_assignment": { ... } }`
- `POST /api/hint` → `{ "type": "assign" | "fix_conflict" | "swap" | "need_new_slot" | "done", "subject_id": "CTDL", "to_color": 3, "other_subject": null, "explanation": "...", "candidates": [ { "subject_id": "CTDL", "dsat": 3, "degree": 5 } ] }`

## 7. Tiêu chí hoàn thành

- [ ] Kéo hai môn trùng SV vào cùng ca → báo đỏ ngay.
- [ ] Bấm Gợi ý liên tục từ đầu đến hết → lịch hợp lệ, số ca bằng kết quả DSATUR.
- [ ] Bộ Bẫy với K = 2 → "Được"; bộ có clique 4 với K = 3 → "Không được" và chỉ ra 4 môn.
- [ ] Gợi ý khi đang có xung đột luôn ưu tiên sửa xung đột.

## 8. Câu hỏi Q&A có thể gặp

- *Gợi ý dựa vào đâu?* — Chính là một bước của DSATUR áp dụng lên lịch người dùng đang xếp.
- *Vì sao có mức "chưa kết luận"?* — Kiểm tra chính xác là bài toán NP-khó; với dữ liệu lớn không thể thử hết mọi cách trong thời gian ngắn.

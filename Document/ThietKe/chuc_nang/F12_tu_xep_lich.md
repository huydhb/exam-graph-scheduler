# F12 – Tự xếp lịch: Kiểm tra & Gợi ý

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Tự xếp lịch (`/practice`) |
| **Phụ trách** | Nhật (giao diện kéo thả, hiển thị kết quả — `features/practice`), Quân (thuật toán kiểm tra, gợi ý, khả thi — `algorithms/validators.py`, `algorithms/hint.py`) |
| **Ưu tiên** | Cao — giúp người dùng hiểu bài toán qua tự tay xếp, có kiểm tra và gợi ý |
| **Liên quan** | F02, F04 (DSATUR), F09 (dùng chung bộ kiểm tra), F11 (giới hạn K), F13 (clique) |

## 1. Mục tiêu

Người dùng **tự xếp** từng môn vào ca. Hệ thống:
1. **Kiểm tra** lịch đang xếp có hợp lệ không (trùng sinh viên trong cùng ca).
2. Trả lời **có xếp được trong K ca không**.
3. **Gợi ý bước tiếp theo** (nên xếp môn nào, vào ca nào) và giải thích vì sao.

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

Cần tính cả **khóa ca cố định** (`fixed_assignments` từ F11). Cờ `respect_current` quyết định phạm vi: `false` (mặc định) kiểm tra toàn bộ đề bài kèm khóa ca có xếp được trong $K$ ca (`color_id` $\in \{0, \dots, K-1\}$) không; `true` kiểm tra lịch người dùng đang xếp dở `assignment` có mở rộng tiếp được trong $K$ ca không.

```text
0. Tiền tô màu từ fixed_assignments (và assignment nếu respect_current = true)
   Nếu có hai môn kề nhau cùng ca hoặc có color_id >= K: KHÔNG ĐƯỢC
1. Chạy DSATUR trên các môn còn lại từ trạng thái tiền tô -> k_ds (với mọi color_id < K)
   Nếu toàn bộ đạt color_id < K: ĐƯỢC  (trả lịch mẫu làm bằng chứng)
2. Nếu không ràng buộc thêm bởi lịch dở dang (respect_current = false):
       Tìm clique lớn nhất (F13) -> Q
       Nếu |Q| > K: KHÔNG ĐƯỢC  (các môn trong Q đôi một trùng nhau, cần |Q| ca khác nhau)
3. Nếu số môn chưa tô <= 30: quay lui thử mọi cách tô với K màu {0, ..., K-1} (giới hạn 200.000 bước)
       Tìm được -> ĐƯỢC ; vét cạn hết (chưa chạm giới hạn bước) mà không được -> KHÔNG ĐƯỢC
4. Còn lại: CHƯA KẾT LUẬN ĐƯỢC
```

> Không bao giờ kết luận "không xếp được" chỉ vì DSATUR cần nhiều hơn K ca — DSATUR là heuristic.

## 5. Gợi ý bước tiếp theo (Hint)

Mọi ca hợp lệ đều có `color_id` $\in \{0, \dots, K-1\}$ (hiển thị **Ca 1 … Ca K**). **Không** đề xuất di chuyển hoặc đổi chỗ các môn đang bị khóa cố định (`fixed_assignments` từ F11).

```text
1. Nếu đang có xung đột:
       Lấy cặp xung đột nhiều SV nhất (u, v)
       Thử chuyển u hoặc v (không bị khóa ca) sang ca nhỏ nhất (color_id < K) không trùng môn kề
       -> "Chuyển X từ Ca a sang Ca b"
       Không chuyển được -> "Gỡ X về danh sách chờ hoặc tăng K"
2. Nếu hết môn chưa xếp: "Đã xếp xong, dùng n ca"
3. Ngược lại (đúng một bước DSATUR trên lịch đang xếp):
       Chọn môn chưa xếp có d_sat lớn nhất (bằng nhau: bậc lớn hơn, rồi thứ tự đầu vào)
       Ca đề xuất = ca nhỏ nhất (color_id < K) không bị môn kề chiếm
       Nếu không còn ca nào:
           Tìm ca s < K chỉ có MỘT môn kề Y (không bị khóa ca) chặn, và Y chuyển được sang ca khác t < K
           -> actions: [chuyển Y -> t, xếp X -> s] ("Chuyển Y sang Ca t, rồi xếp X vào Ca s")
           Không có -> "Cần mở thêm Ca K+1"
```

Ví dụ lời gợi ý: *"Nên xếp CTDL trước vì d_sat = 3: các môn trùng SV với nó đã chiếm 3 ca khác nhau, đây là môn còn ít lựa chọn nhất. Ca 4 là ca nhỏ nhất còn trống."*

Khung gợi ý kèm bảng các môn chưa xếp: $d_{sat}$, bậc, môn được chọn tô nổi.

## 6. Dữ liệu & API

Lịch đang xếp gửi lên dạng `{ "assignment": { "CTDL": 0, "LTDT": 1 }, "k": 5 }` (môn chưa xếp không có trong `assignment`).

- `POST /api/validate` → `{ "conflicts": [ { "a": "CTDL", "b": "LTDT", "student_count": 17 } ], "unassigned": ["VAN"], "heavy_students": 4 }`
- `POST /api/feasibility` (body thêm `"respect_current": false`) → `{ "result": "yes" | "no" | "unknown", "reason": "...", "clique": [...], "sample_assignment": { ... } }`
- `POST /api/hint` →
  ```json
  {
    "type": "assign" | "fix_conflict" | "swap" | "need_new_slot" | "done",
    "actions": [ { "subject_id": "CTDL", "from_color": null, "to_color": 3 } ],
    "explanation": "...",
    "candidates": [ { "subject_id": "CTDL", "dsat": 3, "degree": 5 } ]
  }
  ```
  *(Với `swap`, `actions` chứa 2 phần tử theo đúng thứ tự thực hiện: đổi chỗ môn chặn trước, xếp môn mới sau; nút **Áp dụng gợi ý** chỉ cần chạy lần lượt mảng `actions`. Với `need_new_slot` hoặc `done`, `actions` là `[]`.)*
- `POST /api/practice/auto-complete` — body `{ "assignment": { ... } }` → chạy DSATUR điền tiếp các môn chưa xếp (giữ nguyên `assignment` và `fixed_assignments`; trả HTTP 400 nếu lịch đang xếp có xung đột).
- `POST /api/practice/save` — body `{ "assignment": { ... } }` → kiểm chứng hợp lệ, lưu vào `algorithm_runs` với `algorithm = "manual"`, chạy phân phòng F05 và đặt làm lịch hiện hành.

## 7. Tiêu chí hoàn thành

- [ ] Kéo hai môn trùng SV vào cùng ca → báo đỏ ngay.
- [ ] Bấm Gợi ý liên tục từ đầu đến hết → lịch hợp lệ, số ca bằng kết quả DSATUR.
- [ ] Bộ Bẫy với K = 2 → "Được"; bộ có clique 4 với K = 3 → "Không được" và chỉ ra 4 môn.
- [ ] Gợi ý khi đang có xung đột luôn ưu tiên sửa xung đột.

## 8. Câu hỏi Q&A có thể gặp

- *Gợi ý dựa vào đâu?* — Chính là một bước của DSATUR áp dụng lên lịch người dùng đang xếp.
- *Vì sao có mức "chưa kết luận"?* — Kiểm tra chính xác là bài toán NP-khó; với dữ liệu lớn không thể thử hết mọi cách trong thời gian ngắn.

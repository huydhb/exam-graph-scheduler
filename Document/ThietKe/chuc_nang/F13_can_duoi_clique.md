# F13 – "Vì sao không thể ít ca hơn?" (cận dưới bằng clique)

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Đồ thị & Mô phỏng (`/graph`); kết luận hiện cả ở So sánh |
| **Phụ trách** | Quân (`algorithms/clique.py`, API), Huy (tô nổi clique trên Cytoscape) |
| **Ưu tiên** | Cao — câu trả lời mạnh nhất khi bị hỏi về sắc số |
| **Liên quan** | F02, F04, F08, F12 (kiểm tra K ca) |

## 1. Mục tiêu

Trả lời câu hỏi *"Có thể xếp ít ca hơn không?"* bằng một bằng chứng nhìn thấy được trên đồ thị.

## 2. Cơ sở lý thuyết

- **Clique:** tập đỉnh đôi một kề nhau. $\omega(G)$ = kích thước clique lớn nhất.
- Các môn trong một clique **đôi một trùng sinh viên**, nên phải nằm ở các ca **khác nhau** → cần ít nhất $\omega(G)$ ca.
- Với $k$ là số ca thuật toán dùng: $\omega(G) \le \chi(G) \le k$.
  - $\omega(G) = k$ → **chứng minh được lịch đã tối ưu**.
  - $\omega(G) < k$ → **chưa chứng minh được** là tối ưu (có thể tối ưu, có thể chưa).

## 3. Thuật toán Bron–Kerbosch có chốt (pivot)

```text
BK(R, P, X):                     # R: clique đang xây, P: ứng viên, X: đã xét
    Nếu P và X đều rỗng:
        Nếu |R| > |best|: best = R
        return
    Nếu |R| + |P| <= |best|: return            # cắt nhánh, không thể tốt hơn
    Chọn đỉnh chốt u trong P ∪ X có nhiều đỉnh kề trong P nhất
    Với mỗi v trong P \ N(u):
        BK(R ∪ {v}, P ∩ N(v), X ∩ N(v))
        P = P \ {v} ; X = X ∪ {v}

Gọi BK({}, V, {})
```

- Cài bằng `set` của Python; đếm số lần gọi, vượt giới hạn (ví dụ 200.000) thì dừng và trả `best` hiện tại — vẫn là **cận dưới hợp lệ**, chỉ có thể chưa phải lớn nhất.
- Bài toán tìm clique lớn nhất cũng NP-khó, nhưng đồ thị xếp lịch thực tế (vài chục – 150 đỉnh) chạy rất nhanh nhờ cắt nhánh.

## 4. Dữ liệu & API

`GET /api/lower-bound`:

```json
{
  "clique": ["CTDL", "LTDT", "CSDL", "MMT"],
  "lower_bound": 4,
  "is_exact": true,
  "welsh_powell_colors": 5,
  "dsatur_colors": 4,
  "welsh_powell_optimal": false,
  "dsatur_optimal": true,
  "explanation": "Cần ít nhất 4 ca vì 4 môn này đôi một trùng sinh viên. DSATUR dùng 4 ca nên đã tối ưu."
}
```

`is_exact = false` khi dừng do giới hạn số bước. Lưu ý F13 tính $\omega(G)$ trên đồ thị xung đột $G$ (không tính ràng buộc khóa ca cố định từ F11).

## 5. Giao diện

- Nút **"Vì sao không thể ít ca hơn?"** trên trang Đồ thị.
- Các đỉnh trong clique có viền đậm màu nhấn, các cạnh giữa chúng làm nổi.
- Thẻ kết luận: cận dưới, số ca từng thuật toán, trạng thái "Đã tối ưu" / "Chưa chứng minh được".

## 6. Tiêu chí hoàn thành

- [ ] Ví dụ 4 môn (F02): clique {A, B, C}, cận dưới 3, cả hai thuật toán 3 ca → đã tối ưu.
- [ ] Bộ Bẫy: clique 2, DSATUR 2 → tối ưu; Welsh–Powell 4 → chưa tối ưu.
- [ ] Các môn trả về thật sự đôi một kề nhau (có test).

## 7. Câu hỏi Q&A có thể gặp

- *Vì sao $\omega(G) \le \chi(G)$?* — Các đỉnh trong clique đôi một kề nhau nên cần màu khác nhau.
- *Nếu $\omega(G) < k$ thì lịch có tệ không?* — Không chắc: có đồ thị cần nhiều màu hơn clique lớn nhất (ví dụ chu trình 5 đỉnh: $\omega = 2$ nhưng $\chi = 3$).

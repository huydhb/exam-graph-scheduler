# F14 – Thử nhiều thứ tự đỉnh ngẫu nhiên

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | So sánh (`/benchmark`) |
| **Phụ trách** | Quân (`algorithms/random_orders.py`, API), Nhật (biểu đồ Recharts) |
| **Ưu tiên** | Trung bình – cao — bằng chứng cho phần phản biện |
| **Liên quan** | F04, F08, F10 |

## 1. Mục tiêu

Chứng minh bằng hình ảnh rằng **thứ tự chọn đỉnh quyết định số ca** khi tô tham lam. Từ đó giải thích vì sao cần thuật toán có chiến lược chọn đỉnh (Welsh–Powell theo bậc, DSATUR theo độ bão hòa) thay vì tô theo thứ tự nhập.

## 2. Thuật toán

```text
Đầu vào: đồ thị G, số lần n (mặc định 100; giới hạn 1 <= n <= 1000), seed
# Đánh giá trên đồ thị xung đột thuần (không áp khóa ca) để cô lập ảnh hưởng của thứ tự chọn đỉnh
rng = random.Random(seed)
dem = dict()                              # số ca -> số lần
Lặp n lần:
    thu_tu = danh sách đỉnh, rng.shuffle(thu_tu)
    color = {}
    Với v theo thu_tu:
        mau_ke = { color[u] : u kề v, u đã tô }
        color[v] = số nhỏ nhất không thuộc mau_ke
    k = (max(color.values()) + 1) if color else 0 ; dem[k] += 1
Trả về dem, min, max, trung bình, kèm số ca của Welsh–Powell và DSATUR
```

**Độ phức tạp:** $O(n \cdot (|V| + |E|))$ — 100 lần trên bộ Lớn vẫn dưới vài giây.

## 3. Dữ liệu & API

`GET /api/random-orders?dataset=medium&n=100&seed=42`:

```json
{
  "n": 100, "seed": 42,
  "histogram": { "7": 9, "8": 48, "9": 35, "10": 8 },
  "best": 7, "worst": 10, "mean": 8.42,
  "welsh_powell_colors": 8,
  "dsatur_colors": 7
}
```

*(Số liệu trên chỉ là ví dụ định dạng.)*

## 4. Giao diện

- Biểu đồ cột: trục ngang = số ca, trục dọc = số lần (trong n lần thử).
- Hai đường dọc đánh dấu vị trí Welsh–Powell và DSATUR.
- Ô nhập n và seed; nút **Chạy lại**.
- Câu kết luận tự sinh, ví dụ: *"Trong 100 thứ tự ngẫu nhiên, 43% cần ≥ 9 ca; DSATUR chỉ cần 7 ca."*

## 5. Tiêu chí hoàn thành

- [ ] Cùng seed → cùng biểu đồ.
- [ ] Mọi lần thử đều cho lịch hợp lệ (test Zero-Conflict).
- [ ] Số liệu bộ Vừa và Lớn đưa vào bảng thực nghiệm Chương 4.

## 6. Câu hỏi Q&A có thể gặp

- *Vì sao thứ tự ảnh hưởng số màu?* — Tô tham lam chỉ nhìn các đỉnh đã tô trước nó; tô sai thứ tự có thể buộc phải mở màu mới mà nếu đổi thứ tự thì không cần.
- *Có tồn tại thứ tự cho ra đúng $\chi(G)$ không?* — Có: luôn có ít nhất một thứ tự mà tô tham lam dùng đúng $\chi(G)$ màu, nhưng không biết trước thứ tự đó.

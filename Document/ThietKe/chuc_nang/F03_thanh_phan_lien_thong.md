# F03 – Thành phần liên thông (BFS)

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Đồ thị & Mô phỏng (`/graph`) |
| **Phụ trách** | Quân (`algorithms/bfs_components.py`), Huy (tô viền theo cụm) |
| **Ưu tiên** | Trung bình |
| **Liên quan** | F02 (đầu vào), F06 (hiển thị) |

## 1. Mục tiêu

Tìm các **cụm môn độc lập** — các nhóm môn không có sinh viên chung với nhau. Ý nghĩa thực tế: các cụm khác nhau (thường là các khoa khác nhau) có thể xếp lịch riêng và thi song song mà không lo trùng.

## 2. Thuật toán

```text
Đầu vào: danh sách kề ke
1. da_tham = set rỗng ; cac_cum = []
2. Với mỗi đỉnh s (theo thứ tự đầu vào):
       Nếu s chưa thăm:
           cum = [] ; q = deque([s]) ; đánh dấu s
           Trong khi q khác rỗng:
               u = q.popleft() ; thêm u vào cum
               Với mỗi v kề u chưa thăm:
                   đánh dấu v ; q.append(v)
           thêm cum vào cac_cum
3. Trả về cac_cum (sắp theo kích thước giảm dần)
```

- **Độ phức tạp:** $O(|V| + |E|)$.
- Dùng `collections.deque` (hàng đợi), **không** dùng thư viện đồ thị.

## 3. Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu"] --> B{"Còn đỉnh chưa thăm?"}
    B -- Không --> Z["Trả về danh sách cụm"]
    B -- Có --> C["Lấy đỉnh s, đưa vào hàng đợi, đánh dấu"]
    C --> D{"Hàng đợi rỗng?"}
    D -- Rỗng --> E["Lưu cụm vừa tìm"] --> B
    D -- Chưa --> F["Lấy u ra khỏi hàng đợi, thêm vào cụm"]
    F --> G["Đưa các đỉnh kề u chưa thăm vào hàng đợi, đánh dấu"]
    G --> D
```

## 4. Dữ liệu & API

Trả kèm trong `GET /api/graph`:

```json
"components": [ ["CTDL", "LTDT", "CSDL", "MMT"], ["VHVN", "NNH"], ["GDTC"] ]
```

## 5. Giao diện

- Ô số liệu "**N thành phần liên thông**" trên trang Đồ thị và Tổng quan.
- Nút **Xem theo cụm**: mỗi cụm một khung viền riêng, kèm dòng "Các cụm này không chung sinh viên — có thể thi song song".

## 6. Tiêu chí hoàn thành

- [ ] Đồ thị liên thông → 1 cụm; có đỉnh cô lập → đỉnh đó là 1 cụm riêng.
- [ ] Tổng số đỉnh của các cụm bằng $|V|$, các cụm không giao nhau.
- [ ] Có test với đồ thị 3 cụm.

## 7. Câu hỏi Q&A có thể gặp

- *BFS khác DFS chỗ nào?* — BFS dùng **hàng đợi**, thăm theo từng lớp gần đỉnh xuất phát trước; DFS dùng ngăn xếp/đệ quy, đi sâu trước. Cả hai đều tìm được thành phần liên thông.
- *Tách cụm có làm giảm số ca không?* — **Không.** Số ca cần dùng bằng số ca lớn nhất trong các cụm, vì các cụm độc lập có thể dùng chung các ca. Lợi ích là dễ phân tích, hiển thị và thi song song.

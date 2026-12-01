# F02 – Dựng đồ thị xung đột

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Đồ thị & Mô phỏng (`/graph`), số liệu hiện ở Tổng quan |
| **Phụ trách** | Quân (`backend/app/algorithms/graph_builder.py`) |
| **Ưu tiên** | Cao nhất — mọi thuật toán đều dùng |
| **Liên quan** | F01, F10 (đầu vào); F03, F04, F06, F12, F13, F14 (dùng đồ thị) |

## 1. Mục tiêu

Chuyển danh sách đăng ký thi thành **đồ thị vô hướng có trọng số** $G = (V, E, w)$ — mô hình toán học trung tâm của đồ án.

## 2. Mô hình hóa

| Thực tế | Đồ thị |
| :--- | :--- |
| Môn thi | Đỉnh $v \in V$ |
| Hai môn có ít nhất 1 sinh viên học chung | Cạnh $(u, v) \in E$ |
| Số sinh viên học chung hai môn | Trọng số $w(u, v)$ |
| Số môn trùng sinh viên với môn $v$ | Bậc $\deg(v)$ |
| Số sinh viên thi môn $v$ | `student_count` của đỉnh |
| Ca thi | Màu |

**Ví dụ nhỏ (dùng cho báo cáo):** SV1 học {A, B}, SV2 học {A, C}, SV3 học {B, C}, SV4 học {C, D}.
→ Cạnh: (A,B)=1, (A,C)=1, (B,C)=1, (C,D)=1. Bậc: A=2, B=2, C=3, D=1. Ba môn A, B, C đôi một trùng nhau (tam giác) nên cần ít nhất 3 ca.

## 3. Thuật toán dựng đồ thị

```text
Đầu vào: tập môn V và danh sách (mssv, ma_mon)
1. mon_cua_sv = dict: mssv -> set các môn          (bỏ trùng tự nhiên)
2. si_so = dict: ma_mon -> số SV (mặc định 0 cho mọi môn trong V)
3. ke = { v: {} với mọi v thuộc V }                (khởi tạo đủ đỉnh, giữ đỉnh cô lập)
4. Với mỗi sinh viên s:
       L = danh sách môn của s (sắp xếp)
       Với mọi cặp (u, v) trong L, u < v:
           ke[u][v] += 1 ; ke[v][u] += 1
5. deg(v) = len(ke[v])
6. Mật độ = 2|E| / (|V|·(|V|−1)) nếu |V| >= 2, ngược lại bằng 0.0
```

- **Độ phức tạp:** $O\left(\sum_s c_s^2\right)$ với $c_s$ là số môn của sinh viên $s$ — thường nhỏ (4–8 môn/SV) nên rất nhanh.
- Ma trận kề chỉ dựng khi cần hiển thị (bộ Nhỏ/Vừa); bộ Lớn dùng danh sách kề.
- Môn không trùng với môn nào vẫn là đỉnh (đỉnh cô lập, bậc 0).

## 4. Lưu đồ

```mermaid
flowchart TD
    A["Danh sách (mssv, ma_mon)"] --> B["Gom môn theo từng sinh viên"]
    B --> C["Đếm sĩ số từng môn"]
    C --> D["Duyệt từng sinh viên"]
    D --> E["Sinh mọi cặp môn của sinh viên đó"]
    E --> F["Cộng 1 vào trọng số cạnh của cặp"]
    F --> G{"Còn sinh viên?"}
    G -- Còn --> D
    G -- Hết --> H["Tính bậc, mật độ<br/>Trả về nodes + edges"]
```

## 5. Dữ liệu & API

`GET /api/graph` (bộ dữ liệu hiện hành):

```json
{
  "nodes": [ { "id": "CTDL", "name": "Cấu trúc dữ liệu", "student_count": 98, "degree": 5, "color_id": null, "room_ids": [] } ],
  "edges": [ { "source": "CTDL", "target": "LTDT", "weight": 17 } ],
  "metrics": { "vertices": 10, "edges": 18, "density": 0.4, "max_degree": 5, "isolated": [] },
  "components": [ ["CTDL", "LTDT", "..."] ]
}
```

Trường `components` do F03 cung cấp.

## 6. Tiêu chí hoàn thành

- [ ] Ví dụ 4 sinh viên ở mục 2 ra đúng cạnh, trọng số, bậc.
- [ ] Đăng ký trùng không làm tăng trọng số.
- [ ] Bộ Lớn (150 môn, ~3.000 SV) dựng xong dưới 1 giây.
- [ ] Test: đồ thị đối xứng (`ke[u][v] == ke[v][u]`), không có khuyên (`u != v`).

## 7. Câu hỏi Q&A có thể gặp

- *Vì sao là đồ thị vô hướng?* — Quan hệ "trùng sinh viên" có tính đối xứng.
- *Trọng số dùng để làm gì?* — Không ảnh hưởng tô màu; dùng để hiển thị mức độ xung đột, ưu tiên khi gợi ý sửa xung đột (F12) và khi sắp thứ tự ca.
- *Tổng bậc bằng bao nhiêu?* — Bằng $2|E|$ (định lý bắt tay).

# 03 — Kiến trúc & Thuật toán

## 1. Kiến trúc tổng thể

ExamGraph là ứng dụng web chạy cục bộ (một lần bấm `run_app.bat`) và có bản demo deploy. Hệ thống gồm **3 phần**: giao diện React trong trình duyệt, backend FastAPI chứa toàn bộ thuật toán, và lưu trữ SQLite + file dữ liệu.

```mermaid
flowchart TB
    subgraph FE["Trình duyệt — React + TypeScript (Source/frontend)"]
        P1["8 trang: Tổng quan · Dữ liệu · Thiết lập · Đồ thị & Mô phỏng<br/>Tự xếp lịch · So sánh · Lịch thi · Hướng dẫn"]
        CY["Cytoscape.js<br/>(chỉ vẽ đồ thị)"]
        RC["Recharts<br/>(biểu đồ)"]
        P1 --> CY
        P1 --> RC
    end

    PX["Vite dev server<br/>chuyển tiếp /api → 127.0.0.1:8000"]

    subgraph BE["Backend — Python + FastAPI (Source/backend/app)"]
        API["api/<br/>các endpoint REST"]
        SV["services/<br/>điều phối: nạp dữ liệu → chạy → kiểm chứng → lưu"]
        AL["algorithms/<br/>đồ thị, BFS, Welsh–Powell, DSATUR,<br/>phân phòng, clique, gợi ý, kiểm tra"]
        IO["io/<br/>đọc / ghi Excel, CSV"]
        API --> SV
        SV --> AL
        SV --> IO
    end

    DB[("SQLite<br/>backend/storage")]
    DS[["Source/datasets<br/>4 bộ dữ liệu mẫu"]]

    FE -->|"HTTP JSON"| PX --> API
    SV --> DB
    IO --> DS
```

| Phần | Trách nhiệm | Không làm |
| :--- | :--- | :--- |
| **Frontend** | Hiển thị, tương tác, phát lại nhật ký thuật toán, sinh file `.ics` | Không tự chạy thuật toán tô màu |
| **api/** | Nhận và kiểm tra request (Pydantic), trả JSON | Không chứa logic thuật toán |
| **services/** | Ghép các bước: lấy dữ liệu + cấu hình, gọi thuật toán, kiểm chứng, lưu kết quả | |
| **algorithms/** | Toàn bộ thuật toán viết bằng Python thuần | Không đọc file, không gọi CSDL |
| **io/** | Đọc/ghi Excel, CSV; làm sạch dữ liệu | |
| **SQLite** | Bộ dữ liệu, cấu hình, các lần chạy, lịch thi | Không lưu dữ liệu SV thật lên GitHub |

Tách như vậy để **thuật toán test được độc lập** và khi vấn đáp chỉ cần mở thư mục `algorithms/`.

## 2. Luồng xử lý khi chạy thuật toán

```mermaid
sequenceDiagram
    autonumber
    actor CB as Cán bộ khảo thí
    participant UI as Trang Đồ thị & Mô phỏng
    participant API as FastAPI /api/runs
    participant S as services
    participant A as algorithms
    participant DB as SQLite

    CB->>UI: Chọn DSATUR, bấm Chạy
    UI->>API: POST /api/runs {algorithm: "dsatur"}
    API->>S: run(dataset hiện hành, cấu hình)
    S->>DB: Đọc đăng ký thi, phòng, cấu hình
    S->>A: build_graph(enrollments)
    A-->>S: danh sách kề, bậc
    S->>A: dsatur(graph, fixed_assignments)
    A-->>S: color_id từng môn + nhật ký từng bước
    S->>A: validate(graph, coloring)
    A-->>S: 0 xung đột
    S->>A: allocate_rooms(ca, phòng)
    A-->>S: phân phòng + cảnh báo
    S->>DB: Lưu lần chạy, lịch, phân phòng
    S-->>API: kết quả
    API-->>UI: nodes, edges, steps, metrics
    UI->>UI: Tô màu đồ thị, cho phép phát lại từng bước
```

## 3. Mô hình toán học

### 3.1. Đồ thị xung đột

$G = (V, E, w)$ vô hướng, có trọng số:

- $V$: tập môn thi; mỗi đỉnh có sĩ số $s(v)$.
- $(u, v) \in E \iff$ có ít nhất một sinh viên học cả $u$ và $v$.
- $w(u, v)$: số sinh viên học chung $u$ và $v$.
- $\deg(v)$: số môn trùng sinh viên với $v$.

### 3.2. Lịch thi là một phép tô màu

Tìm $c: V \to \{0, 1, \dots, k-1\}$ (màu $i$ ↔ "Ca $i+1$") sao cho:

| Loại | Ràng buộc |
| :--- | :--- |
| **Cứng 1 — không trùng lịch** | $\forall (u, v) \in E: c(u) \ne c(v)$ |
| **Cứng 2 — sức chứa** | Mỗi phòng trong mỗi ca không vượt sức chứa; mỗi sinh viên đúng một phòng |
| **Cứng 3 — khóa ca** | Môn bị khóa phải có đúng ca đã chọn |
| **Cứng 4 — giới hạn** | $k \le K$ (khi người dùng đặt K) |
| **Mềm — giãn cách** | Hạn chế sinh viên thi quá N môn/ngày (chỉ cảnh báo) |
| **Mục tiêu** | $k$ càng nhỏ càng tốt |

### 3.3. Ánh xạ thực tế ↔ đồ thị

| Thực tế | Đồ thị |
| :--- | :--- |
| Môn | Đỉnh |
| Có SV học chung | Cạnh |
| Số SV học chung | Trọng số cạnh |
| Ca thi | Màu |
| Lịch không trùng | Tô màu hợp lệ |
| Nhóm môn đôi một trùng SV | Clique |
| Các khoa không chung SV | Thành phần liên thông |

## 4. Các thuật toán

Mỗi thuật toán có đặc tả đầy đủ (mã giả, ví dụ, API) trong thư mục `chuc_nang/`.

### 4.1. Dựng đồ thị — [F02](chuc_nang/F02_dung_do_thi_xung_dot.md)
Gom môn theo từng sinh viên, sinh mọi cặp môn của mỗi sinh viên và cộng trọng số. Đăng ký trùng tự loại nhờ dùng `set`.

### 4.2. BFS tìm thành phần liên thông — [F03](chuc_nang/F03_thanh_phan_lien_thong.md)
Duyệt bằng hàng đợi `deque` từ mỗi đỉnh chưa thăm. Tách cụm giúp phân tích và hiển thị; **không làm giảm số ca**.

### 4.3. Welsh–Powell — [F04](chuc_nang/F04_to_mau_do_thi.md)
Sắp đỉnh theo bậc giảm dần; mỗi vòng mở một ca mới và gán cho mọi đỉnh chưa tô không kề đỉnh nào đã có ca đó.

### 4.4. DSATUR — [F04](chuc_nang/F04_to_mau_do_thi.md)
Mỗi bước chọn đỉnh có $d_{sat}$ (số ca khác nhau ở các đỉnh kề) lớn nhất, gán ca nhỏ nhất không trùng các đỉnh kề. Thứ tự chọn thay đổi theo từng bước nên thường dùng ít ca hơn Welsh–Powell.

**Quy tắc phá hòa** (phải ghi trong comment code): Welsh–Powell — bằng bậc thì theo thứ tự đầu vào; DSATUR — bằng $d_{sat}$ thì bậc trong đồ thị ban đầu lớn hơn, rồi thứ tự đầu vào.

### 4.5. Phân phòng — [F05](chuc_nang/F05_phan_phong.md)
Trong từng ca: môn sắp theo sĩ số giảm dần, phòng sắp theo sức chứa tăng dần, môn lấy phòng đầu tiên đủ chỗ; môn quá đông ghép nhiều phòng; thiếu chỗ thì cảnh báo.

### 4.6. Cận dưới bằng clique & cách gọi đúng số ca — [F13](chuc_nang/F13_can_duoi_clique.md)
Bron–Kerbosch có chốt tìm clique lớn nhất. Vì $\omega(G) \le \chi(G) \le k$:
- Hai thuật toán tô màu là **heuristic** → kết quả gọi là **"số ca thuật toán dùng"**, không gọi là sắc số $\chi(G)$.
- Chỉ khi $k = \omega(G)$ mới được kết luận lịch **đã tối ưu**.

### 4.7. Kiểm tra, khả thi và gợi ý — [F12](chuc_nang/F12_tu_xep_lich.md)
- **Kiểm tra:** liệt kê cạnh có hai đầu cùng ca, môn chưa xếp. Hàm dùng chung cho F09 và test.
- **Xếp được trong K ca:** DSATUR ≤ K → Được; clique > K → Không; đồ thị nhỏ thì quay lui thử hết; còn lại → Chưa kết luận.
- **Gợi ý:** ưu tiên sửa xung đột; nếu không có xung đột thì làm đúng **một bước DSATUR** trên lịch đang xếp.

### 4.8. Thử nhiều thứ tự ngẫu nhiên — [F14](chuc_nang/F14_thu_tu_ngau_nhien.md)
Tô tham lam theo 100 thứ tự ngẫu nhiên (seed cố định), thống kê số ca để chứng minh thứ tự chọn đỉnh quyết định kết quả.

### 4.9. Bảng độ phức tạp

| Thuật toán | Độ phức tạp | Ghi chú |
| :--- | :--- | :--- |
| Dựng đồ thị | $O(\sum_s c_s^2)$ | $c_s$: số môn của sinh viên $s$ |
| BFS | $O(\lvert V\rvert + \lvert E\rvert)$ | |
| Welsh–Powell | $O(\lvert V\rvert \log \lvert V\rvert + k(\lvert V\rvert + \lvert E\rvert))$ | $k$: số ca |
| DSATUR | $O(\lvert V\rvert^2 + \lvert E\rvert)$ | Cài đặt mảng đơn giản |
| Phân phòng (mỗi ca) | $O(m \log m + p \log p + m p)$ | $m$ môn, $p$ phòng |
| Clique lớn nhất | Hàm mũ trường hợp xấu | Có cắt nhánh và giới hạn số bước |
| Thử thứ tự ngẫu nhiên | $O(n(\lvert V\rvert + \lvert E\rvert))$ | $n$ lần thử |

## 5. Nguyên tắc thiết kế

1. **Không dùng thư viện đồ thị** (`networkx`, `igraph`): mọi thuật toán dùng `list`, `dict`, `set`, `deque`.
2. **Backend tính, frontend phát lại:** nhật ký từng bước sinh ra cùng lúc với kết quả, nên mô phỏng luôn khớp kết quả thật.
3. **Luôn kiểm chứng sau khi chạy:** mọi lần chạy đều qua hàm kiểm tra ràng buộc cứng trước khi lưu.
4. **Đo thời gian tách khỏi giao diện:** khi so sánh, chạy thuật toán không ghi nhật ký và lấy trung vị 5 lần.
5. **Không kết luận vô nghiệm** khi heuristic thất bại; dùng 3 mức Được / Không / Chưa kết luận.

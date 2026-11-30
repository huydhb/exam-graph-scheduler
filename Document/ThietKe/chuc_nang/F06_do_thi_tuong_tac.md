# F06 – Đồ thị tương tác

| Mục | Nội dung |
| :--- | :--- |
| **Trang** | Đồ thị & Mô phỏng (`/graph`); bản thu nhỏ ở Tổng quan |
| **Phụ trách** | Huy (`frontend/src/features/graph`) |
| **Ưu tiên** | Cao |
| **Liên quan** | F02 (dữ liệu), F03 (cụm), F07 (mô phỏng), F12/F09 (tô đỏ cạnh vi phạm), F13 (tô nổi clique) |

## 1. Mục tiêu

Hiển thị đồ thị xung đột trực quan bằng Cytoscape.js: nhìn là biết môn nào trùng với môn nào, môn nào khó xếp, ca nào gồm những môn nào. Cytoscape **chỉ vẽ**, không chạy thuật toán.

## 2. Quy ước hiển thị

| Thành phần | Cách hiển thị |
| :--- | :--- |
| Đỉnh chưa tô | Xám, viền mảnh |
| Đỉnh đã tô | Màu của ca + nhãn "Ca n" khi rê chuột (không dựa vào màu đơn thuần) |
| Kích thước đỉnh | $32 + \deg(v) \times 3$ px, **tối đa 80 px** |
| Nhãn đỉnh | Mã môn |
| Cạnh | Xám nhạt; dày hơn khi trọng số lớn |
| Đỉnh đang xét (F07) | Viền vàng 4 px, phóng to 1.25 lần |
| Cạnh vi phạm (F09, F12) | Đỏ, nét đứt, dày 3 px |
| Clique (F13) | Viền đậm màu nhấn quanh các đỉnh trong clique |

Màu ca lấy từ **một file chung** (do Nhật quản lý); không dùng đỏ, vàng, cam cho màu ca.

## 3. Tương tác

- Phóng to, thu nhỏ, kéo khung nhìn, kéo đỉnh; nút **Vừa khung** (fit).
- Đổi bố cục: tự động (cose), vòng tròn, lưới.
- **Bấm đỉnh** → khung chi tiết: tên môn, sĩ số, bậc, ca, danh sách môn kề kèm số SV chung; các cạnh của đỉnh được làm nổi.
- **Bấm cạnh** → hai môn và số sinh viên chung.
- Bật/tắt **Xem theo cụm** (F03).

## 4. Giao diện cung cấp cho các trang khác

```ts
<GraphCanvas nodes={...} edges={...} activeNode={id} highlightedEdges={ids} cliqueNodes={ids} />
highlightConflict(edgeIds: string[])   // trang Lịch thi / Tự xếp lịch gọi khi có trùng
```

Kiểu dữ liệu đặt trong `frontend/src/types`, đúng tên trường `SubjectNode`, `ConflictEdge`.

## 5. Trạng thái

Chưa có dữ liệu → hướng dẫn sang trang Dữ liệu. Đang tải → khung chờ. Đồ thị lớn (> 100 đỉnh) → ẩn nhãn cạnh, hiện nhãn đỉnh khi phóng to.

## 6. Tiêu chí hoàn thành

- [ ] Hiển thị đúng số đỉnh, số cạnh như `GET /api/graph`.
- [ ] Bộ Lớn 150 môn vẫn kéo, phóng to mượt.
- [ ] Bấm đỉnh/cạnh hiện đúng thông tin.
- [ ] Màu luôn kèm nhãn ca; có chế độ giảm chuyển động (reduced motion).

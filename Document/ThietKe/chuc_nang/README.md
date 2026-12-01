# Đặc tả từng chức năng — ExamGraph

Thư mục này mô tả chi tiết 15 chức năng của ứng dụng ExamGraph, mỗi chức năng một file. Kế hoạch tổng và phân công nằm ở [`../ke_hoach_trien_khai.md`](../ke_hoach_trien_khai.md).

## Mục lục

| Mã | Chức năng | Trang | Phụ trách chính | File |
| :---: | :--- | :--- | :--- | :--- |
| F01 | Nhập dữ liệu Excel/CSV | Dữ liệu | Hiếu + Nhật | [F01_nhap_du_lieu.md](F01_nhap_du_lieu.md) |
| F02 | Dựng đồ thị xung đột | Đồ thị & Mô phỏng | Quân | [F02_dung_do_thi_xung_dot.md](F02_dung_do_thi_xung_dot.md) |
| F03 | Thành phần liên thông (BFS) | Đồ thị & Mô phỏng | Quân + Huy | [F03_thanh_phan_lien_thong.md](F03_thanh_phan_lien_thong.md) |
| F04 | Tô màu Welsh–Powell & DSATUR | Đồ thị & Mô phỏng | Quân | [F04_to_mau_do_thi.md](F04_to_mau_do_thi.md) |
| F05 | Phân phòng theo sức chứa | Lịch thi | Quân + Nhật | [F05_phan_phong.md](F05_phan_phong.md) |
| F06 | Đồ thị tương tác | Đồ thị & Mô phỏng | Huy | [F06_do_thi_tuong_tac.md](F06_do_thi_tuong_tac.md) |
| F07 | Mô phỏng từng bước | Đồ thị & Mô phỏng | Huy + Quân | [F07_mo_phong_tung_buoc.md](F07_mo_phong_tung_buoc.md) |
| F08 | So sánh thuật toán | So sánh | Quân + Nhật | [F08_so_sanh_thuat_toan.md](F08_so_sanh_thuat_toan.md) |
| F09 | Thời khóa biểu thi | Lịch thi | Nhật + Quân + Hiếu | [F09_thoi_khoa_bieu.md](F09_thoi_khoa_bieu.md) |
| F10 | Tạo bài toán (dữ liệu mẫu, sinh ngẫu nhiên) | Dữ liệu | Hiếu + Nhật | [F10_tao_bai_toan.md](F10_tao_bai_toan.md) |
| F11 | Thiết lập kỳ thi | Thiết lập | Nhật + Quân | [F11_thiet_lap_ky_thi.md](F11_thiet_lap_ky_thi.md) |
| F12 | Tự xếp lịch: Kiểm tra & Gợi ý | Tự xếp lịch | Nhật + Quân | [F12_tu_xep_lich.md](F12_tu_xep_lich.md) |
| F13 | "Vì sao không thể ít ca hơn?" | Đồ thị & Mô phỏng | Quân + Huy | [F13_can_duoi_clique.md](F13_can_duoi_clique.md) |
| F14 | Thử nhiều thứ tự ngẫu nhiên | So sánh | Quân + Nhật | [F14_thu_tu_ngau_nhien.md](F14_thu_tu_ngau_nhien.md) |
| F15 | Xuất lịch cá nhân `.ics` + QR | Lịch thi | Nhật | [F15_xuat_ics_qr.md](F15_xuat_ics_qr.md) |

## Thứ tự phụ thuộc

```mermaid
flowchart LR
    F10["F10 Tạo bài toán"] --> F02
    F01["F01 Nhập dữ liệu"] --> F02["F02 Đồ thị"]
    F11["F11 Thiết lập"] --> F04
    F02 --> F03["F03 BFS"]
    F02 --> F04["F04 Tô màu"]
    F02 --> F06["F06 Đồ thị tương tác"]
    F04 --> F07["F07 Mô phỏng"]
    F04 --> F05["F05 Phân phòng"]
    F04 --> F08["F08 So sánh"]
    F02 --> F13["F13 Clique"]
    F02 --> F14["F14 Thứ tự ngẫu nhiên"]
    F02 --> F12["F12 Tự xếp lịch"]
    F05 --> F09["F09 Lịch thi"]
    F09 --> F15["F15 .ics + QR"]
```

Làm theo thứ tự: **F10/F01 → F02 → F04 → F05 → F09**, các chức năng còn lại làm song song khi đã có F02 và F04.

## Quy ước chung cho mọi chức năng

| Quy ước | Nội dung |
| :--- | :--- |
| **Màu / ca** | `color_id` đánh số từ **0** trong dữ liệu; giao diện hiển thị **"Ca (color_id + 1)"**. Môn chưa tô có `color_id = null`. |
| **Tên trường JSON** | `snake_case`, theo hợp đồng ở [`04_thiet_ke_du_lieu.md`](../04_thiet_ke_du_lieu.md#L220-L229): `SubjectNode` (`id`, `name`, `student_count`, `degree`, `color_id`, `room_ids`), `ConflictEdge` (`source`, `target`, `weight`), `StepLog` (`step`, `algorithm`, `active_node`, `is_fixed`, `dsat_value`, `dsat_snapshot`, `assigned_color`, `explanation`). |
| **Mã môn** | Chuỗi chữ hoa, không khoảng trắng (ví dụ `CTDL`, `MATH101`). |
| **Số ca** | Gọi là **"số ca thuật toán dùng"**, không gọi là sắc số $\chi(G)$ (xem F13). |
| **Thư viện** | Backend chỉ dùng `list`, `dict`, `set`, `collections.deque`, `random`, `time`. Không dùng `networkx`, `igraph`. |
| **Lỗi API** | Trả `{"detail": "<thông báo tiếng Việt>"}` với mã HTTP 400/404/422. |
| **Dữ liệu minh họa** | `frontend/src/mocks` chỉ để dựng giao diện, **không** đưa số liệu mock vào báo cáo. |

## Khuôn mẫu mỗi file

1. **Thông tin chung**: trang, người phụ trách, mức ưu tiên, chức năng liên quan.
2. **Mục tiêu**: chức năng giải quyết việc gì, gắn với yêu cầu nào của giảng viên.
3. **Luồng sử dụng**: tác nhân, điều kiện trước, các bước chính, trường hợp ngoại lệ.
4. **Lưu đồ** (Mermaid).
5. **Thuật toán / quy tắc xử lý**: mã giả, độ phức tạp nếu có.
6. **Dữ liệu & API**: endpoint, request, response mẫu.
7. **Giao diện**: thành phần, các trạng thái (trống, đang tải, lỗi).
8. **Tiêu chí hoàn thành**: danh sách kiểm tra.
9. **Câu hỏi Q&A có thể gặp** (với chức năng có thuật toán).

Trạng thái chung khi soạn (30/11/2026): mới có khung repo; **chưa chức năng nào cài đặt xong**.

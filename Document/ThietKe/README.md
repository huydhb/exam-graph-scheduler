# Tài liệu thiết kế ExamGraph

Thư mục `Document/ThietKe/` chứa tài liệu phân tích, thiết kế và kế hoạch của **ExamGraph**: ứng dụng web xếp lịch thi tập trung bằng thuật toán tô màu đồ thị (Welsh–Powell và DSATUR). Đây là đồ án môn Lý thuyết đồ thị và Ứng dụng (2511COMP170105) của nhóm Hoàng Kim Code.

## 1. Cấu trúc thư mục

```text
Document/ThietKe/
├── README.md                          ← file này (mục lục)
├── 01_tong_quan_chuc_nang.md
├── 02_tac_nhan_va_ca_su_dung.md
├── 03_kien_truc_va_thuat_toan.md
├── 04_thiet_ke_du_lieu.md
├── 05_luu_do_xu_ly.md
├── 06_an_toan_va_toan_ven_du_lieu.md
├── 07_cong_nghe_su_dung.md
├── 08_lo_trinh_va_phan_cong.md
├── 09_cau_truc_ma_nguon.md
├── ke_hoach_trien_khai.md             ← kế hoạch tổng, quyết định đã thống nhất
├── design-system.md                   ← màu, font, khoảng cách giao diện
├── chuc_nang/                         ← đặc tả F01–F15, mỗi chức năng một file
├── mockups/                           ← ảnh định hướng giao diện và prompt tạo ảnh
└── flowcharts/                        ← nơi lưu ảnh lưu đồ xuất ra (nếu cần)
```

## 2. Danh sách tài liệu

### 2.1. Yêu cầu và nghiệp vụ

| File | Nội dung |
| :--- | :--- |
| [01_tong_quan_chuc_nang.md](01_tong_quan_chuc_nang.md) | Sản phẩm làm gì, cho ai; 8 trang và 15 chức năng; đối chiếu với yêu cầu của giảng viên |
| [02_tac_nhan_va_ca_su_dung.md](02_tac_nhan_va_ca_su_dung.md) | Tác nhân, sơ đồ ca sử dụng, đặc tả các ca sử dụng chính |

### 2.2. Thiết kế kỹ thuật

| File | Nội dung |
| :--- | :--- |
| [03_kien_truc_va_thuat_toan.md](03_kien_truc_va_thuat_toan.md) | Kiến trúc hệ thống, mô hình toán học, các thuật toán và độ phức tạp |
| [04_thiet_ke_du_lieu.md](04_thiet_ke_du_lieu.md) | Cơ sở dữ liệu SQLite, mẫu file đầu vào, ánh xạ đồ thị ↔ dữ liệu |
| [05_luu_do_xu_ly.md](05_luu_do_xu_ly.md) | Lưu đồ các quy trình nghiệp vụ và xử lý (vẽ bằng Mermaid ngay trong file) |
| [06_an_toan_va_toan_ven_du_lieu.md](06_an_toan_va_toan_ven_du_lieu.md) | Kiểm chứng ràng buộc lịch thi, kiểm tra dữ liệu đầu vào, bảo vệ dữ liệu sinh viên |
| [07_cong_nghe_su_dung.md](07_cong_nghe_su_dung.md) | Công nghệ, phiên bản, lý do lựa chọn và những công nghệ không dùng |
| [design-system.md](design-system.md) | Màu sắc, font, bo góc, khoảng cách, quy tắc khả năng truy cập |

### 2.3. Tổ chức thực hiện

| File | Nội dung |
| :--- | :--- |
| [08_lo_trinh_va_phan_cong.md](08_lo_trinh_va_phan_cong.md) | Phân công, việc từng tuần, trạng thái từng chức năng |
| [09_cau_truc_ma_nguon.md](09_cau_truc_ma_nguon.md) | Cây thư mục repo, file dự kiến, ai phụ trách thư mục nào |
| [ke_hoach_trien_khai.md](ke_hoach_trien_khai.md) | Kế hoạch tổng và các quyết định kỹ thuật đã thống nhất |

### 2.4. Tài liệu đi kèm

- [`chuc_nang/`](chuc_nang/README.md): đặc tả từng chức năng F01–F15 (luồng xử lý, thuật toán, API, giao diện, tiêu chí hoàn thành, câu hỏi Q&A).
- [`mockups/`](mockups/README.md): ảnh định hướng giao diện. Số liệu trong ảnh chỉ để minh họa, không phải kết quả chạy thật.
- `flowcharts/`: hiện chưa có file. Lưu đồ chính nằm trong file 05; chỉ dùng thư mục này khi cần xuất ảnh PNG/SVG cho báo cáo hoặc slide.

## 3. Nên đọc theo thứ tự nào

| Người đọc | Thứ tự gợi ý |
| :--- | :--- |
| Thành viên mới, người chấm | README → 01 → 02 → 03 |
| Làm backend, thuật toán | 03 → 04 → 06 → file F tương ứng trong `chuc_nang/` |
| Làm frontend, giao diện | 01 → design-system → `mockups/` → file F tương ứng trong `chuc_nang/` |
| Chuẩn bị báo cáo, slide, Q&A | 01 → 03 → 05 → mục câu hỏi Q&A trong từng file F |

## 4. Quy ước khi cập nhật

1. Sửa tài liệu trong cùng Pull Request với phần code liên quan, theo quy trình Git của nhóm (mỗi việc một nhánh, một PR).
2. Đổi tên trường API hoặc bảng dữ liệu thì sửa file **04** và file chức năng tương ứng trong `chuc_nang/`.
3. Thêm hoặc bỏ chức năng thì cập nhật file **01**, **08**, `chuc_nang/README.md` và `ke_hoach_trien_khai.md`.
4. Không viết "DSATUR tìm được sắc số $\chi(G)$"; dùng **"số ca thuật toán dùng"** (xem file 03, mục 4.6).
5. Số liệu thực nghiệm chỉ lấy từ thuật toán thật, không lấy từ dữ liệu minh họa hay ảnh mockup.
6. Tên file dùng chữ thường không dấu, nối bằng dấu gạch dưới `_`.
7. Tài liệu do nhóm tự viết; dự án tham khảo chỉ dùng để học cách tổ chức, không chép nội dung.

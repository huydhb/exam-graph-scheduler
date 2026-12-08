# Bảng 4.2 — Kết quả thực nghiệm so sánh Welsh–Powell và DSATUR

Số liệu được đo trực tiếp từ 4 bộ dữ liệu cố định trong `Source/datasets/` bằng script `Source/backend/scripts/run_benchmark.py` (không dùng dữ liệu mẫu frontend).

- **Môi trường đo:** Python 3.11.9 (Windows), cài đặt thuật toán Python thuần.
- **Cách đo thời gian:** lặp 5 lần với `record_steps=False`, lấy trung vị bằng `time.perf_counter_ns()` (tách khỏi phân phòng, clique và vẽ giao diện).
- **Cấu hình quy đổi ca/ngày:** 3 ca/ngày, nghỉ Chủ nhật, ngưỡng cảnh báo thi dày ≥ 2 môn/ngày.
- **Lưu ý học thuật:** Số ca của Welsh–Powell và DSATUR là **số ca thuật toán dùng** (cận trên của $\chi(G)$), không gọi là sắc số. Chỉ kết luận *đã tối ưu* khi số ca bằng kích thước clique lớn nhất $\omega(G)$.

## 1. Bảng so sánh chính (Bảng 4.2)

| Bộ dữ liệu | Môn ($|V|$) | SV | Cạnh ($|E|$) | Mật độ | Cận dưới $\omega(G)$ | Ca WP | Ca DSATUR | TG WP (ms) | TG DSATUR (ms) | Phòng đỉnh (WP / DS) | SV thi dày (WP / DS) | Kết luận tối ưu |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: | :--- |
| **Bộ Nhỏ** (`small`) | 10 | 100 | 18 | 40.00% | 4 | 4 | 4 | 0.0238 | 0.0398 | 3 / 3 | 43 / 43 | Cả hai đạt cận dưới (đã tối ưu) |
| **Bộ Vừa** (`medium`) | 40 | 800 | 237 | 30.38% | 7 | 9 | 8 | 0.2283 | 0.3893 | 7 / 7 | 434 / 406 | Chưa chứng minh tối ưu từ clique |
| **Bộ Lớn** (`large`) | 150 | 3000 | 3355 | 30.02% | 28 | 29 | 28 | 3.8025 | 5.0570 | 12 / 9 | 822 / 848 | DSATUR đạt cận dưới (đã tối ưu); WP chưa tối ưu |
| **Bộ Bẫy (Crown)** (`counterexample`) | 8 | 80 | 12 | 42.86% | 2 | 4 | 2 | 0.0192 | 0.0251 | 2 / 4 | 36 / 72 | DSATUR đạt cận dưới (đã tối ưu); WP chưa tối ưu |

## 2. Đối chiếu phân phòng (FFD) và 100 thứ tự đỉnh ngẫu nhiên (F14)

| Bộ dữ liệu | Phòng sẵn có | Tổng lượt gán phòng (WP / DS) | Thiếu chỗ | Ngẫu nhiên (100 lần, seed=42): Tốt nhất / TB / Tệ nhất | Ca WP | Ca DSATUR |
| :--- | ---: | :---: | :---: | :---: | ---: | ---: |
| **Bộ Nhỏ** | 6 | 10 / 10 | 0 / 0 | 4 / 4.00 / 4 | 4 | 4 |
| **Bộ Vừa** | 14 | 40 / 40 | 0 / 0 | 8 / 9.02 / 10 | 9 | 8 |
| **Bộ Lớn** | 40 | 150 / 150 | 0 / 0 | 28 / 28.55 / 30 | 29 | 28 |
| **Bộ Bẫy (Crown)** | 5 | 8 / 8 | 0 / 0 | 2 / 2.32 / 4 | 4 | 2 |

## 3. Nhận xét chính phục vụ Chương 4

- Cả hai thuật toán đều đạt **0 xung đột sinh viên**, **xếp đủ 100% môn** và **0 thiếu chỗ phòng thi** trên cả 4 bộ dữ liệu.
- Trên **Bộ Bẫy (Crown)** (8 đỉnh), Welsh–Powell dùng **4 ca** (bằng mức tệ nhất 4 ca của thứ tự ngẫu nhiên), còn DSATUR chỉ dùng **2 ca** bằng đúng cận dưới $\omega(G) = 2$ (đã tối ưu).
- Trên **Bộ Vừa** (40 môn, mật độ 30.38%) và **Bộ Lớn** (150 môn, mật độ 30.02%), DSATUR dùng ít hơn Welsh–Powell lần lượt **1 ca** (8 vs 9) và **1 ca** (28 vs 29); riêng Bộ Lớn, DSATUR đạt đúng cận dưới $\omega(G) = 28$ (chứng minh tối ưu).
- So với tô tham lam theo 100 thứ tự đỉnh ngẫu nhiên (F14, seed=42), **DSATUR đạt bằng mức tốt nhất** trên cả 4 bộ (4, 8, 28, 2 ca), trong khi thứ tự ngẫu nhiên dao động rộng hơn (lên tới 10 ca ở Bộ Vừa, 30 ca ở Bộ Lớn, 4 ca ở Bộ Bẫy (Crown)). Welsh–Powell chạy nhanh hơn một chút do chỉ sắp bậc tĩnh một lần, nhưng kém ổn định hơn về số ca so với DSATUR.

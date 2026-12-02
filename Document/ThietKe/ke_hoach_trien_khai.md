# KẾ HOẠCH TRIỂN KHAI & PHÂN CÔNG ĐỒ ÁN LÝ THUYẾT ĐỒ THỊ


* **Tên đề tài:** Ứng dụng xếp lịch thi tập trung cho sinh viên bằng thuật toán tô màu đồ thị (Welsh–Powell & DSATUR).
* **Tên sản phẩm:** **ExamGraph**.
* **Môn học:** 2511COMP170105 - Lý thuyết đồ thị và Ứng dụng.
* **Nhóm:** Hoàng Kim Code — Lê Hoàng Quân (nhóm trưởng), Đặng Hoàng Bảo Huy, Hoàng Minh Nhật, Phạm Gia Minh Hiếu, Phan Thành Vinh.
* **Repository:** [huydhb/exam-graph-scheduler](https://github.com/huydhb/exam-graph-scheduler).
* **Thời hạn nộp:** Chậm nhất **03 ngày** trước buổi thuyết trình cuối kỳ. Ngày thuyết trình: `[ĐIỀN NGÀY KHI CÓ THÔNG BÁO]`.
* **Tech stack đã chốt:**
  * **Backend:** Python 3.12+ · FastAPI · SQLite (lưu trong `Source/backend/storage`).
  * **Frontend:** Node.js 20.19+ · React + TypeScript + Vite · Tailwind CSS · `Cytoscape.js` (chỉ để vẽ đồ thị) · Recharts (biểu đồ) · Lucide (icon).
  * **Ghép nối:** Vite chuyển tiếp `/api` sang `127.0.0.1:8000`, không cần mở CORS wildcard.

---

## 1. MỤC TIÊU CỐT LÕI CỦA DỰ ÁN

1. **Toán học & Thuật toán:** Tự cài đặt từ đầu bằng Python thuần (không dùng `networkx`, `igraph` hay thư viện tô màu nào) các thuật toán: **Welsh–Powell**, **DSATUR**, **BFS** tìm thành phần liên thông và **First-Fit Decreasing** phân phòng theo sức chứa (Bin Packing).
2. **Sản phẩm Web:**
   * Trực quan hóa đồ thị xung đột môn học.
   * **Mô phỏng từng bước** có đổi màu, bảng Bậc / $d_{sat}$ / Màu và lời giải thích tiếng Việt.
   * **Tự xếp lịch** có Kiểm tra, Gợi ý và kiểm tra xếp được trong K ca.
   * So sánh hai thuật toán (Benchmark) và phần "Vì sao không chọn cách khác".
   * Thời khóa biểu thi dạng lưới, tra cứu MSSV, xuất Excel và xuất lịch cá nhân `.ics`.
3. **Báo cáo & Bảo vệ:** Báo cáo Word đúng mẫu HCMUE, video demo có link/QR ở đầu các chương, và **cả 5 thành viên** trả lời được Q&A về code thuật toán.

> [!IMPORTANT]
> **Cách gọi đúng về sắc số:** Welsh–Powell và DSATUR là thuật toán heuristic, chỉ cho **một** cách tô dùng $k$ màu, tức $\chi(G) \le k$. Trong code, giao diện và báo cáo gọi $k$ là **"số ca thuật toán dùng"**, **không** gọi là sắc số $\chi(G)$. Chỉ được nói "đã tối ưu" khi chứng minh được $k = \omega(G)$ (xem chức năng F13).

---

## 2. DANH SÁCH 8 TRANG & 15 CHỨC NĂNG

### 2.1. Các trang của ứng dụng

| # | Trang | Đường dẫn | Chức năng trong trang | Phụ trách chính |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **Tổng quan** | `/` | 4 thẻ số liệu (môn, SV, ca, cạnh), quy trình 4 bước, đồ thị thu nhỏ, nút "Bắt đầu xếp lịch" | Nhật |
| 2 | **Dữ liệu** | `/datasets` | F01, F10 | Nhật + Hiếu |
| 3 | **Thiết lập** | `/settings` | F11 | Nhật + Quân |
| 4 | **Đồ thị & Mô phỏng** | `/graph` | F02, F03, F04, F06, F07, F13 | Huy + Quân |
| 5 | **Tự xếp lịch** | `/practice` | F12 | Nhật + Quân |
| 6 | **So sánh** | `/benchmark` | F08, F14 | Nhật + Quân |
| 7 | **Lịch thi** | `/timetable` | F05, F09, F15 | Nhật + Quân |
| 8 | **Hướng dẫn** | `/help` | Hướng dẫn sử dụng ngay trong app (lấy nội dung từ file HDSD) | Vinh + Nhật |


### 2.2. Danh sách chức năng

| Mã | Tên chức năng | Mô tả ngắn | Trang |
| :---: | :--- | :--- | :--- |
| **F01** | Nhập dữ liệu (Excel/CSV) | Tải file đăng ký thi và danh sách phòng; xem trước; báo lỗi cột/dòng; bỏ dòng trùng (MSSV, Mã môn); chuẩn hóa mã môn chữ hoa; chặn công thức độc hại (`=`, `+`, `-`, `@`) | Dữ liệu |
| **F02** | Dựng đồ thị xung đột | Đỉnh = môn, cạnh = hai môn có chung ≥ 1 SV, trọng số = số SV chung; danh sách kề, ma trận kề, bậc $\deg(v)$, mật độ | Đồ thị |
| **F03** | Thành phần liên thông (BFS) | Tách các cụm môn độc lập, hiển thị từng cụm ("các cụm này không chung SV, thi song song được") | Đồ thị |
| **F04** | Tô màu Welsh–Powell & DSATUR | Chạy độc lập hai thuật toán, trả kết quả và **nhật ký từng bước** | Đồ thị |
| **F05** | Phân phòng theo sức chứa (FFD) | Xếp môn vào phòng trong từng ca; tách môn ra nhiều phòng khi quá đông; cảnh báo thiếu phòng | Lịch thi |
| **F06** | Đồ thị tương tác | Zoom, kéo đỉnh, bấm đỉnh/cạnh xem chi tiết, chú giải màu ca | Đồ thị |
| **F07** | Mô phỏng từng bước | Phát / Dừng / Tiếp theo / Quay lại / tốc độ / thanh chọn bước; bảng Bậc–$d_{sat}$–Màu; khung "Bước hiện tại" + giải thích | Đồ thị |
| **F08** | So sánh thuật toán | Biểu đồ số ca, thời gian chạy (ms, tách khỏi thời gian animation), số phòng, mật độ; mục "Vì sao không chọn cách khác" | So sánh |
| **F09** | Thời khóa biểu thi | Lưới Ngày × Ca × Phòng; kéo đổi ca có kiểm tra trùng tức thì; tra cứu MSSV; xuất Excel; cảnh báo SV thi dồn | Lịch thi |
| **F10** | Tạo bài toán | Chọn và nạp 1 trong 4 bộ dữ liệu cố định (Nhỏ, Vừa, Lớn, Bẫy) | Dữ liệu |
| **F11** | Thiết lập kỳ thi | Số ca/ngày, giờ từng ca (không chồng giờ), số ca tối đa K, danh sách phòng + sức chứa, khóa môn vào ca cố định | Thiết lập |
| **F12** | Tự xếp lịch: Kiểm tra & Gợi ý | Kéo thả môn vào ca; báo đỏ khi trùng; **Kiểm tra** (hợp lệ + xếp được trong K ca: Được / Không / Chưa kết luận); **Gợi ý** bước tiếp theo theo $d_{sat}$; Hoàn tác | Tự xếp lịch |
| **F13** | "Vì sao không thể ít ca hơn?" | Tìm clique lớn nhất, tô nổi trên đồ thị; so sánh $\omega(G)$ với số ca thuật toán dùng | Đồ thị |
| **F14** | Thử nhiều thứ tự ngẫu nhiên | ~100 thứ tự đỉnh ngẫu nhiên → biểu đồ phân bố số ca, đặt Welsh–Powell và DSATUR lên cùng biểu đồ | So sánh |
| **F15** | Xuất lịch cá nhân `.ics` + QR | Theo MSSV, tải file `.ics` mở bằng Google Calendar/Outlook/điện thoại; QR trỏ tới trang tra cứu trên link đã deploy | Lịch thi |

---

## 3. PHÂN CÔNG NHIỆM VỤ THÀNH VIÊN

*(Bảng này dùng để đưa vào trang "Nhiệm vụ các thành viên nhóm" của báo cáo.)*

| STT | Thành viên & Vai trò | Nhiệm vụ kỹ thuật chính | Nhiệm vụ báo cáo & Bàn giao |
| :---: | :--- | :--- | :--- |
| **1** | **Lê Hoàng Quân**<br/>*(Nhóm trưởng / Lead Backend)* | - Kiến trúc backend FastAPI, schema dữ liệu, SQLite.<br/>- Tự cài **F02, F03, F04** (kèm nhật ký từng bước), **F05** (FFD).<br/>- Thuật toán cho **F12** (kiểm tra, gợi ý, xếp được trong K ca), **F13** (clique), **F14** (thứ tự ngẫu nhiên).<br/>- API lịch theo MSSV và quy đổi ca → ngày/giờ (phục vụ F09, F15).<br/>- Review code thuật toán cho cả nhóm, quản lý Pull Request. | - Viết Chương 3 (mô hình toán học, lưu đồ xử lý, phần phản biện).<br/>- Phụ trách `Source/backend/app/algorithms`, `services`, `schemas`, `api`. |
| **2** | **Đặng Hoàng Bảo Huy**<br/>*(Frontend Core / Visualization)* | - Khung React + Vite + Tailwind (đã có bản khung).<br/>- **F06** đồ thị Cytoscape tương tác.<br/>- **F07** trình mô phỏng từng bước: điều khiển, bảng Bậc–$d_{sat}$–Màu, khung "Bước hiện tại", đỉnh đang xét phát sáng.<br/>- Tô nổi clique cho **F13**; hàm tô đỏ cạnh vi phạm để trang Lịch thi/Tự xếp lịch gọi. | - Viết mục *4.1.1. Công cụ Frontend & Thư viện đồ họa*.<br/>- Phụ trách `features/graph`, `features/simulation`, `app`. |
| **3** | **Hoàng Minh Nhật**<br/>*(Frontend UI/UX & Features)* | - Bố cục chung, menu 8 trang, design system.<br/>- Trang **Tổng quan**, **Dữ liệu** (F01, F10 – giao diện), **Thiết lập** (F11).<br/>- Trang **Tự xếp lịch** (F12 – giao diện kéo thả, Kiểm tra, Gợi ý).<br/>- Trang **So sánh** (F08, biểu đồ F14).<br/>- Trang **Lịch thi** (F09, giao diện F05, xuất Excel, **F15** `.ics` + QR). | - Chụp ảnh giao diện cho mục *4.2. Thực nghiệm chương trình*.<br/>- Hỗ trợ làm slide.<br/>- Phụ trách `components`, `features/dashboard`, `datasets`, `exam-settings`, `practice`, `benchmark`, `timetable`. |
| **4** | **Phạm Gia Minh Hiếu**<br/>*(Backend Support & Data / Testing)* | - Sinh **4 bộ dữ liệu** (Nhỏ 10 môn, Vừa 40 môn, Lớn 150 môn, Bẫy).<br/>- Đọc/ghi Excel (F01 backend, xuất Excel F09).<br/>- Unit test: Zero-Conflict, Completeness, Room Capacity, test bộ Bẫy.<br/>- `Release/run_app.bat`, `web-link.txt`, bản đóng gói nộp. | - Chạy benchmark, lập bảng số liệu thực nghiệm (Bảng 4.2).<br/>- Phụ trách `Source/datasets`, `backend/app/io`, `backend/tests`, `backend/scripts`, `Release/`. |
| **5** | **Phan Thành Vinh**<br/>*(Documentation Lead & Media)* | - Toàn bộ file Word đúng mẫu HCMUE.<br/>- Mở đầu, Chương 1 (10 định nghĩa + thuật toán), Chương 2 (bài toán thực tế + ứng dụng tham khảo), Chương 5.<br/>- Lưu đồ thuật toán (Draw.io), file HDSD + nội dung trang **Hướng dẫn**.<br/>- Kịch bản, quay và dựng video; link/QR vào báo cáo. | - Hoàn thiện thư mục `Document/` (Word, slide, HDSD, video).<br/>- Theo dõi tiến độ và hạn nộp. |

---

## 4. CẤU TRÚC REPO & PHÂN VÙNG MÃ NGUỒN

```text
exam-graph-scheduler/
├── Document/              ← Vinh
│   ├── BaoCao/  Slide/  HuongDan/  Video/  TaiLieuThamKhao/
│   └── ThietKe/           ← kế hoạch, design-system.md, mockups, flowcharts
├── Source/
│   ├── backend/app/
│   │   ├── algorithms/    ← Quân (thuật toán thuần Python)
│   │   ├── services/  schemas/  api/  models/  repositories/   ← Quân
│   │   └── io/            ← Hiếu (Excel/CSV)
│   ├── backend/tests/  backend/scripts/   ← Hiếu
│   ├── backend/storage/   ← SQLite & file runtime (không commit dữ liệu thật)
│   ├── datasets/          ← Hiếu (small, medium, large, counterexample = bộ Bẫy, templates)
│   └── frontend/src/
│       ├── app/  features/graph/  features/simulation/            ← Huy
│       ├── components/  features/dashboard/  datasets/
│       │   exam-settings/  practice/  benchmark/  timetable/      ← Nhật
│       ├── types/  services/  mocks/   ← dùng chung, sửa phải báo nhóm
└── Release/               ← Hiếu (run_app.bat, start-dev.ps1, web-link.txt)
```

**Quy tắc Git:** chỉ có nhánh `main` (được bảo vệ, chỉ nhận thay đổi qua Pull Request và cần ít nhất 1 approve của người khác); mỗi người làm trên nhánh riêng `feat/<ten>-<chuc-nang>`; cập nhật `main` trước khi làm, chạy thử rồi mới push, mở Pull Request vào `main`. Chi tiết xem `QUY_TRINH_LAM_VIEC_GIT.md`. Không commit `node_modules`, `.venv`, `dist`, database runtime, video.

---

## 5. QUYẾT ĐỊNH KỸ THUẬT ĐÃ THỐNG NHẤT

| # | Nội dung | Quyết định |
| :---: | :--- | :--- |
| 1 | Thư viện đồ thị | Thuật toán tự viết bằng `list`, `dict`, `set`, `deque`. **Cytoscape chỉ để vẽ.** |
| 2 | Mô phỏng | Backend chạy thuật toán và **trả nhật ký từng bước**; frontend chỉ phát lại, không tự tính lại. |
| 3 | Cách gọi số màu | "Số ca thuật toán dùng" (cận trên của $\chi(G)$), không gọi là sắc số. |
| 4 | Phá hòa Welsh–Powell | Bậc giảm dần; bằng bậc thì theo **thứ tự xuất hiện trong dữ liệu đầu vào**. |
| 5 | Phá hòa DSATUR | $d_{sat}$ lớn nhất → bậc trong **đồ thị ban đầu** lớn nhất → thứ tự đầu vào. *(Quân đã xác nhận ngày 02/12/2026.)* |
| 6 | Phòng thi | Một môn **được chia nhiều phòng** trong cùng ca; **mỗi sinh viên chỉ có một phòng**. Một phòng chứa **một môn mỗi ca**, không ghép nhiều môn chung phòng. *(Quân đã xác nhận ngày 02/12/2026; chi tiết ở [F05](chuc_nang/F05_phan_phong.md).)* |
| 7 | Xếp được trong K ca | Trả 3 mức: **Được** (có lịch mẫu), **Không** (có clique lớn hơn K hoặc đã thử hết), **Chưa kết luận**. Không tự kết luận vô nghiệm khi heuristic thất bại. |
| 8 | Bộ dữ liệu Bẫy | Đồ thị Crown 8 đỉnh, **thứ tự đầu vào xen kẽ A1, B1, A2, B2…** để Welsh–Powell dùng 4 ca, DSATUR dùng 2 ca. |
| 9 | Số liệu thực nghiệm | Chỉ lấy từ thuật toán thật; `mocks/` chỉ để minh họa giao diện, không đưa vào báo cáo. |
| 10 | Màu sắc | Theo `design-system.md` (primary `#2563EB`). **Màu ca không dùng đỏ, vàng, cam** — dành riêng cho trạng thái lỗi (đỏ) và đang xét/gợi ý (vàng). Màu ca luôn đi kèm nhãn "Ca n"; tất cả để trong một file. |
| 11 | Kích thước đỉnh | $32 + \deg(v) \times 3$ px, **tối đa 80 px**. |
| 12 | File link deploy | Dùng `Release/web-link.txt` (thay cho tên `DEPLOY_LINK.txt` trong bản đặc tả cũ). |

---

## 6. API DỰ KIẾN

Schema dùng chung cần chốt trước: `Dataset`, `ExamConfig`, `Graph`, `AlgorithmRun`, `SimulationStep`, `Schedule`, `ValidationResult`. Tên trường tuân theo hợp đồng JSON ở [04_thiet_ke_du_lieu.md](04_thiet_ke_du_lieu.md#L220-L229) (`SubjectNode` dùng `room_ids`, `ConflictEdge`, `StepLog`: `step`, `algorithm`, `active_node`, `is_fixed`, `dsat_value`, `dsat_snapshot`, `assigned_color`, `explanation`).

| Nhóm | Endpoint (dự kiến) | Chức năng | Trạng thái |
| :--- | :--- | :---: | :--- |
| Hệ thống | `GET /api/health` | — | **Đã có** |
| Dữ liệu | `POST /api/datasets/import` · `POST /api/datasets/{dataset_id}/activate` · `GET /api/datasets/samples` | F01, F10 | Chưa |
| Thiết lập | `GET/PUT /api/config` | F11 | Chưa |
| Đồ thị | `GET /api/graph` (kèm bậc, mật độ, thành phần liên thông) | F02, F03 | Chưa |
| Thuật toán | `POST /api/runs` (`algorithm` = `welsh_powell` \| `dsatur`) → kết quả + `steps` | F04, F07 | Chưa |
| Tự xếp lịch | `POST /api/validate` · `POST /api/hint` · `POST /api/feasibility` · `POST /api/practice/auto-complete` · `POST /api/practice/save` | F12 | Chưa |
| Phân tích | `GET /api/lower-bound` · `GET /api/random-orders?n=100&seed=42` · `GET /api/benchmark` | F13, F14, F08 | Chưa |
| Lịch thi | `GET /api/schedule` · `POST /api/schedule/move` · `GET /api/students/{mssv}/schedule` · `GET /api/export/excel` | F05, F09, F15 | Chưa |

*(Các endpoint đọc/chạy đều hỗ trợ query param tùy chọn `?dataset_id=...` / `?run_id=...`; khi bỏ trống sẽ lấy trạng thái hiện hành trong `app_state`.)*

---

## 7. LỘ TRÌNH TRIỂN KHAI

```mermaid
flowchart LR
    W0["Đã xong: Khung repo<br/>& mockup giao diện"] --> W1["Tuần 1: Chốt schema<br/>& Viết lý thuyết"]
    W1 --> W2["Tuần 2: Thuật toán lõi<br/>& 4 bộ dữ liệu"]
    W2 --> W3["Tuần 3: Ghép API<br/>& 8 trang"]
    W3 --> W4["Tuần 4: F13–F15, Benchmark<br/>& Hoàn thiện Word"]
    W4 --> W5["Tuần 5: Video, Q&A<br/>& Nộp bài"]
```

* **Đã xong (30/11):** Khung repo (React + FastAPI + health API), layout 6 mục, trang Dữ liệu và Đồ thị dùng dữ liệu minh họa, design system và mockup. Bản demo "Tự xếp lịch" chạy bằng JavaScript (tham khảo cho F12).
* **Tuần 1 – Chốt nền tảng:** Quân chốt schema và tên trường API; Hiếu chốt mẫu file Excel đầu vào; Vinh lập khung Word, viết Mở đầu + Chương 1; Nhật thêm mục "Tự xếp lịch" vào menu và dựng khung 8 trang.
* **Tuần 2 – Thuật toán & Dữ liệu:** Quân xong F02, F03, F04 (có nhật ký từng bước) và F05; Hiếu xong 4 bộ dữ liệu, đọc Excel, test Zero-Conflict; Huy xong F06 và khung F07 với nhật ký mẫu.
* **Tuần 3 – Ghép hoàn chỉnh:** Ghép API vào frontend; Huy hoàn thiện F07; Nhật hoàn thiện Tổng quan, Dữ liệu, Thiết lập, Tự xếp lịch (F12), Lịch thi (F09); Quân làm API cho F12 và lịch theo MSSV.
* **Tuần 4 – Bổ sung & Thực nghiệm:** Quân + Huy làm F13; Quân + Nhật làm F14 và F08; Nhật làm F15; Hiếu chạy benchmark, lập Bảng 4.2, đóng gói `Release`; Nhật chụp ảnh giao diện; Vinh hoàn thiện Word và HDSD.
* **Tuần 5 – Truyền thông & Vấn đáp:** Vinh dựng video và gắn link/QR; deploy và ghi `web-link.txt`; cả nhóm **giải thích chéo từng dòng code thuật toán**; nộp bài trước hạn 3 ngày.

---

## 8. QUY CÁCH NỘP BÀI & LƯU Ý SỐNG CÒN

> [!CAUTION]
> **ĐIỀU KIỆN ĐỂ KHÔNG BỊ 0 ĐIỂM (THEO QUY ĐỊNH CỦA KHOA):**
> 1. **Không dùng thư viện tô màu có sẵn:** Welsh–Powell, DSATUR, BFS, FFD, clique đều tự viết bằng Python thuần.
> 2. **Hiểu từng dòng code:** Giảng viên có thể chỉ bất kỳ thành viên nào giải thích một đoạn code thuật toán. Cả 5 người phải hiểu $\deg(v)$, $d_{sat}(v)$, luồng chạy của hai thuật toán và vì sao $\omega(G) \le \chi(G)$.
> 3. **Không sao chép nguyên văn** code hay tài liệu của dự án tham khảo (GraphTheory_HTTPS dùng NetworkX và cùng đề tài).

Link nộp bài (Google Drive / GitHub) có đúng **3 thư mục**:
1. `Document/`: báo cáo `.docx` (Times New Roman 13pt, giãn dòng 1.5, lề trên 3cm – dưới 3.5cm – trái 3.5cm – phải 2cm), slide `.pptx`, HDSD (`.pdf`/`.docx`), video `.mp4` (video lưu ngoài repo, ghi link trong `Document/README.md`).
2. `Source/`: mã nguồn sạch của backend và frontend.
3. `Release/`: `run_app.bat` chạy 1 lần bấm (mở backend + frontend + trình duyệt) và `web-link.txt` ghi link web đã deploy để giảng viên thử ngay.

---

## 9. TIÊU CHÍ THEO LƯU Ý CUỐI KỲ

### 9.1. Ưu tiên trực quan hóa, không nộp nhiều code
* Code gọn, dễ giải thích; không thêm hạ tầng nặng (Docker, PostgreSQL, đăng nhập) làm lu mờ thuật toán.
* Đầu tư vào đồ thị Cytoscape, mô phỏng từng bước và hình minh họa rõ ràng trong báo cáo.

### 9.2. Chức năng gắn với nghiệp vụ thực tế
Khóa ca cố định (F11), cảnh báo thiếu phòng (F05), chỉnh sửa thủ công có kiểm tra trùng tức thì (F09, F12), cảnh báo sinh viên thi dồn trong ngày (F09), tra cứu và xuất lịch cá nhân (F09, F15). Chương 2 cần có mục tham khảo ứng dụng thực tế (ví dụ phần mềm mã nguồn mở FET, UniTime và cách phòng đào tạo đang xếp lịch thi).

### 9.3. Luận điểm phản biện "Vì sao không chọn cách khác" (Chương 3 & Q&A)
* **Thuật toán:** Vét cạn/quay lui cho số ca tối thiểu nhưng bùng nổ thời gian khi số môn lớn (bài toán NP-khó); tô tham lam theo thứ tự nhập tốn nhiều ca hơn → chứng minh bằng F08, F14 và bộ dữ liệu Bẫy.
* **Mô hình:** Vì sao chọn *môn = đỉnh, chung sinh viên = cạnh* (đồ thị vô hướng có trọng số).
* **BFS:** Tách cụm môn độc lập để phân tích và hiển thị; số ca cần dùng không đổi.
* **Thư viện:** Không dùng NetworkX vì thư viện không cho xem từng bước, nên không trực quan hóa và giải thích được thuật toán.
* **Nền tảng:** Web (FastAPI + React + Cytoscape) dễ trực quan hóa tương tác và giảng viên mở thử ngay trên trình duyệt.

---

## 10. CHI TIẾT 3 CHỨC NĂNG ƯU TIÊN (F13, F14, F15)

### F13 – "Vì sao không thể ít ca hơn?" (Quân + Huy)
* **Ý tưởng:** Tìm nhóm môn đôi một trùng sinh viên lớn nhất (clique, kích thước $\omega(G)$). Các môn trong nhóm buộc phải ở các ca khác nhau.
* **Cơ sở:** $\omega(G) \le \chi(G) \le k$. Nếu $\omega(G) = k$ → lịch **đã tối ưu**; nếu $\omega(G) < k$ → "chưa chứng minh được là tối ưu".
* **Cài đặt:** Bron–Kerbosch có chốt (pivot) bằng `set`; giới hạn số bước cho bộ Lớn, vượt giới hạn thì trả clique lớn nhất tìm được (vẫn là cận dưới hợp lệ).
* **API:** `GET /api/lower-bound` → `{ "clique": [...], "lower_bound": 4, "welsh_powell_colors": 5, "dsatur_colors": 4, "welsh_powell_optimal": false, "dsatur_optimal": true, "explanation": "..." }`.
* **Giao diện:** viền nổi các đỉnh trong clique + thẻ "Cần ít nhất 4 ca vì 4 môn này đôi một trùng sinh viên".
* **Hoàn thành khi:** đúng trên bộ Nhỏ (kiểm tra tay) và bộ Bẫy (clique = 2, DSATUR = 2 → tối ưu; Welsh–Powell = 4 → chưa tối ưu).

### F14 – Thử nhiều thứ tự đỉnh ngẫu nhiên (Quân + Nhật)
* **Ý tưởng:** Tô tham lam với ~100 thứ tự đỉnh ngẫu nhiên, đếm số ca mỗi lần, so với Welsh–Powell và DSATUR → chứng minh thứ tự chọn đỉnh quyết định số ca.
* **Cài đặt:** `random.Random(seed)` cố định để số liệu lặp lại được.
* **API:** `GET /api/random-orders?n=100&seed=42` → `{ "histogram": {"4": 12, "5": 61, "6": 27}, "best": 4, "worst": 6, "welsh_powell_colors": 5, "dsatur_colors": 4 }`.
* **Giao diện:** biểu đồ cột Recharts (trục ngang = số ca, trục dọc = số lần), đánh dấu vị trí hai thuật toán.
* **Hoàn thành khi:** chạy được trên 4 bộ dữ liệu; số liệu bộ Vừa và Lớn đưa vào Chương 4.

### F15 – Xuất lịch cá nhân `.ics` + QR (Nhật)
* **Ý tưởng:** Nhập MSSV → xem lịch → "Thêm vào lịch" tải file `.ics`; kèm QR dẫn tới trang tra cứu của MSSV đó.
* **Cài đặt:** sinh nội dung iCalendar ở frontend (mỗi môn một `VEVENT`: tên môn, phòng, giờ bắt đầu/kết thúc quy đổi từ giờ Việt Nam `UTC+7` sang UTC `Z`); QR bằng thư viện nhỏ.
* **Phụ thuộc:** API `GET /api/students/{mssv}/schedule` và cấu hình giờ từng ca (F11).
* **Lưu ý:** QR chỉ quét được khi trỏ tới **link đã deploy**, không dùng được với `localhost`.
* **Hoàn thành khi:** file `.ics` nhập vào Google Calendar đúng ngày giờ; QR quét bằng điện thoại mở đúng trang.

---

## 11. QUY CHUẨN TRÌNH BÀY & KIỂM DUYỆT BẢN WORD

1. **Mẫu và đánh số:** dùng mẫu báo cáo của khoa và file *QUY ĐỊNH THỰC HIỆN ĐỒ ÁN LÝ THUYẾT ĐỒ THỊ.pdf*. Chương và mục đánh số Ả-rập (`CHƯƠNG 1.`, `2.1.`, `2.1.1.`), chỉ dùng số La Mã cho số trang phần đầu; không đặt `:` hay `;` sau tên đề mục. Caption `Hình x.y`, `Bảng x.y` đồng bộ với danh mục tự động. Mỗi chương có link/QR video và khung "Tóm tắt chương".
2. **Không dán nhiều code:** Chương 1 và 3 dùng lưu đồ + mã giả; chỉ chèn đoạn code lõi 10–20 dòng (hàm tính $d_{sat}$, vòng gán màu Welsh–Powell, FFD). Toàn bộ mã nguồn dẫn link ở Phụ lục.
3. **Trích dẫn:** chuẩn IEEE; mọi tài liệu trong danh mục đều được trích trong bài. Bổ sung bài gốc Welsh–Powell (1967) và Brélaz (1979). Ghi rõ tên, phiên bản và phạm vi sử dụng các công cụ AI.
4. **Không ghi sai:** không viết "DSATUR tìm được $\chi(G)$" hay "số ca tối thiểu $\chi(G)$" (xem mục 1); không nhầm BFS là "duyệt theo chiều sâu" như trong mẫu năm trước.
5. **Rà soát trước hạn:** chậm nhất 3 ngày trước buổi thuyết trình, rà chính tả, thuật ngữ, đánh số hình/bảng, số liệu khớp giữa bảng và lời văn, văn phong khoa học.

---

# ExamGraph (`exam-graph-scheduler`)

Ứng dụng web xếp lịch thi tập trung cho sinh viên bằng thuật toán tô màu đồ thị **Welsh–Powell** và **DSATUR**, trực quan hóa mô phỏng từng bước và hỗ trợ tự xếp lịch tương tác.

- **Môn học:** `2511COMP170105` — Lý thuyết đồ thị và Ứng dụng (Trường Đại học Sư phạm TP.HCM — HCMUE)
- **Nhóm thực hiện:** **Hoàng Kim Code**
- **Repository:** [huydhb/exam-graph-scheduler](https://github.com/huydhb/exam-graph-scheduler)

---

## Bản triển khai trực tuyến

| Thành phần | Địa chỉ | Ghi chú |
| :--- | :--- | :--- |
| **Web App (Vercel)** | [https://examgraph-scheduler.vercel.app](https://examgraph-scheduler.vercel.app) | Khớp với [`Release/web-link.txt`](Release/web-link.txt) |
| **API Docs (Swagger UI)** | [https://exam-graph-scheduler.onrender.com/docs](https://exam-graph-scheduler.onrender.com/docs) | Tài liệu tương tác các endpoint `/api/*` |
| **Health Check** | [https://exam-graph-scheduler.onrender.com/api/health](https://exam-graph-scheduler.onrender.com/api/health) | Trạng thái hoạt động Backend FastAPI |

> **Lưu ý vận hành (Render Free):** Backend dùng SQLite nhúng tại `/tmp/examgraph.db` và tự khởi tạo 4 bộ dữ liệu mẫu khi chạy. Hệ thống đã gắn cronjob giữ thức qua `/api/health`; nếu container khởi động lại, lần truy cập đầu tiên có thể chờ ~30–50 giây và dữ liệu upload tạm sẽ đặt lại về 4 bộ mẫu chuẩn. Chi tiết triển khai xem [`Release/DEPLOY.md`](Release/DEPLOY.md).

---

## Thành viên nhóm

| Thành viên | Vai trò | Phạm vi phụ trách chính |
| :--- | :--- | :--- |
| **Lê Hoàng Quân** *(Nhóm trưởng)* | Backend & Thuật toán | Kiến trúc FastAPI, SQLite, thuật toán lõi F02–F05, F12–F14, API |
| **Đặng Hoàng Bảo Huy** | Frontend Đồ thị & Mô phỏng | Khung React/Vite, Cytoscape F06, mô phỏng từng bước F07, giao diện F13 |
| **Hoàng Minh Nhật** | Frontend Giao diện & Nghiệp vụ | Bố cục 8 trang, Tổng quan, F01/F10 UI, F11, F12, F08, F14, F09, F15 |
| **Phạm Gia Minh Hiếu** | Dữ liệu, Kiểm thử & Đóng gói | 4 bộ dữ liệu chuẩn, đọc/xuất Excel F01/F09, unit test, `Release/` |
| **Phan Thành Vinh** | Tài liệu & Truyền thông | Báo cáo Word, lưu đồ, HDSD (trang `/help`), slide, video demo |

---

## Tính năng chính (8 trang & 15 chức năng)

### 8 màn hình ứng dụng

| Trang | Đường dẫn | Chức năng tích hợp |
| :--- | :--- | :--- |
| **Tổng quan** | `/` | Thống kê nhanh bộ dữ liệu hiện hành, quy trình 4 bước, đồ thị thu nhỏ |
| **Dữ liệu** | `/datasets` | **F01** Nhập Excel/CSV (làm sạch, chặn công thức độc hại) · **F10** Nạp 4 bộ dữ liệu chuẩn |
| **Thiết lập** | `/settings` | **F11** Cấu hình số ca/ngày, giờ thi, số ca tối đa $K$, danh sách phòng và khóa ca cố định |
| **Đồ thị & Mô phỏng** | `/graph` | **F02** Dựng đồ thị xung đột · **F03** Thành phần liên thông (BFS) · **F04** Chạy Welsh–Powell & DSATUR · **F06** Đồ thị tương tác · **F07** Mô phỏng từng bước + bảng bậc/$d_{\text{sat}}$ · **F13** Cận dưới clique *"Vì sao không thể ít ca hơn?"* |
| **Tự xếp lịch** | `/practice` | **F12** Kéo thả môn vào ca, kiểm tra hợp lệ/khả thi trong $K$ ca, gợi ý $d_{\text{sat}}$, hoàn tác, tự xếp phần còn lại |
| **So sánh** | `/benchmark` | **F08** Benchmark số ca, thời gian chạy, số phòng · **F14** Thử ~100 thứ tự đỉnh ngẫu nhiên |
| **Lịch thi** | `/timetable` | **F05** Phân phòng FFD · **F09** Lưới Ngày × Ca × Phòng, đổi ca kiểm tra xung đột, xuất Excel `.xlsx` · **F15** Tra cứu MSSV, xuất `.ics` (`UTC+7`) và mã QR |
| **Hướng dẫn** | `/help` | Hướng dẫn thao tác các chức năng ngay trên ứng dụng |

### Nguyên tắc học thuật & cài đặt

- **Thuật toán thuần Python:** Toàn bộ Welsh–Powell, DSATUR, BFS, First-Fit Decreasing (FFD) và tìm clique Bron–Kerbosch đều tự cài đặt từ đầu bằng `list`, `dict`, `set`, `deque` (không dùng `networkx` hay `igraph`). `Cytoscape.js` chỉ đảm nhiệm vẽ và tương tác đồ thị.
- **Thuật ngữ chuẩn:** Vì Welsh–Powell và DSATUR là thuật toán heuristic, số ca $k$ thu được được gọi là **"số ca thuật toán dùng"** (cận trên của sắc số $\chi(G)$), **không** gọi là sắc số; chỉ kết luận tối ưu khi chứng minh được $k = \omega(G)$ qua cận dưới clique (F13).

---

## 4 bộ dữ liệu chuẩn

Chi tiết đóng gói và kịch bản benchmark xem [`Release/README.txt`](Release/README.txt) và [`Source/backend/tests/test_benchmark_script.py`](Source/backend/tests/test_benchmark_script.py).

| Bộ dữ liệu | Mã | Quy mô | Kết quả chuẩn |
| :--- | :--- | :--- | :--- |
| **Bộ Nhỏ** | `small` | 10 môn · 100 SV · 18 cạnh | Kiểm tra tay & demo luồng từng bước |
| **Bộ Vừa** | `medium` | 40 môn · 800 SV · 237 cạnh (mật độ 30.38%) | Thử nghiệm phân phòng & so sánh ngẫu nhiên |
| **Bộ Lớn** | `large` | 150 môn · 3.000 SV · 3.355 cạnh (mật độ 30.02%) | Welsh–Powell: **29 ca** · DSATUR: **28 ca** |
| **Bộ Bẫy (Crown)** | `counterexample` | Đồ thị Crown 8 đỉnh (thứ tự xen kẽ) | Clique $\omega(G) = 2$ · Welsh–Powell: **4 ca** · DSATUR: **2 ca** (tối ưu) |

---

## Công nghệ sử dụng

- **Backend:** Python `3.12+`, FastAPI, Uvicorn, SQLite (WAL), `openpyxl`, `python-multipart` ([`Source/backend/requirements.txt`](Source/backend/requirements.txt))
- **Frontend:** Node.js `20.19+` (hoặc `22.12+`), React 19, TypeScript, Vite, Tailwind CSS v4, `cytoscape`, `recharts`, `lucide-react`, `qrcode.react` ([`Source/frontend/package.json`](Source/frontend/package.json))

---

## Hướng dẫn chạy cục bộ (Local)

### 1. Cài đặt phụ thuộc lần đầu

Mở PowerShell tại thư mục gốc dự án:

```powershell
# Frontend
cd Source/frontend
npm ci

# Backend
cd ../backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Chạy ứng dụng

#### Cách 1: Chạy 1 lần bấm trên Windows (Khuyên dùng)
Nhấp đúp vào [`Release/run_app.bat`](Release/run_app.bat) (hoặc chạy `powershell -NoProfile -ExecutionPolicy Bypass -File Release\start-dev.ps1`). Script tự khởi động Backend (`http://127.0.0.1:8000`), đặt `VITE_USE_MOCK=false` cho Frontend (`http://127.0.0.1:5173`) và mở trình duyệt. Nhấn `Ctrl + C` để tắt sạch cả hai tiến trình.

#### Cách 2: Chạy thủ công bằng 2 terminal

- **Terminal 1 — Backend:**
  ```powershell
  cd Source/backend
  .venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
  ```
- **Terminal 2 — Frontend (bắt buộc đặt `VITE_USE_MOCK=false` để gọi API thật qua Vite proxy):**
  ```powershell
  cd Source/frontend
  $env:VITE_USE_MOCK = "false"
  npm run dev
  ```
  *(Hoặc tạo file `Source/frontend/.env.local` theo mẫu [`Source/frontend/.env.example`](Source/frontend/.env.example) với nội dung `VITE_USE_MOCK=false`.)*

Truy cập ứng dụng tại `http://127.0.0.1:5173` và tài liệu API tại `http://127.0.0.1:8000/docs`.

---

## Kiểm thử & Build

- **Backend (22 bộ unit test):**
  ```powershell
  cd Source/backend
  .venv\Scripts\python.exe -m unittest discover -s tests
  ```
- **Frontend (kiểm tra TypeScript + build production):**
  ```powershell
  cd Source/frontend
  npm run build
  ```

---

## Cấu trúc thư mục & Tài liệu

```text
exam-graph-scheduler/
├── Document/          # Báo cáo, slide, HDSD, video links và bộ tài liệu thiết kế
├── Source/
│   ├── backend/       # FastAPI, thuật toán Python thuần, SQLite, Excel I/O, 22 bộ unit test
│   ├── frontend/      # React + TypeScript + Vite + Tailwind + Cytoscape
│   └── datasets/      # 4 bộ dữ liệu chuẩn + file Excel mẫu nhập liệu
├── Release/           # run_app.bat, start-dev.ps1, sample-data/, DEPLOY.md, web-link.txt
├── render.yaml        # Blueprint deploy Backend lên Render
└── README.md
```

- Kế hoạch triển khai & phân công: [`Document/ThietKe/ke_hoach_trien_khai.md`](Document/ThietKe/ke_hoach_trien_khai.md)
- Mục lục tài liệu thiết kế & đặc tả F01–F15: [`Document/ThietKe/README.md`](Document/ThietKe/README.md)
- Theo dõi tiến độ & trạng thái chức năng: [`Document/ThietKe/08_lo_trinh_va_phan_cong.md`](Document/ThietKe/08_lo_trinh_va_phan_cong.md)
- Tài liệu nộp bài & liên kết Video/Drive: [`Document/README.md`](Document/README.md)
- Hướng dẫn deploy Render/Vercel & kiểm thử QR: [`Release/DEPLOY.md`](Release/DEPLOY.md)

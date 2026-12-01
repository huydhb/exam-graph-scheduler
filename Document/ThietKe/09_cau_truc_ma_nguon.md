# 09 — Cấu trúc mã nguồn

Cấu trúc dưới đây dựa trên khung repo hiện có (`huydhb/exam-graph-scheduler`). File đánh dấu ✱ là **file dự kiến**, chưa có trong repo.

## 1. Cây thư mục

```text
exam-graph-scheduler/
├── README.md                         Giới thiệu, cách chạy nhanh
├── .gitignore                        Bỏ qua node_modules, .venv, dist, storage
│
├── Document/                         ← Vinh
│   ├── BaoCao/                       File Word báo cáo
│   ├── Slide/                        File .pptx
│   ├── HuongDan/                     File hướng dẫn sử dụng
│   ├── Video/                        Ghi link video (video lưu trên Drive)
│   ├── TaiLieuThamKhao/              Tài liệu kèm bản nộp
│   └── ThietKe/                      Bộ tài liệu thiết kế (thư mục này)
│       ├── README.md, 01_ … 09_*.md
│       ├── ke_hoach_trien_khai.md
│       ├── design-system.md
│       ├── chuc_nang/                F01–F15
│       ├── mockups/                  Ảnh định hướng giao diện
│       └── flowcharts/               Lưu đồ Draw.io cho báo cáo
│
├── Source/
│   ├── backend/
│   │   ├── requirements.txt, requirements-lock.txt
│   │   ├── app/
│   │   │   ├── main.py               Khởi tạo FastAPI, gắn router
│   │   │   ├── api/                  ← Quân
│   │   │   │   ├── health.py         (đã có)
│   │   │   │   ├── datasets.py ✱     F01, F10
│   │   │   │   ├── config.py ✱       F11
│   │   │   │   ├── graph.py ✱        F02, F03, F13
│   │   │   │   ├── runs.py ✱         F04, F07, F08, F14
│   │   │   │   ├── practice.py ✱     F12
│   │   │   │   └── schedule.py ✱     F05, F09, F15
│   │   │   ├── schemas/ ✱            ← Quân: Pydantic (SubjectNode, StepLog, ExamConfig…)
│   │   │   ├── services/ ✱           ← Quân: điều phối chạy → kiểm chứng → lưu
│   │   │   ├── algorithms/           ← Quân (Python thuần, không thư viện đồ thị)
│   │   │   │   ├── graph_builder.py ✱      F02
│   │   │   │   ├── bfs_components.py ✱     F03
│   │   │   │   ├── welsh_powell.py ✱       F04
│   │   │   │   ├── dsatur.py ✱             F04
│   │   │   │   ├── room_allocation.py ✱    F05
│   │   │   │   ├── validators.py ✱         F09, F12 (dùng chung)
│   │   │   │   ├── hint.py ✱               F12
│   │   │   │   ├── feasibility.py ✱        F12
│   │   │   │   ├── clique.py ✱             F13
│   │   │   │   └── random_orders.py ✱      F14
│   │   │   ├── io/                   ← Hiếu
│   │   │   │   ├── excel_reader.py ✱       F01
│   │   │   │   └── excel_writer.py ✱       F09
│   │   │   ├── models/, repositories/ ✱    ← Quân: bảng SQLite (file 04)
│   │   ├── scripts/                  ← Hiếu
│   │   │   └── generate_datasets.py ✱      F10
│   │   ├── tests/                    ← Hiếu
│   │   │   ├── test_health.py        (đã có)
│   │   │   ├── test_coloring.py ✱    Zero-Conflict, Completeness, bộ Bẫy
│   │   │   ├── test_rooms.py ✱       Room Capacity, một SV một phòng
│   │   │   └── test_import.py ✱      5 trường hợp nhập file
│   │   └── storage/                  SQLite, file tải lên (không commit)
│   │
│   ├── datasets/                     ← Hiếu
│   │   ├── templates/                File Excel mẫu
│   │   └── small/  medium/  large/  counterexample/   (đã có thư mục; counterexample = bộ Bẫy)
│   │
│   └── frontend/
│       ├── package.json, package-lock.json, vite.config.ts, tsconfig.json
│       └── src/
│           ├── main.tsx
│           ├── app/App.tsx           ← Huy: router, bố cục khung (Nhật thêm mục menu)
│           ├── components/           ← Nhật: thành phần giao diện dùng chung
│           │   └── ui/               FeaturePlaceholder (đã có), slotColors.ts ✱
│           ├── features/
│           │   ├── dashboard/        ← Nhật: Tổng quan (đã có khung)
│           │   ├── datasets/         ← Nhật: Dữ liệu F01, F10 (đã có khung)
│           │   ├── exam-settings/    ← Nhật: Thiết lập F11
│           │   ├── graph/            ← Huy: F06, F13 (đã có khung)
│           │   ├── simulation/       ← Huy: F07
│           │   ├── practice/ ✱       ← Nhật: Tự xếp lịch F12
│           │   ├── benchmark/        ← Nhật: So sánh F08, F14
│           │   ├── timetable/        ← Nhật: Lịch thi F09, F15
│           │   └── help/ ✱           ← Nhật + Vinh: Hướng dẫn
│           ├── services/api.ts       Hàm gọi API (đã có)
│           ├── types/index.ts        Kiểu dữ liệu dùng chung (đã có)
│           ├── mocks/                Dữ liệu minh họa — không dùng cho số liệu báo cáo
│           └── styles/index.css
│
└── Release/                          ← Hiếu
    ├── run_app.bat, start-dev.ps1    (đã có)
    ├── README.txt                    (đã có)
    ├── web-link.txt                  Link bản deploy (đã có, cần điền)
    ├── sample-data/                  Bộ dữ liệu mẫu kèm bản nộp
    └── app/                          Bản build nếu cần
```

## 2. Quy ước theo khu vực

### 2.1. Backend
- `algorithms/` **không** đọc file, không truy cập CSDL, không import FastAPI → test độc lập được.
- Mỗi hàm thuật toán ≤ ~40 dòng, có comment tiếng Việt giải thích $\deg(v)$, $d_{sat}(v)$, bước gán màu.
- `api/` chỉ nhận request, gọi `services/`, trả response.
- Tên trường JSON theo file 04.

### 2.2. Frontend
- Mỗi trang một thư mục trong `features/`; trang này dùng thành phần của trang khác thì **import**, không sửa file của người khác.
- `types/`, `services/api.ts`, `app/App.tsx` là file dùng chung — sửa phải báo nhóm trong Pull Request.
- Màu ca chỉ lấy từ `components/ui/slotColors.ts`; không dùng đỏ, vàng, cam cho màu ca.
- `mocks/` chỉ để dựng giao diện khi API chưa xong.

### 2.3. Dữ liệu & Release
- Bộ dữ liệu trong `Source/datasets/` là dữ liệu giả, sinh bằng script có seed cố định.
- `Release/` chỉ chứa script chạy, link deploy và dữ liệu mẫu; không commit `node_modules`, `.venv`, `dist`.

## 3. Đối chiếu với tài liệu cũ

Bản nháp đặc tả ban đầu trên Google Docs đang ghi cấu trúc cũ (`backend/algorithms/`, `backend/data_io/`). **Repo và file này là chuẩn**; khi cập nhật Google Docs, sửa phần cấu trúc mã nguồn theo cây thư mục ở mục 1.

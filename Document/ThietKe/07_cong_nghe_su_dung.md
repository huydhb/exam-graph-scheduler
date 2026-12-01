# 07 — Công nghệ sử dụng

## 1. Sơ đồ công nghệ

```mermaid
flowchart LR
    B["Trình duyệt<br/>React 19 + TypeScript<br/>Tailwind CSS 4 · Cytoscape.js · Recharts · Lucide"]
    V["Vite<br/>(dev server + proxy /api)"]
    F["Python 3.12+ · FastAPI · Uvicorn<br/>thuật toán Python thuần"]
    D[("SQLite")]
    X[["Excel / CSV<br/>openpyxl · csv"]]
    B --> V --> F --> D
    F --> X
```

## 2. Bảng công nghệ

| Tầng | Công nghệ | Phiên bản (theo repo) | Dùng cho |
| :--- | :--- | :--- | :--- |
| Giao diện | React + TypeScript | React 19, TypeScript 5.9 | 8 trang, trạng thái mô phỏng và tự xếp lịch |
| | Vite | 8 | Chạy dev, build, proxy `/api` |
| | Tailwind CSS | 4 | Bố cục, màu theo `design-system.md` |
| | React Router | 7 | Điều hướng 8 trang |
| | Cytoscape.js | 3 | Vẽ đồ thị xung đột (F06, F07, F13) |
| | Lucide | 0.577 | Icon |
| | Recharts | *cần thêm* (`^3.0.0`, tương thích React 19) | Biểu đồ so sánh (F08, F14) |
| | `qrcode.react` | *cần thêm* | Mã QR (F15) |
| Backend | Python | 3.12+ | Thuật toán |
| | FastAPI + Uvicorn | FastAPI 0.115+ | REST API, tài liệu `/docs` tự sinh, kiểm tra dữ liệu bằng Pydantic |
| | `openpyxl` | *cần thêm* | Đọc/ghi Excel (F01, F09) |
| | `sqlite3` (có sẵn trong Python) | — | Lưu dữ liệu |
| | `httpx` | 0.28+ | Kiểm thử API |
| Môi trường | Node.js | 20.19+ hoặc 22.12+ | Chạy frontend |
| Đóng gói | `run_app.bat`, `start-dev.ps1` | — | Mở backend + frontend bằng một lần bấm |
| Deploy | Vercel (frontend), Render (backend) | — | Bản demo cho giảng viên |

## 3. Lý do lựa chọn

### 3.1. Python + FastAPI cho phần thuật toán
- Python viết thuật toán đồ thị ngắn gọn, đọc gần như mã giả → dễ giải thích từng dòng khi vấn đáp.
- FastAPI tự sinh trang `/docs` để thử API, tự kiểm tra kiểu dữ liệu đầu vào.
- Toàn bộ thuật toán chỉ dùng thư viện chuẩn (`collections`, `random`, `time`).

### 3.2. React + TypeScript cho giao diện
- Trang **Mô phỏng** và **Tự xếp lịch** có nhiều trạng thái thay đổi liên tục (bước hiện tại, tốc độ, môn đang kéo, gợi ý, xung đột). React quản lý trạng thái theo thành phần nên code gọn và ít lỗi hơn so với thao tác DOM bằng tay.
- TypeScript bắt lỗi sai tên trường giữa frontend và API ngay khi viết code.
- Mỗi trang là một thư mục `features/` riêng → 5 người làm song song ít đụng file của nhau.

### 3.3. Cytoscape.js cho đồ thị
- Thư viện chuyên vẽ đồ thị: phóng to, kéo đỉnh, nhiều kiểu bố cục, đổi màu từng đỉnh theo dữ liệu.
- **Chỉ dùng để vẽ**; không dùng các hàm thuật toán của thư viện.

### 3.4. SQLite cho lưu trữ
- Một file, không cần cài đặt máy chủ → giảng viên chạy được ngay bằng `run_app.bat`.
- Đủ cho quy mô đồ án (vài nghìn sinh viên, vài trăm môn).

### 3.5. Vite proxy thay cho CORS mở
- Khi chạy máy cá nhân, frontend gọi `/api` cùng nguồn qua proxy → không phải mở CORS cho mọi nguồn.

## 4. Công nghệ cân nhắc nhưng không dùng

| Công nghệ | Lý do không dùng |
| :--- | :--- |
| **NetworkX / igraph** | Vi phạm yêu cầu tự cài đặt thuật toán; thư viện không cho xem từng bước nên không trực quan hóa, không giải thích được |
| PostgreSQL / MySQL | Phải cài máy chủ CSDL, quá nặng so với nhu cầu |
| Docker | Giảng viên phải cài Docker mới chạy được; `run_app.bat` đơn giản hơn |
| Đăng nhập JWT, phân quyền | Ngoài trọng tâm môn học (xem file 06) |
| HTML/JS thuần không framework | Khó quản lý trạng thái mô phỏng và tự xếp lịch khi nhiều người cùng làm |
| Ứng dụng desktop (Tkinter, WinForms) | Khó làm đồ thị tương tác đẹp; không có bản web để giảng viên mở thử ngay |

## 5. Cài đặt và chạy

```powershell
# Frontend
cd Source/frontend
npm ci
npm run dev            # http://127.0.0.1:5173

# Backend (terminal khác)
cd Source/backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Sau khi cài lần đầu, dùng `Release/run_app.bat` để mở cả hai.

## 6. Thư viện cần bổ sung vào repo

| Thư viện | Chỗ thêm | Người thêm | Cho chức năng |
| :--- | :--- | :--- | :--- |
| `recharts` (`^3.0.0`) | `Source/frontend/package.json` | Nhật | F08, F14 |
| `qrcode.react` | `Source/frontend/package.json` | Nhật | F15 |
| `openpyxl` | `Source/backend/requirements.txt` | Hiếu | F01, F09 |
| `python-multipart` | `Source/backend/requirements.txt` | Hiếu | Nhận file tải lên (F01) |

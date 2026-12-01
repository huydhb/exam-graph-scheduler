# exam-graph-scheduler

Ứng dụng xếp lịch thi tập trung bằng tô màu đồ thị Welsh–Powell và DSATUR.

Tên sản phẩm: **ExamGraph**. Repository: [huydhb/exam-graph-scheduler](https://github.com/huydhb/exam-graph-scheduler).

## Cấu trúc

- `Document/`: báo cáo, slide, hướng dẫn, video và thiết kế.
- `Source/frontend/`: React + TypeScript + Vite + Tailwind CSS.
- `Source/backend/`: Python + FastAPI; vị trí dành cho thuật toán và SQLite.
- `Source/datasets/`: file mẫu và các bộ dữ liệu kiểm thử.
- `Release/`: launcher phục vụ phát triển, hướng dẫn và vị trí bản đóng gói.

## Chạy nhanh

Yêu cầu Node.js 20.19+ (hoặc 22.12+) và Python 3.12+.

Frontend:

```powershell
cd Source/frontend
npm ci
npm run dev
```

Backend (terminal khác):

```powershell
cd Source/backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Mở http://127.0.0.1:5173. API docs: http://127.0.0.1:8000/docs.
Sau khi cài dependency, có thể dùng `Release/run_app.bat` để mở hai server.

## Trạng thái khung dự án

Đã có layout, điều hướng sáu màn hình, dữ liệu môn mẫu, canvas Cytoscape và health API. Frontend dùng dữ liệu minh họa cục bộ; nút kiểm tra API gọi backend thật qua Vite proxy. Chưa cài đặt tô màu, phát lại thuật toán, nhập/xuất Excel, lưu SQLite hoặc phân phòng. Các màn hình đánh dấu rõ phần cần triển khai; không có kết quả benchmark giả.

Thuật toán tô màu sẽ tự cài đặt bằng Python. Cytoscape chỉ phục vụ vẽ đồ thị.

## Kiểm tra

```powershell
cd Source/frontend
npm run build
```

```powershell
cd Source/backend
.venv\Scripts\python.exe -m unittest discover -s tests
```

Tài liệu công cụ: [Vite](https://vite.dev/guide/), [Tailwind Vite plugin](https://tailwindcss.com/docs/installation/using-vite), [FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/).

Kế hoạch nhóm nằm trong [`Document/ThietKe/ke_hoach_trien_khai.md`](Document/ThietKe/ke_hoach_trien_khai.md). Tài liệu thiết kế (tổng quan, kiến trúc, thuật toán, dữ liệu, lưu đồ, phân công) và đặc tả 15 chức năng F01–F15 xem mục lục tại [`Document/ThietKe/README.md`](Document/ThietKe/README.md). Các tài liệu tham khảo gốc được giữ ở thư mục cha, ngoài repo; khi chuẩn bị nộp, gom tài liệu cần thiết vào `Document/TaiLieuThamKhao/`.

Repo quản lý source, tài liệu của nhóm và script trong `Release/`. Video và tài liệu tham khảo nặng lưu ngoài repo, ghi link trong `Document/README.md`. Bản build hoặc gói nộp ZIP sẽ đính kèm GitHub Releases theo tag; không commit `node_modules`, `.venv`, `dist` hay database runtime.

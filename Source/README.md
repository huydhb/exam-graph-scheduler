# Phân chia mã nguồn

| Thành viên | Điểm bắt đầu |
|---|---|
| Quân | `backend/app/algorithms`, `services`, `schemas`, `api` |
| Huy | `frontend/src/features/graph`, `simulation`, `app` |
| Nhật | `frontend/src/components`, `features/dashboard`, `datasets`, `exam-settings`, `benchmark`, `timetable` |
| Hiếu | `datasets`, `backend/app/io`, `backend/tests`, `backend/scripts`, `../Release` |
| Vinh | `../Document` |

## Ghép frontend và backend

- API hiện có: `GET /api/health`.
- Vite chuyển tiếp `/api` tới `127.0.0.1:8000`; không cần mở CORS wildcard.
- `frontend/src/types` chứa kiểu dữ liệu dùng chung trên client.
- `frontend/src/mocks` chỉ phục vụ minh họa; không dùng làm số liệu thực nghiệm.
- Chốt schema Dataset, ExamConfig, Graph, AlgorithmRun, SimulationStep, Schedule và ValidationResult trước khi triển khai các endpoint còn lại.
- Thuật toán trả log; frontend phát lại log. Một môn có thể chia nhiều phòng trong cùng ca, mỗi sinh viên chỉ có một phòng.
- Khi chưa tìm được lịch trong K ca, không tự kết luận vô nghiệm.
- `backend/storage` dành cho SQLite và file runtime, không đưa dữ liệu sinh viên thật lên GitHub.

Frontend có `package-lock.json`; dùng `npm ci` để tái tạo dependency. Backend có `requirements-lock.txt` ghi lại bộ phiên bản đã kiểm tra trên Python 3.14.2; dùng `python -m pip install -r requirements-lock.txt` khi cần tái tạo môi trường đó. `requirements.txt` là các dependency trực tiếp.

Các thư mục có `.gitkeep` là điểm mở rộng, chưa chứa chức năng đã cài đặt.

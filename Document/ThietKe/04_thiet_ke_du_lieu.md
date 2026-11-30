# 04 — Thiết kế dữ liệu

## 1. Nguyên tắc

| Nguyên tắc | Áp dụng |
| :--- | :--- |
| Gọn nhẹ | SQLite một file (`Source/backend/storage/examgraph.db`), không cần cài máy chủ CSDL |
| Không commit dữ liệu chạy | File `.db` và file tải lên nằm trong `.gitignore` |
| Tên thống nhất | Bảng, cột và trường JSON dùng tiếng Anh `snake_case`, khớp hợp đồng JSON ở Thẻ 05 |
| Mã nghiệp vụ là khóa | Dùng `subject_id` (mã môn), `mssv`, `room_id` (mã phòng) làm khóa trong phạm vi một bộ dữ liệu |
| Nhiều bộ dữ liệu | Mọi bảng dữ liệu đều có `dataset_id` để giữ song song 4 bộ mẫu và các bộ tải lên |

> **Cần thống nhất:** khung frontend hiện đặt kiểu `Course { studentCount }`, `ConflictEdge { sharedStudents }` (camelCase). Đề xuất: API trả `snake_case` theo Thẻ 05 (`student_count`, `weight`), frontend khai báo kiểu đúng tên đó trong `src/types`.

## 2. Sơ đồ thực thể – liên kết

```mermaid
erDiagram
    DATASETS ||--o{ SUBJECTS : "gồm"
    DATASETS ||--o{ STUDENTS : "gồm"
    DATASETS ||--o{ ENROLLMENTS : "gồm"
    DATASETS ||--o{ ROOMS : "gồm"
    DATASETS ||--|| EXAM_CONFIGS : "có"
    EXAM_CONFIGS ||--o{ FIXED_ASSIGNMENTS : "khóa"
    STUDENTS ||--o{ ENROLLMENTS : "đăng ký"
    SUBJECTS ||--o{ ENROLLMENTS : "được đăng ký"
    DATASETS ||--o{ ALGORITHM_RUNS : "chạy trên"
    ALGORITHM_RUNS ||--o{ RUN_ASSIGNMENTS : "gán ca"
    ALGORITHM_RUNS ||--o{ ROOM_ALLOCATIONS : "phân phòng"
    ROOM_ALLOCATIONS ||--o{ STUDENT_SEATS : "xếp chỗ"

    DATASETS {
        text dataset_id PK
        text name
        text source
        int seed
        text created_at
    }
    SUBJECTS {
        text dataset_id FK
        text subject_id PK
        text subject_name
        int input_order
    }
    STUDENTS {
        text dataset_id FK
        text mssv PK
        text full_name
    }
    ENROLLMENTS {
        text dataset_id FK
        text mssv FK
        text subject_id FK
    }
    ROOMS {
        text dataset_id FK
        text room_id PK
        int capacity
        text building
        int active
    }
    EXAM_CONFIGS {
        text dataset_id PK
        text start_date
        text days_off
        int slots_per_day
        text slot_times
        int max_slots
        int max_exams_per_day
    }
    FIXED_ASSIGNMENTS {
        text dataset_id FK
        text subject_id FK
        int color_id
    }
    ALGORITHM_RUNS {
        text run_id PK
        text dataset_id FK
        text algorithm
        int colors_used
        real execution_time_ms
        int total_conflicts
        int is_valid
        text steps_json
        text created_at
    }
    RUN_ASSIGNMENTS {
        text run_id FK
        text subject_id FK
        int color_id
    }
    ROOM_ALLOCATIONS {
        int allocation_id PK
        text run_id FK
        text subject_id FK
        int color_id
        text room_id FK
        int student_count
    }
    STUDENT_SEATS {
        int allocation_id FK
        text mssv FK
    }
```

## 3. Từ điển dữ liệu

### 3.1. `datasets` — bộ dữ liệu
| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| :--- | :--- | :--- | :--- |
| `dataset_id` | TEXT | PK | `small`, `medium`, `large`, `counterexample` (bộ Bẫy) hoặc mã bộ tải lên |
| `name` | TEXT | NOT NULL | Tên hiển thị |
| `source` | TEXT | `sample` \| `upload` \| `generated` | Nguồn |
| `seed` | INTEGER | NULL | Seed khi sinh ngẫu nhiên (F10) |
| `created_at` | TEXT | ISO 8601 | Thời điểm tạo |

### 3.2. `subjects` — môn thi (đỉnh)
| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| :--- | :--- | :--- | :--- |
| `dataset_id` | TEXT | FK, PK ghép | |
| `subject_id` | TEXT | PK ghép, chữ hoa | Mã môn |
| `subject_name` | TEXT | | Tên môn |
| `input_order` | INTEGER | NOT NULL | **Thứ tự xuất hiện trong dữ liệu** — dùng để phá hòa (bắt buộc cho bộ Bẫy) |

`student_count` và `degree` **không lưu**, tính khi dựng đồ thị để luôn đúng.

### 3.3. `students` — sinh viên
| Cột | Kiểu | Ràng buộc | Ý nghĩa |
| :--- | :--- | :--- | :--- |
| `dataset_id` | TEXT | FK, PK ghép | |
| `mssv` | TEXT | PK ghép | Giữ dạng chuỗi |
| `full_name` | TEXT | NULL | |

### 3.4. `enrollments` — đăng ký thi (đầu vào dựng cạnh)
| Cột | Kiểu | Ràng buộc |
| :--- | :--- | :--- |
| `dataset_id`, `mssv`, `subject_id` | TEXT | PK ghép `(dataset_id, mssv, subject_id)` → không thể trùng đăng ký |

### 3.5. `rooms` — phòng thi
| Cột | Kiểu | Ràng buộc |
| :--- | :--- | :--- |
| `dataset_id`, `room_id` | TEXT | PK ghép |
| `capacity` | INTEGER | `CHECK (capacity > 0)` |
| `building` | TEXT | NULL |
| `active` | INTEGER | 0/1, mặc định 1 |

### 3.6. `exam_configs` và `fixed_assignments` — thiết lập (F11)
| Cột | Kiểu | Ý nghĩa |
| :--- | :--- | :--- |
| `start_date` | TEXT | Ngày thi đầu tiên |
| `days_off` | TEXT (JSON) | Ví dụ `["sunday"]` |
| `slots_per_day` | INTEGER > 0 | Số ca mỗi ngày |
| `slot_times` | TEXT (JSON) | `[{"start":"07:30","end":"09:30"}, ...]`, không chồng giờ |
| `max_slots` | INTEGER > 0 | Giới hạn K |
| `max_exams_per_day` | INTEGER > 0 | Ngưỡng cảnh báo thi dồn |
| `fixed_assignments(subject_id, color_id)` | | Môn khóa vào ca; `color_id < max_slots` |

### 3.7. `algorithm_runs` — lần chạy thuật toán
| Cột | Kiểu | Ý nghĩa |
| :--- | :--- | :--- |
| `run_id` | TEXT PK | |
| `algorithm` | TEXT | `welsh_powell` \| `dsatur` \| `manual` (lịch tự xếp ở F12) |
| `colors_used` | INTEGER | **Số ca thuật toán dùng** (thay cho tên cũ `chromatic_number` ở Thẻ 05) |
| `execution_time_ms` | REAL | Thời gian chạy |
| `total_conflicts`, `is_valid` | INTEGER | Kết quả kiểm chứng |
| `steps_json` | TEXT | Nhật ký từng bước (mảng `StepLog`) |

### 3.8. `run_assignments`, `room_allocations`, `student_seats` — kết quả lịch
- `run_assignments(run_id, subject_id, color_id)`: môn nào ở ca nào.
- `room_allocations(allocation_id, run_id, subject_id, color_id, room_id, student_count)`: môn được chia vào phòng nào, bao nhiêu SV. Ràng buộc `UNIQUE(run_id, color_id, room_id)` — một phòng một môn mỗi ca *(theo đề xuất ở F05, bỏ ràng buộc này nếu nhóm cho nhiều môn chung phòng)*.
- `student_seats(allocation_id, mssv)`: sinh viên ngồi phòng nào. Hàm kiểm chứng (file 06) bảo đảm mỗi sinh viên có **đúng một** chỗ cho mỗi môn trong một lần chạy.

## 4. Ánh xạ đồ thị ↔ dữ liệu

| Khái niệm | Lấy từ đâu |
| :--- | :--- |
| Tập đỉnh $V$ | `subjects` của bộ dữ liệu |
| Sĩ số $s(v)$ | Đếm `enrollments` theo `subject_id` |
| Cạnh $E$, trọng số $w$ | Cặp môn cùng `mssv` trong `enrollments` |
| Bậc $\deg(v)$ | Số môn kề trong danh sách kề |
| Màu $c(v)$ | `run_assignments.color_id` |
| Kết quả Bin Packing | `room_allocations` |

Đồ thị được dựng bằng Python (F02). Câu SQL dưới đây chỉ dùng để **đối chiếu kết quả** khi kiểm thử:

```sql
-- Số sinh viên học chung từng cặp môn (mỗi cặp một lần, a < b)
SELECT a.subject_id AS u, b.subject_id AS v, COUNT(*) AS weight
FROM enrollments AS a
JOIN enrollments AS b
  ON a.dataset_id = b.dataset_id AND a.mssv = b.mssv AND a.subject_id < b.subject_id
WHERE a.dataset_id = :dataset_id
GROUP BY a.subject_id, b.subject_id;
```

## 5. File dữ liệu đầu vào

Định dạng Excel/CSV (chi tiết ở [F01](chuc_nang/F01_nhap_du_lieu.md)):

- Sheet `dang_ky`: `mssv`, `ho_ten` (tùy chọn), `ma_mon`, `ten_mon` (tùy chọn).
- Sheet `phong`: `ma_phong`, `suc_chua`, `toa_nha` (tùy chọn).

Khi nhập, `ma_mon` → `subject_id`, `ma_phong` → `room_id`, `suc_chua` → `capacity`. Bốn bộ mẫu lưu tại `Source/datasets/` cùng định dạng.

## 6. Hợp đồng JSON chính (tóm tắt)

| Đối tượng | Trường |
| :--- | :--- |
| `SubjectNode` | `id`, `name`, `student_count`, `degree`, `color_id`, `room_id` |
| `ConflictEdge` | `source`, `target`, `weight` |
| `StepLog` | `step`, `algorithm`, `active_node`, `dsat_value`, `assigned_color`, `explanation` |
| `RunMetrics` | `colors_used`, `execution_time_ms`, `total_conflicts`, `is_valid` |
| `ExamConfig` | Như mục 3.6 |
| `ValidationResult` | `conflicts[]`, `unassigned[]`, `heavy_students` |

Mẫu JSON đầy đủ nằm trong từng file chức năng.

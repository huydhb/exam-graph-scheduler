-- DDL SQLite của ExamGraph. Nguồn: Document/ThietKe/04_thiet_ke_du_lieu.md (mục 2–3).
-- Mọi bảng dữ liệu đều có dataset_id để giữ song song nhiều bộ dữ liệu.
-- Bật PRAGMA foreign_keys = ON khi mở kết nối.

CREATE TABLE IF NOT EXISTS datasets (
    dataset_id TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    source     TEXT NOT NULL CHECK (source IN ('sample', 'upload')),
    seed       INTEGER,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS subjects (
    dataset_id   TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    subject_id   TEXT NOT NULL CHECK (subject_id = upper(subject_id)),
    subject_name TEXT,
    input_order  INTEGER NOT NULL,  -- thứ tự xuất hiện trong dữ liệu, dùng để phá hòa
    PRIMARY KEY (dataset_id, subject_id)
);

CREATE TABLE IF NOT EXISTS students (
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    mssv       TEXT NOT NULL,
    full_name  TEXT,
    PRIMARY KEY (dataset_id, mssv)
);

CREATE TABLE IF NOT EXISTS enrollments (
    dataset_id TEXT NOT NULL,
    mssv       TEXT NOT NULL,
    subject_id TEXT NOT NULL,
    PRIMARY KEY (dataset_id, mssv, subject_id),
    FOREIGN KEY (dataset_id, mssv) REFERENCES students(dataset_id, mssv) ON DELETE CASCADE,
    FOREIGN KEY (dataset_id, subject_id) REFERENCES subjects(dataset_id, subject_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS rooms (
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    room_id    TEXT NOT NULL,
    capacity   INTEGER NOT NULL CHECK (capacity > 0),
    building   TEXT,
    active     INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
    PRIMARY KEY (dataset_id, room_id)
);

CREATE TABLE IF NOT EXISTS exam_configs (
    dataset_id        TEXT PRIMARY KEY REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    start_date        TEXT NOT NULL,
    days_off          TEXT NOT NULL DEFAULT '[]',  -- JSON, ví dụ ["sunday"]
    slots_per_day     INTEGER NOT NULL CHECK (slots_per_day > 0),
    slot_times        TEXT NOT NULL,               -- JSON [{"start":"07:30","end":"09:30"}, ...]
    max_slots         INTEGER NOT NULL CHECK (max_slots > 0),
    max_exams_per_day INTEGER NOT NULL CHECK (max_exams_per_day > 0)
);

CREATE TABLE IF NOT EXISTS fixed_assignments (
    dataset_id TEXT NOT NULL,
    subject_id TEXT NOT NULL,
    color_id   INTEGER NOT NULL CHECK (color_id >= 0),
    PRIMARY KEY (dataset_id, subject_id),
    FOREIGN KEY (dataset_id) REFERENCES exam_configs(dataset_id) ON DELETE CASCADE,
    FOREIGN KEY (dataset_id, subject_id) REFERENCES subjects(dataset_id, subject_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS algorithm_runs (
    run_id            TEXT PRIMARY KEY,
    dataset_id        TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    algorithm         TEXT NOT NULL CHECK (algorithm IN ('welsh_powell', 'dsatur', 'manual')),
    colors_used       INTEGER NOT NULL,  -- số ca thuật toán dùng (không phải sắc số)
    execution_time_ms REAL,
    total_conflicts   INTEGER NOT NULL DEFAULT 0,
    is_valid          INTEGER NOT NULL DEFAULT 1 CHECK (is_valid IN (0, 1)),
    steps_json        TEXT,              -- mảng StepLog
    created_at        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS run_assignments (
    run_id     TEXT NOT NULL REFERENCES algorithm_runs(run_id) ON DELETE CASCADE,
    dataset_id TEXT NOT NULL,
    subject_id TEXT NOT NULL,
    color_id   INTEGER NOT NULL CHECK (color_id >= 0),
    PRIMARY KEY (run_id, subject_id),
    FOREIGN KEY (dataset_id, subject_id) REFERENCES subjects(dataset_id, subject_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS room_allocations (
    allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id        TEXT NOT NULL REFERENCES algorithm_runs(run_id) ON DELETE CASCADE,
    dataset_id    TEXT NOT NULL,
    subject_id    TEXT NOT NULL,
    color_id      INTEGER NOT NULL CHECK (color_id >= 0),
    room_id       TEXT,                 -- NULL khi thiếu phòng cho sinh viên chưa có ghế (F05)
    student_count INTEGER NOT NULL CHECK (student_count >= 0),
    FOREIGN KEY (dataset_id, subject_id) REFERENCES subjects(dataset_id, subject_id) ON DELETE CASCADE,
    FOREIGN KEY (dataset_id, room_id) REFERENCES rooms(dataset_id, room_id) ON DELETE CASCADE,
    -- Một phòng chứa một môn mỗi ca (quyết định F05). Bỏ dòng này nếu nhóm cho nhiều môn chung phòng.
    UNIQUE (run_id, color_id, room_id)
);

CREATE TABLE IF NOT EXISTS student_seats (
    allocation_id INTEGER NOT NULL REFERENCES room_allocations(allocation_id) ON DELETE CASCADE,
    dataset_id    TEXT NOT NULL,
    mssv          TEXT NOT NULL,
    PRIMARY KEY (allocation_id, mssv),
    FOREIGN KEY (dataset_id, mssv) REFERENCES students(dataset_id, mssv) ON DELETE CASCADE
);

-- Đúng một dòng: dataset và lịch hiện hành.
CREATE TABLE IF NOT EXISTS app_state (
    id                INTEGER PRIMARY KEY CHECK (id = 1),
    active_dataset_id TEXT REFERENCES datasets(dataset_id) ON DELETE SET NULL,
    active_run_id     TEXT REFERENCES algorithm_runs(run_id) ON DELETE SET NULL,
    updated_at        TEXT
);

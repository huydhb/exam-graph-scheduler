"""F10 – Script nội bộ sinh file mẫu (templates) và 4 bộ dữ liệu cố định.

Chỉ nhóm phát triển chạy script này để tạo dữ liệu giả phục vụ minh họa, kiểm thử
và thực nghiệm (người dùng cuối không gọi từ giao diện hay API).

Bốn bộ dữ liệu cố định:
  - small:          10 môn, ~100 SV (minh họa từng bước, kiểm tra tay)
  - medium:         40 môn, ~800 SV, mật độ cạnh 25–35% (quy mô cấp khoa)
  - large:          150 môn, ~3.000 SV (đo hiệu năng, độ mượt đồ thị)
  - counterexample: 8 môn đồ thị Crown xen kẽ A1, B1, A2, B2... (WP = 4 ca, DSATUR = 2 ca)

Chạy từ thư mục gốc repo hoặc từ Source/backend:
  Source\\backend\\.venv\\Scripts\\python.exe Source\\backend\\scripts\\generate_datasets.py
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import random
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

BACKEND_DIR = Path(__file__).resolve().parents[1]
DATASETS_DIR = BACKEND_DIR.parent / "datasets"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.algorithms.dsatur import dsatur  # noqa: E402
from app.algorithms.graph_builder import Graph, build_graph  # noqa: E402
from app.algorithms.room_allocation import allocate_rooms  # noqa: E402
from app.algorithms.welsh_powell import welsh_powell  # noqa: E402

# Seed cố định để chạy lại luôn ra đúng bộ file đã commit.
SEED_SMALL = 202601
SEED_MEDIUM = 202602
SEED_LARGE = 202603

FIXED_TIMESTAMP = dt.datetime(2026, 12, 1, 0, 0, 0)
FIXED_ZIP_TIME = (2026, 12, 1, 0, 0, 0)

HO_LIST = [
    "Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ",
    "Võ", "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý",
]
DEM_LIST = [
    "Văn", "Thị", "Minh", "Hoàng", "Gia", "Bảo", "Thành", "Quốc",
    "Đức", "Ngọc", "Thanh", "Phương", "Tuấn", "Hải", "Anh", "Khánh",
]
TEN_LIST = [
    "An", "Bình", "Châu", "Dũng", "Đạt", "Giang", "Hà", "Hải",
    "Hiếu", "Huy", "Khánh", "Khoa", "Linh", "Long", "Mai", "Nam",
    "Ngân", "Nhật", "Nhi", "Phong", "Phúc", "Quân", "Quỳnh", "Sơn",
    "Tâm", "Thảo", "Thịnh", "Trang", "Trúc", "Tú", "Uyên", "Vinh",
]

SMALL_SUBJECTS: list[tuple[str, str]] = [
    ("GT1", "Giải tích 1"),
    ("DSTT", "Đại số tuyến tính"),
    ("NMLT", "Nhập môn lập trình"),
    ("CTDL", "Cấu trúc dữ liệu và giải thuật"),
    ("LTDT", "Lý thuyết đồ thị"),
    ("CSDL", "Cơ sở dữ liệu"),
    ("LTHDT", "Lập trình hướng đối tượng"),
    ("XSTK", "Xác suất thống kê"),
    ("MMT", "Mạng máy tính"),
    ("HDH", "Hệ điều hành"),
]

GENERAL_SUBJECT_NAMES = [
    "Giải tích 1", "Giải tích 2", "Đại số tuyến tính", "Xác suất thống kê",
    "Triết học Mác - Lênin", "Kinh tế chính trị", "Pháp luật đại cương",
    "Tiếng Anh học thuật 1", "Tiếng Anh học thuật 2", "Tin học cơ sở",
    "Tâm lý học đại cương", "Phương pháp nghiên cứu khoa học",
]

DEPT_PREFIXES: list[tuple[str, str, list[str]]] = [
    ("CNTT", "Công nghệ thông tin", [
        "Nhập môn lập trình", "Cấu trúc dữ liệu", "Lý thuyết đồ thị", "Cơ sở dữ liệu",
        "Hệ điều hành", "Mạng máy tính", "Lập trình hướng đối tượng", "Công nghệ phần mềm",
        "Trí tuệ nhân tạo", "Học máy cơ bản", "An toàn thông tin", "Phát triển ứng dụng Web",
        "Kiến trúc máy tính", "Phân tích thiết kế hệ thống", "Điện toán đám mây",
        "Xử lý ngôn ngữ tự nhiên", "Thị giác máy tính", "Kiểm thử phần mềm",
        "Lập trình thiết bị di động", "Hệ quản trị CSDL", "Khai phá dữ liệu",
        "Tối ưu hóa tổ hợp", "Lập trình mạng", "Thiết kế giao diện người dùng",
        "Nhập môn dữ liệu lớn", "DevOps căn bản", "Bảo mật ứng dụng Web", "Đồ họa máy tính",
    ]),
    ("TOAN", "Toán - Tin", [
        "Giải tích hàm", "Đại số đại cương", "Số học thuật toán", "Phương trình vi phân",
        "Toán rời rạc nâng cao", "Quy hoạch tuyến tính", "Giải tích số", "Lý thuyết độ đo",
        "Thống kê toán học", "Quá trình ngẫu nhiên", "Hình học vi phân", "Tô pô đại cương",
        "Mô hình hóa toán học", "Lý thuyết tối ưu", "Phương pháp tính", "Đại số tuyến tính nâng cao",
        "Hàm biến phức", "Phương trình đạo hàm riêng", "Lý thuyết mã hóa", "Lý thuyết trò chơi",
        "Giải tích lồi", "Toán tài chính", "Chuỗi thời gian", "Phương pháp phần tử hữu hạn",
        "Lý thuyết đồ thị đại số", "Logic toán", "Tổ hợp đếm", "Xác suất nâng cao",
    ]),
    ("VLY", "Vật lý", [
        "Cơ học đại cương", "Nhiệt học", "Điện từ học", "Quang học",
        "Vật lý nguyên tử", "Cơ học lượng tử", "Vật lý chất rắn", "Điện tử cơ bản",
        "Vật lý thống kê", "Vật lý hạt nhân", "Phương pháp toán cho vật lý", "Thực hành vật lý 1",
        "Thực hành vật lý 2", "Cơ học lý thuyết", "Quang điện tử", "Vật lý bán dẫn",
        "Vật lý laser", "Thiên văn học đại cương", "Vật lý tính toán", "Kỹ thuật đo lường",
        "Vật liệu từ", "Vật lý nano", "Âm học kỹ thuật", "Năng lượng tái tạo",
        "Cảm biến và chuyển đổi", "Vi điều khiển ứng dụng", "Xử lý tín hiệu số", "Điện động lực học",
    ]),
    ("HOA", "Hóa học", [
        "Hóa đại cương 1", "Hóa đại cương 2", "Hóa vô cơ 1", "Hóa vô cơ 2",
        "Hóa hữu cơ 1", "Hóa hữu cơ 2", "Hóa phân tích 1", "Hóa phân tích 2",
        "Hóa lý 1", "Hóa lý 2", "Hóa học lượng tử", "Các phương pháp phổ",
        "Hóa học polyme", "Hóa môi trường", "Hóa sinh đại cương", "Hóa dược cơ bản",
        "Động hóa học và xúc tác", "Điện hóa học", "Hóa keo", "Hóa học vật liệu",
        "Thực hành hóa vô cơ", "Thực hành hóa hữu cơ", "Thực hành hóa phân tích", "An toàn phòng thí nghiệm",
        "Hóa học hợp chất thiên nhiên", "Hóa tính toán", "Công nghệ hóa học", "Kiểm nghiệm chất lượng",
    ]),
    ("ANH", "Ngôn ngữ Anh", [
        "Nghe nói 1", "Nghe nói 2", "Đọc viết 1", "Đọc viết 2",
        "Ngữ âm thực hành", "Ngữ pháp nâng cao", "Dẫn luận ngôn ngữ học", "Ngữ nghĩa học",
        "Cú pháp học", "Văn hóa Anh - Mỹ", "Văn học Anh", "Lý thuyết dịch",
        "Biên dịch cơ bản", "Phiên dịch cơ bản", "Tiếng Anh thương mại", "Tiếng Anh du lịch",
        "Giao tiếp liên văn hóa", "Phương pháp giảng dạy tiếng Anh", "Kiểm tra đánh giá ngoại ngữ",
        "Ngôn ngữ học đối chiếu", "Phân tích diễn ngôn", "Từ vựng học tiếng Anh",
        "Viết luận học thuật", "Thuyết trình tiếng Anh", "Tiếng Anh truyền thông",
        "Ứng dụng CNTT trong dạy ngoại ngữ", "Biên dịch nâng cao", "Ngữ dụng học",
    ]),
]


@dataclass
class GeneratedDataset:
    dataset_id: str
    name: str
    seed: int | None
    registrations: list[tuple[str, str, str, str]]  # (mssv, ho_ten, ma_mon, ten_mon)
    rooms: list[tuple[str, int, str]]               # (ma_phong, suc_chua, toa_nha)


def _fake_student_name(rng: random.Random, index: int) -> str:
    """Sinh họ tên giả tiếng Việt có tính lặp lại theo seed."""
    ho = HO_LIST[(index + rng.randint(0, len(HO_LIST) - 1)) % len(HO_LIST)]
    dem = DEM_LIST[rng.randint(0, len(DEM_LIST) - 1)]
    ten = TEN_LIST[rng.randint(0, len(TEN_LIST) - 1)]
    return f"{ho} {dem} {ten}"


def _build_subject_catalog(total_subjects: int, general_count: int) -> tuple[
    list[tuple[str, str]],
    list[str],
    list[list[str]],
]:
    """Chia danh mục môn thành nhóm môn đại cương dùng chung và các khoa chuyên ngành."""
    subjects: list[tuple[str, str]] = []
    general_ids: list[str] = []
    for idx in range(general_count):
        code = f"DC{idx + 1:02d}"
        name = GENERAL_SUBJECT_NAMES[idx % len(GENERAL_SUBJECT_NAMES)]
        if idx >= len(GENERAL_SUBJECT_NAMES):
            name = f"{name} ({idx + 1})"
        subjects.append((code, name))
        general_ids.append(code)

    remaining = total_subjects - general_count
    dept_count = len(DEPT_PREFIXES)
    dept_groups: list[list[str]] = [[] for _ in range(dept_count)]
    for idx in range(remaining):
        dept_idx = idx % dept_count
        within_idx = idx // dept_count
        prefix, _, names = DEPT_PREFIXES[dept_idx]
        code = f"{prefix}{within_idx + 1:02d}"
        base_name = names[within_idx % len(names)]
        name = base_name if within_idx < len(names) else f"{base_name} {within_idx + 1}"
        subjects.append((code, name))
        dept_groups[dept_idx].append(code)

    return subjects, general_ids, dept_groups


def _order_registrations_preserving_subject_order(
    subjects: list[tuple[str, str]],
    student_records: list[tuple[str, str, list[str]]],
) -> list[tuple[str, str, str, str]]:
    """Xuất danh sách đăng ký sao cho thứ tự xuất hiện đầu tiên của mã môn khớp đúng subjects.

    Trong F01, hệ thống suy ra danh sách môn và input_order từ thứ tự xuất hiện của ma_mon
    trong sheet dang_ky. Bước sắp xếp các sinh viên mở đầu giúp cố định thứ tự môn.
    """
    subject_name = dict(subjects)
    by_subject: dict[str, int] = {}
    for student_idx, (_, _, codes) in enumerate(student_records):
        for code in codes:
            by_subject.setdefault(code, student_idx)

    missing = [code for code, _ in subjects if code not in by_subject]
    if missing:
        raise ValueError(f"Có môn chưa có sinh viên đăng ký: {missing}")

    # Đưa các sinh viên đại diện đầu tiên lên trước để mở khóa lần lượt từng môn theo đúng thứ tự,
    # đồng thời đặt môn cần mở lên đầu danh sách môn của sinh viên đó nếu chưa mở.
    anchor_rows: list[tuple[str, str, str, str]] = []
    used_pairs: set[tuple[str, str]] = set()
    for code, _ in subjects:
        student_idx = by_subject[code]
        mssv, full_name, _ = student_records[student_idx]
        if (mssv, code) not in used_pairs:
            anchor_rows.append((mssv, full_name, code, subject_name[code]))
            used_pairs.add((mssv, code))

    remaining_rows: list[tuple[str, str, str, str]] = []
    for mssv, full_name, codes in student_records:
        for code in codes:
            if (mssv, code) not in used_pairs:
                remaining_rows.append((mssv, full_name, code, subject_name[code]))
                used_pairs.add((mssv, code))

    return anchor_rows + remaining_rows


def _generate_department_dataset(
    dataset_id: str,
    name: str,
    seed: int,
    subjects: list[tuple[str, str]],
    general_ids: list[str],
    dept_groups: list[list[str]],
    num_students: int,
    dept_pick_range: tuple[int, int],
    p_general: float,
    p_cross_dept: float,
    rooms: list[tuple[str, int, str]],
) -> GeneratedDataset:
    """Sinh dữ liệu theo đúng mô hình khoa + đại cương tại mục 3 của F10_tao_bai_toan.md."""
    rng = random.Random(seed)
    all_codes = [code for code, _ in subjects]
    student_records: list[tuple[str, str, list[str]]] = []
    covered_subjects: set[str] = set()

    for idx in range(1, num_students + 1):
        mssv = f"SV{idx:04d}"
        full_name = _fake_student_name(rng, idx)
        dept_idx = (idx - 1) % len(dept_groups)
        own_dept = dept_groups[dept_idx]

        k_own = min(len(own_dept), rng.randint(dept_pick_range[0], dept_pick_range[1]))
        chosen = list(rng.sample(own_dept, k_own))

        if general_ids and rng.random() < p_general:
            chosen.append(rng.choice(general_ids))

        if len(dept_groups) > 1 and rng.random() < p_cross_dept:
            other_depts = [g for i, g in enumerate(dept_groups) if i != dept_idx and g]
            if other_depts:
                other_group = rng.choice(other_depts)
                chosen.append(rng.choice(other_group))

        # Loại trùng trên cùng một sinh viên, giữ nguyên thứ tự chọn.
        unique_chosen = list(dict.fromkeys(chosen))
        covered_subjects.update(unique_chosen)
        student_records.append((mssv, full_name, unique_chosen))

    # Bảo đảm không có môn nào bị 0 sinh viên.
    uncovered = [c for c in all_codes if c not in covered_subjects]
    for offset, code in enumerate(uncovered):
        mssv, full_name, chosen = student_records[offset % len(student_records)]
        if code not in chosen:
            chosen.append(code)

    registrations = _order_registrations_preserving_subject_order(subjects, student_records)
    return GeneratedDataset(
        dataset_id=dataset_id,
        name=name,
        seed=seed,
        registrations=registrations,
        rooms=rooms,
    )


def build_template_dataset() -> GeneratedDataset:
    """File Excel/CSV mẫu ngắn gọn tại Source/datasets/templates/ để người dùng tải về (F01)."""
    registrations = [
        ("SV0001", "Nguyễn Văn An", "CTDL", "Cấu trúc dữ liệu"),
        ("SV0001", "Nguyễn Văn An", "LTDT", "Lý thuyết đồ thị"),
        ("SV0002", "Trần Thị Bình", "CTDL", "Cấu trúc dữ liệu"),
        ("SV0002", "Trần Thị Bình", "CSDL", "Cơ sở dữ liệu"),
        ("SV0003", "Lê Hoàng Minh", "LTDT", "Lý thuyết đồ thị"),
        ("SV0003", "Lê Hoàng Minh", "CSDL", "Cơ sở dữ liệu"),
        ("SV0004", "Phạm Ngọc Hà", "GT1", "Giải tích 1"),
        ("SV0004", "Phạm Ngọc Hà", "CTDL", "Cấu trúc dữ liệu"),
        ("SV0005", "Đặng Quốc Khánh", "GT1", "Giải tích 1"),
        ("SV0005", "Đặng Quốc Khánh", "MMT", "Mạng máy tính"),
    ]
    rooms = [
        ("A2-201", 60, "A2"),
        ("A2-202", 60, "A2"),
        ("B1-101", 45, "B1"),
        ("B1-102", 45, "B1"),
    ]
    return GeneratedDataset(
        dataset_id="template",
        name="Mẫu nhập liệu ExamGraph",
        seed=None,
        registrations=registrations,
        rooms=rooms,
    )


def build_small_dataset() -> GeneratedDataset:
    """Bộ Nhỏ: 10 môn, 100 SV — dễ kiểm tra tay và minh họa từng bước."""
    general_ids = ["GT1", "XSTK"]
    dept_groups = [
        ["NMLT", "CTDL", "LTHDT"],
        ["CSDL", "MMT", "HDH"],
        ["LTDT", "DSTT"],
    ]
    rooms = [
        ("A1-101", 50, "A1"),
        ("A1-102", 50, "A1"),
        ("A1-103", 45, "A1"),
        ("A2-201", 40, "A2"),
        ("A2-202", 40, "A2"),
        ("B1-101", 35, "B1"),
    ]
    return _generate_department_dataset(
        dataset_id="small",
        name="Bộ Nhỏ",
        seed=SEED_SMALL,
        subjects=SMALL_SUBJECTS,
        general_ids=general_ids,
        dept_groups=dept_groups,
        num_students=100,
        dept_pick_range=(1, 2),
        p_general=0.12,
        p_cross_dept=0.02,
        rooms=rooms,
    )


def build_medium_dataset() -> GeneratedDataset:
    """Bộ Vừa: 40 môn, 800 SV, mật độ cạnh trong khoảng 25–35% (quy mô cấp khoa)."""
    subjects, general_ids, dept_groups = _build_subject_catalog(total_subjects=40, general_count=5)
    rooms = [
        ("A1-101", 100, "A1"),
        ("A1-102", 100, "A1"),
        ("A1-201", 80, "A1"),
        ("A1-202", 80, "A1"),
        ("A2-101", 70, "A2"),
        ("A2-102", 70, "A2"),
        ("A2-201", 60, "A2"),
        ("A2-202", 60, "A2"),
        ("B1-101", 60, "B1"),
        ("B1-102", 60, "B1"),
        ("B1-201", 50, "B1"),
        ("B1-202", 50, "B1"),
        ("B2-101", 45, "B2"),
        ("B2-102", 45, "B2"),
    ]
    return _generate_department_dataset(
        dataset_id="medium",
        name="Bộ Vừa",
        seed=SEED_MEDIUM,
        subjects=subjects,
        general_ids=general_ids,
        dept_groups=dept_groups,
        num_students=800,
        dept_pick_range=(2, 3),
        p_general=0.04,
        p_cross_dept=0.03,
        rooms=rooms,
    )


def build_large_dataset() -> GeneratedDataset:
    """Bộ Lớn: 150 môn, 3.000 SV — dùng đo hiệu năng và thử độ mượt của đồ thị."""
    subjects, general_ids, dept_groups = _build_subject_catalog(total_subjects=150, general_count=12)
    rooms: list[tuple[str, int, str]] = []
    capacities = [120, 120, 100, 100, 90, 90, 80, 80, 70, 70]
    for building in ("A1", "A2", "B1", "B2"):
        for idx, cap in enumerate(capacities, start=1):
            floor = (idx - 1) // 5 + 1
            room_no = (idx - 1) % 5 + 1
            rooms.append((f"{building}-{floor}0{room_no}", cap, building))

    return _generate_department_dataset(
        dataset_id="large",
        name="Bộ Lớn",
        seed=SEED_LARGE,
        subjects=subjects,
        general_ids=general_ids,
        dept_groups=dept_groups,
        num_students=3000,
        dept_pick_range=(2, 4),
        p_general=0.10,
        p_cross_dept=0.10,
        rooms=rooms,
    )


def build_counterexample_dataset() -> GeneratedDataset:
    """Bộ Bẫy (Crown 8 đỉnh): A1, B1, A2, B2, A3, B3, A4, B4.

    Ai và Bj có sinh viên chung khi và chỉ khi i != j.
    8 sinh viên đầu tiên đăng ký đơn môn theo đúng thứ tự A1, B1, A2, B2, A3, B3, A4, B4
    để cố định thứ tự đầu vào mà không tạo thêm cạnh thừa; 72 sinh viên tiếp theo tạo 12 cạnh
    (mỗi cặp Ai - Bj với i != j có đúng 6 sinh viên học chung).
    Kết quả bắt buộc: Welsh–Powell dùng 4 ca, DSATUR dùng 2 ca.
    """
    rng = random.Random(202604)
    interleaved_subjects: list[tuple[str, str]] = []
    for i in range(1, 5):
        interleaved_subjects.append((f"A{i}", f"Chuyên đề Khối A - Học phần {i}"))
        interleaved_subjects.append((f"B{i}", f"Chuyên đề Khối B - Học phần {i}"))
    subject_name = dict(interleaved_subjects)

    registrations: list[tuple[str, str, str, str]] = []
    student_no = 0

    # 8 sinh viên đầu tiên mở khóa đúng thứ tự xen kẽ A1, B1, A2, B2, A3, B3, A4, B4.
    for code, title in interleaved_subjects:
        student_no += 1
        mssv = f"SV{student_no:04d}"
        registrations.append((mssv, _fake_student_name(rng, student_no), code, title))

    # 12 cặp (Ai, Bj) với i != j, mỗi cặp 6 sinh viên học chung -> tổng 80 sinh viên, 12 cạnh.
    for i in range(1, 5):
        for j in range(1, 5):
            if i == j:
                continue
            code_a, code_b = f"A{i}", f"B{j}"
            for _ in range(6):
                student_no += 1
                mssv = f"SV{student_no:04d}"
                full_name = _fake_student_name(rng, student_no)
                registrations.append((mssv, full_name, code_a, subject_name[code_a]))
                registrations.append((mssv, full_name, code_b, subject_name[code_b]))

    rooms = [
        ("C1-101", 30, "C1"),
        ("C1-102", 30, "C1"),
        ("C1-201", 30, "C1"),
        ("C1-202", 30, "C1"),
        ("C2-101", 40, "C2"),
    ]
    return GeneratedDataset(
        dataset_id="counterexample",
        name="Bộ Bẫy (Crown 8 đỉnh)",
        seed=202604,
        registrations=registrations,
        rooms=rooms,
    )


def save_csv_pair(dataset: GeneratedDataset, reg_path: Path, rooms_path: Path) -> None:
    """Ghi 2 file CSV UTF-8 (dang_ky và phong) với dòng kết thúc \\n cố định."""
    reg_path.parent.mkdir(parents=True, exist_ok=True)
    with reg_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["mssv", "ho_ten", "ma_mon", "ten_mon"])
        writer.writerows(dataset.registrations)

    with rooms_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["ma_phong", "suc_chua", "toa_nha"])
        writer.writerows(dataset.rooms)


def save_deterministic_xlsx(dataset: GeneratedDataset, xlsx_path: Path) -> None:
    """Ghi file .xlsx gồm 2 sheet dang_ky và phong với nội dung nhị phân lặp lại 100%."""
    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    ws_reg = wb.active
    ws_reg.title = "dang_ky"
    ws_reg.append(["mssv", "ho_ten", "ma_mon", "ten_mon"])
    for row in dataset.registrations:
        ws_reg.append(list(row))

    ws_rooms = wb.create_sheet(title="phong")
    ws_rooms.append(["ma_phong", "suc_chua", "toa_nha"])
    for row in dataset.rooms:
        ws_rooms.append(list(row))

    bold_font = Font(bold=True)
    for cell in ws_reg[1]:
        cell.font = bold_font
    for cell in ws_rooms[1]:
        cell.font = bold_font

    ws_reg.column_dimensions["A"].width = 14
    ws_reg.column_dimensions["B"].width = 24
    ws_reg.column_dimensions["C"].width = 12
    ws_reg.column_dimensions["D"].width = 34
    ws_rooms.column_dimensions["A"].width = 14
    ws_rooms.column_dimensions["B"].width = 12
    ws_rooms.column_dimensions["C"].width = 12

    wb.properties.creator = "ExamGraph"
    wb.properties.lastModifiedBy = "ExamGraph"
    wb.properties.created = FIXED_TIMESTAMP
    wb.properties.modified = FIXED_TIMESTAMP

    raw_buf = io.BytesIO()
    wb.save(raw_buf)
    raw_buf.seek(0)

    # Đóng gói lại các entry ZIP với timestamp cố định để chạy lại không bị lệch byte.
    # openpyxl tự ghi đè dcterms:modified bằng giờ hệ thống lúc save(), nên cần chuẩn hóa lại.
    det_buf = io.BytesIO()
    with zipfile.ZipFile(raw_buf, "r") as zin, zipfile.ZipFile(det_buf, "w") as zout:
        for name in sorted(zin.namelist()):
            data = zin.read(name)
            if name == "docProps/core.xml":
                xml_text = data.decode("utf-8")
                xml_text = re.sub(
                    r"<dcterms:(created|modified)([^>]*)>[^<]*</dcterms:\1>",
                    r"<dcterms:\1\2>2026-12-01T00:00:00Z</dcterms:\1>",
                    xml_text,
                )
                data = xml_text.encode("utf-8")
            info = zipfile.ZipInfo(filename=name, date_time=FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            zout.writestr(info, data)

    xlsx_path.write_bytes(det_buf.getvalue())


def extract_graph_inputs(
    dataset: GeneratedDataset,
) -> tuple[list[tuple[str, str]], list[tuple[str, str]], dict[str, list[str]]]:
    """Rút danh sách môn (theo đúng thứ tự xuất hiện đầu tiên) và đăng ký từ dataset."""
    subjects_map: dict[str, str] = {}
    enrollments: list[tuple[str, str]] = []
    students_of: dict[str, set[str]] = {}
    for mssv, _, ma_mon, ten_mon in dataset.registrations:
        if ma_mon not in subjects_map:
            subjects_map[ma_mon] = ten_mon
        enrollments.append((mssv, ma_mon))
        students_of.setdefault(ma_mon, set()).add(mssv)
    subjects = list(subjects_map.items())
    sorted_students_of = {k: sorted(v) for k, v in students_of.items()}
    return subjects, enrollments, sorted_students_of


def verify_dataset(dataset: GeneratedDataset) -> tuple[Graph, int, int]:
    """Kiểm chứng đồ thị, kết quả tô màu và phân phòng trên bộ dữ liệu vừa sinh."""
    subjects, enrollments, students_of = extract_graph_inputs(dataset)
    graph = build_graph(subjects, enrollments)
    wp_res = welsh_powell(graph, record_steps=False)
    ds_res = dsatur(graph, record_steps=False)

    for res in (wp_res, ds_res):
        if len(res.color) != len(graph.order):
            raise RuntimeError(f"[{dataset.dataset_id}] {res.algorithm} chưa tô đủ môn.")
        for u, v, _ in graph.edge_list():
            if res.color[u] == res.color[v]:
                raise RuntimeError(f"[{dataset.dataset_id}] Xung đột màu trên cạnh ({u}, {v}).")

        active_rooms = [(r_id, cap) for r_id, cap, _ in dataset.rooms]
        slots = allocate_rooms(active_rooms, res.color, students_of, graph.order)
        total_shortage = sum(s.shortage for s in slots)
        if total_shortage > 0:
            raise RuntimeError(
                f"[{dataset.dataset_id}] {res.algorithm} bị thiếu {total_shortage} chỗ ngồi."
            )

    if dataset.dataset_id == "medium":
        density = graph.density()
        if not (0.25 <= density <= 0.35):
            raise RuntimeError(
                f"[medium] Mật độ {density:.4f} nằm ngoài khoảng yêu cầu [0.25, 0.35]."
            )

    if dataset.dataset_id == "counterexample":
        expected_order = ["A1", "B1", "A2", "B2", "A3", "B3", "A4", "B4"]
        if graph.order != expected_order:
            raise RuntimeError(f"[counterexample] Sai thứ tự đỉnh: {graph.order}")
        if wp_res.colors_used != 4 or ds_res.colors_used != 2:
            raise RuntimeError(
                f"[counterexample] Kỳ vọng WP=4, DSATUR=2 nhưng nhận WP={wp_res.colors_used}, "
                f"DSATUR={ds_res.colors_used}."
            )

    return graph, wp_res.colors_used, ds_res.colors_used


def generate_all(output_root: Path = DATASETS_DIR) -> dict[str, dict[str, float | int]]:
    """Sinh toàn bộ file mẫu + 4 bộ dữ liệu cố định và trả về bảng thống kê."""
    template = build_template_dataset()
    templates_dir = output_root / "templates"
    save_deterministic_xlsx(template, templates_dir / "mau_nhap_lieu.xlsx")
    save_csv_pair(
        template,
        templates_dir / "dang_ky_mau.csv",
        templates_dir / "phong_mau.csv",
    )
    gitkeep_tpl = templates_dir / ".gitkeep"
    if gitkeep_tpl.exists():
        gitkeep_tpl.unlink()

    datasets = [
        build_small_dataset(),
        build_medium_dataset(),
        build_large_dataset(),
        build_counterexample_dataset(),
    ]

    stats: dict[str, dict[str, float | int]] = {}
    for ds in datasets:
        target_dir = output_root / ds.dataset_id
        save_deterministic_xlsx(ds, target_dir / "dataset.xlsx")
        save_csv_pair(ds, target_dir / "dang_ky.csv", target_dir / "phong.csv")
        gitkeep = target_dir / ".gitkeep"
        if gitkeep.exists():
            gitkeep.unlink()

        graph, wp_colors, ds_colors = verify_dataset(ds)
        unique_students = len({mssv for mssv, _, _, _ in ds.registrations})
        stats[ds.dataset_id] = {
            "subjects": len(graph.order),
            "students": unique_students,
            "enrollments": len(ds.registrations),
            "edges": len(graph.edge_list()),
            "density": round(graph.density(), 4),
            "rooms": len(ds.rooms),
            "wp_colors": wp_colors,
            "dsatur_colors": ds_colors,
        }
    return stats


def main() -> None:
    stats = generate_all(DATASETS_DIR)
    header = (
        f"{'Bộ dữ liệu':<16} {'Môn':>5} {'SV':>6} {'Đăng ký':>9} "
        f"{'Cạnh':>6} {'Mật độ':>9} {'Phòng':>6} {'WP':>4} {'DSATUR':>7}"
    )
    print(header)
    print("-" * len(header))
    for ds_id, item in stats.items():
        density_pct = f"{item['density'] * 100:.2f}%"
        print(
            f"{ds_id:<16} {item['subjects']:>5} {item['students']:>6} {item['enrollments']:>9} "
            f"{item['edges']:>6} {density_pct:>9} {item['rooms']:>6} "
            f"{item['wp_colors']:>4} {item['dsatur_colors']:>7}"
        )


if __name__ == "__main__":
    main()

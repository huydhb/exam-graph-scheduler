"""Bộ kiểm chứng lịch thi và quy đổi ngày/ca dùng chung (F04, F05, F09, F11, F12).

Python thuần (chỉ dùng thư viện chuẩn datetime), không đọc file, không truy cập CSDL.
"""

from __future__ import annotations

from datetime import date, timedelta

from app.algorithms.graph_builder import Graph

WEEKDAY_NAMES = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def parse_hhmm(value: str) -> int | None:
    """Đổi chuỗi 'HH:MM' sang tổng số phút trong ngày [0, 1439]; sai định dạng trả về None."""
    parts = value.split(":")
    if len(parts) != 2 or not all(len(p) == 2 and p.isdigit() for p in parts):
        return None
    hour, minute = int(parts[0]), int(parts[1])
    if hour >= 24 or minute >= 60:
        return None
    return hour * 60 + minute


def validate_slot_times(slot_times: list[tuple[str, str]]) -> str | None:
    """Kiểm tra giờ bắt đầu < giờ kết thúc và các ca trong ngày không chồng lấn giờ."""
    if not slot_times:
        return "Phải có ít nhất 1 ca thi mỗi ngày."
    ranges: list[tuple[int, int]] = []
    for idx, (start_str, end_str) in enumerate(slot_times, start=1):
        start_m = parse_hhmm(start_str)
        end_m = parse_hhmm(end_str)
        if start_m is None or end_m is None:
            return f"Ca {idx} có định dạng giờ không hợp lệ (cần HH:MM)."
        if end_m <= start_m:
            return f"Ca {idx} phải có giờ kết thúc sau giờ bắt đầu."
        ranges.append((start_m, end_m))

    for later in range(1, len(ranges)):
        for earlier in range(later):
            a_start, a_end = ranges[earlier]
            b_start, b_end = ranges[later]
            if a_start < b_end and b_start < a_end:
                return f"Ca {earlier + 1} và Ca {later + 1} bị chồng giờ."
    return None


def exam_date_for_slot(start_date: str, days_off: list[str], slots_per_day: int, color_id: int) -> str:
    """Quy đổi color_id sang ngày thi YYYY-MM-DD, tự động nhảy qua các ngày nghỉ trong tuần."""
    if slots_per_day <= 0:
        raise ValueError("slots_per_day phải lớn hơn 0.")
    off = {d.strip().lower() for d in days_off}
    if len(off & set(WEEKDAY_NAMES)) >= 7:
        raise ValueError("Phải còn ít nhất một ngày thi trong tuần.")

    cursor = date.fromisoformat(start_date)
    remaining_days = color_id // slots_per_day
    for _ in range(4000):
        if WEEKDAY_NAMES[cursor.weekday()] not in off:
            if remaining_days == 0:
                return cursor.isoformat()
            remaining_days -= 1
        cursor += timedelta(days=1)
    raise ValueError("Không tính được ngày thi hợp lệ từ cấu hình hiện tại.")


def slot_window(
    start_date: str,
    days_off: list[str],
    slot_times: list[tuple[str, str]],
    color_id: int,
) -> tuple[str, str, str]:
    """Trả về (date_iso, start_hhmm, end_hhmm) của một color_id."""
    per_day = len(slot_times)
    exam_day = exam_date_for_slot(start_date, days_off, per_day, color_id)
    start_str, end_str = slot_times[color_id % per_day]
    return exam_day, start_str, end_str


def find_coloring_conflicts(graph: Graph, assignment: dict[str, int]) -> list[tuple[str, str, int]]:
    """Danh sách cặp môn (u, v, số SV chung) bị xếp trùng ca."""
    conflicts: list[tuple[str, str, int]] = []
    for u, v, weight in graph.edge_list():
        if u in assignment and v in assignment and assignment[u] == assignment[v]:
            conflicts.append((u, v, weight))
    return conflicts


def find_unassigned_subjects(graph: Graph, assignment: dict[str, int]) -> list[str]:
    """Các môn trong đồ thị chưa được gán ca, giữ nguyên thứ tự đầu vào."""
    return [v for v in graph.order if v not in assignment]


def find_heavy_students(
    enrollments: list[tuple[str, str]],
    assignment: dict[str, int],
    start_date: str,
    days_off: list[str],
    slots_per_day: int,
    max_exams_per_day: int,
) -> list[dict]:
    """Danh sách sinh viên thi từ max_exams_per_day môn trở lên trong cùng một ngày."""
    subjects_by_student: dict[str, list[str]] = {}
    for mssv, subject_id in enrollments:
        if subject_id in assignment:
            subjects_by_student.setdefault(mssv, []).append(subject_id)

    date_cache: dict[int, str] = {}
    heavy: list[dict] = []
    for mssv in sorted(subjects_by_student):
        by_date: dict[str, list[str]] = {}
        for subject_id in subjects_by_student[mssv]:
            cid = assignment[subject_id]
            if cid not in date_cache:
                date_cache[cid] = exam_date_for_slot(start_date, days_off, slots_per_day, cid)
            by_date.setdefault(date_cache[cid], []).append(subject_id)
        for exam_day in sorted(by_date):
            if len(by_date[exam_day]) >= max_exams_per_day:
                heavy.append({"mssv": mssv, "date": exam_day, "subject_ids": by_date[exam_day]})
    return heavy

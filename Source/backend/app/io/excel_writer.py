"""F09 – Xuất thời khóa biểu thi và danh sách sinh viên theo phòng ra file Excel (.xlsx).

Tạo file `.xlsx` gồm đúng 2 sheet theo đặc tả F09_thoi_khoa_bieu.md:
  1. `lich_thi`: Ngày thi, Ca thi, Khung giờ, Mã môn, Tên môn, Phòng thi, Số SV.
  2. `danh_sach_phong`: Ngày thi, Ca thi, Khung giờ, Phòng thi, Mã môn, Tên môn, STT, MSSV, Họ tên.

An toàn dữ liệu (file 06 mục 4):
  - Mọi ô văn bản đều đi qua `sanitize_excel_text` (thêm tiền tố `'` nếu bắt đầu bằng
    `=`, `+`, `-`, `@` hoặc ký tự điều khiển `\\t`, `\\r`, `\\n`) để Excel không chạy công thức.
  - Tên file trả về được chuẩn hóa chỉ gồm ký tự an toàn ASCII để tránh lỗi header HTTP.
"""

from __future__ import annotations

import io
import re
import sqlite3
from dataclasses import dataclass

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.algorithms.validators import slot_window
from app.io.excel_reader import sanitize_excel_text
from app.repositories import config_repo, dataset_repo
from app.services.common import DomainValidationError, resolve_run_row

XLSX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
DEFAULT_EXPORT_FILENAME = "lich-thi-examgraph.xlsx"

SHEET_SCHEDULE = "lich_thi"
SHEET_ROOM_ROSTER = "danh_sach_phong"

UNASSIGNED_ROOM_LABEL = "Chưa có phòng (thiếu chỗ)"

SCHEDULE_HEADERS = [
    "Ngày thi",
    "Ca thi",
    "Khung giờ",
    "Mã môn",
    "Tên môn",
    "Phòng thi",
    "Số SV",
]

ROSTER_HEADERS = [
    "Ngày thi",
    "Ca thi",
    "Khung giờ",
    "Phòng thi",
    "Mã môn",
    "Tên môn",
    "STT",
    "MSSV",
    "Họ tên",
]

_FONT_NAME = "Arial"
_HEADER_FONT = Font(name=_FONT_NAME, size=11, bold=True, color="1E3A8A")
_BODY_FONT = Font(name=_FONT_NAME, size=10, color="111827")
_WARNING_FONT = Font(name=_FONT_NAME, size=10, bold=True, color="991B1B")

_HEADER_FILL = PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid")
_WARNING_FILL = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")

_THIN_SIDE = Side(style="thin", color="CBD5E1")
_CELL_BORDER = Border(left=_THIN_SIDE, right=_THIN_SIDE, top=_THIN_SIDE, bottom=_THIN_SIDE)


@dataclass(frozen=True)
class ScheduleExportRow:
    """Một dòng trên sheet `lich_thi` (một môn trong một phòng thuộc một ca)."""

    date: str
    color_id: int
    start: str
    end: str
    subject_id: str
    subject_name: str
    room_id: str | None
    student_count: int


@dataclass(frozen=True)
class RoomRosterRow:
    """Một dòng sinh viên trên sheet `danh_sach_phong`."""

    date: str
    color_id: int
    start: str
    end: str
    room_id: str | None
    subject_id: str
    subject_name: str
    mssv: str
    full_name: str | None = None


@dataclass(frozen=True)
class ExportedWorkbook:
    """File `.xlsx` đã kết xuất kèm siêu dữ liệu trả về header HTTP cho frontend."""

    content: bytes
    filename: str
    media_type: str = XLSX_MEDIA_TYPE
    subject_count: int = 0
    schedule_rows: int = 0
    roster_rows: int = 0


def _safe_text(value: str | None) -> str:
    """Loại ký tự điều khiển XML bất hợp lệ và chống chèn công thức Excel."""
    if value is None:
        return ""
    cleaned = ILLEGAL_CHARACTERS_RE.sub("", str(value))
    return sanitize_excel_text(cleaned)


def _format_slot_label(color_id: int) -> str:
    return f"Ca {color_id + 1}"


def _format_time_range(start: str, end: str) -> str:
    if start and end:
        return f"{start} - {end}"
    return start or end or ""


def _safe_export_filename(dataset_id: str | None) -> str:
    """Tạo tên file `.xlsx` an toàn ASCII (tránh CRLF/ký tự đặc biệt trong Content-Disposition)."""
    if not dataset_id:
        return DEFAULT_EXPORT_FILENAME
    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", dataset_id.strip()).strip("-_")[:64]
    if not slug:
        return DEFAULT_EXPORT_FILENAME
    return f"lich-thi-{slug}.xlsx"


def _apply_sheet_formatting(ws, headers: list[str], *, min_widths: list[int]) -> None:
    """Định dạng tiêu đề, viền ô, khóa dòng đầu, bộ lọc và tự động căn độ rộng cột."""
    ws.freeze_panes = "A2"
    last_col = get_column_letter(len(headers))
    last_row = max(1, ws.max_row)
    ws.auto_filter.ref = f"A1:{last_col}{last_row}"

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = _HEADER_FONT
        cell.fill = _HEADER_FILL
        cell.border = _CELL_BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 24

    for col_idx, min_width in enumerate(min_widths, start=1):
        max_len = min_width
        for row_idx in range(1, ws.max_row + 1):
            val = ws.cell(row=row_idx, column=col_idx).value
            if val is not None:
                max_len = max(max_len, len(str(val)) + 3)
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len, 42)


def _style_data_row(ws, row_idx: int, col_count: int, *, is_warning: bool, center_cols: set[int]) -> None:
    font = _WARNING_FONT if is_warning else _BODY_FONT
    for col_idx in range(1, col_count + 1):
        cell = ws.cell(row=row_idx, column=col_idx)
        cell.font = font
        cell.border = _CELL_BORDER
        if is_warning:
            cell.fill = _WARNING_FILL
        horizontal = "center" if col_idx in center_cols else "left"
        cell.alignment = Alignment(horizontal=horizontal, vertical="center")


def build_schedule_workbook_bytes(
    schedule_rows: list[ScheduleExportRow],
    roster_rows: list[RoomRosterRow],
    *,
    filename: str = DEFAULT_EXPORT_FILENAME,
) -> ExportedWorkbook:
    """Dựng file `.xlsx` 2 sheet `lich_thi` và `danh_sach_phong` từ dữ liệu đã chuẩn bị.

    Hàm thuần (không truy cập SQLite) để dễ kiểm thử độc lập từng ca biên.
    """
    ordered_schedule = sorted(
        schedule_rows,
        key=lambda r: (r.color_id, r.room_id is None, r.room_id or "", r.subject_id),
    )
    ordered_roster = sorted(
        roster_rows,
        key=lambda r: (r.color_id, r.room_id is None, r.room_id or "", r.subject_id, r.mssv),
    )

    wb = Workbook()

    # Sheet 1: lich_thi
    ws_schedule = wb.active
    ws_schedule.title = SHEET_SCHEDULE
    ws_schedule.append(SCHEDULE_HEADERS)

    for row_idx, item in enumerate(ordered_schedule, start=2):
        room_display = (
            _safe_text(item.room_id) if item.room_id is not None else UNASSIGNED_ROOM_LABEL
        )
        ws_schedule.append(
            [
                _safe_text(item.date),
                _format_slot_label(item.color_id),
                _safe_text(_format_time_range(item.start, item.end)),
                _safe_text(item.subject_id),
                _safe_text(item.subject_name),
                room_display,
                int(item.student_count),
            ]
        )
        _style_data_row(
            ws_schedule,
            row_idx,
            len(SCHEDULE_HEADERS),
            is_warning=item.room_id is None,
            center_cols={1, 2, 3, 4, 6, 7},
        )
    _apply_sheet_formatting(ws_schedule, SCHEDULE_HEADERS, min_widths=[13, 10, 15, 12, 28, 16, 10])

    # Sheet 2: danh_sach_phong
    ws_roster = wb.create_sheet(title=SHEET_ROOM_ROSTER)
    ws_roster.append(ROSTER_HEADERS)

    group_key: tuple[int, str | None, str] | None = None
    stt = 0
    for row_idx, item in enumerate(ordered_roster, start=2):
        current_key = (item.color_id, item.room_id, item.subject_id)
        if current_key != group_key:
            group_key = current_key
            stt = 1
        else:
            stt += 1

        room_display = (
            _safe_text(item.room_id) if item.room_id is not None else UNASSIGNED_ROOM_LABEL
        )
        ws_roster.append(
            [
                _safe_text(item.date),
                _format_slot_label(item.color_id),
                _safe_text(_format_time_range(item.start, item.end)),
                room_display,
                _safe_text(item.subject_id),
                _safe_text(item.subject_name),
                stt,
                _safe_text(item.mssv),
                _safe_text(item.full_name),
            ]
        )
        _style_data_row(
            ws_roster,
            row_idx,
            len(ROSTER_HEADERS),
            is_warning=item.room_id is None,
            center_cols={1, 2, 3, 4, 5, 7, 8},
        )
    _apply_sheet_formatting(
        ws_roster, ROSTER_HEADERS, min_widths=[13, 10, 15, 16, 12, 26, 7, 14, 24]
    )

    wb.properties.creator = "ExamGraph"
    wb.properties.title = "Lịch thi ExamGraph"

    buf = io.BytesIO()
    wb.save(buf)

    distinct_subjects = {r.subject_id for r in ordered_schedule} | {r.subject_id for r in ordered_roster}
    is_safe_name = (
        bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}\.xlsx", filename))
        and ".." not in filename
    )
    safe_name = filename if is_safe_name else DEFAULT_EXPORT_FILENAME
    return ExportedWorkbook(
        content=buf.getvalue(),
        filename=safe_name,
        media_type=XLSX_MEDIA_TYPE,
        subject_count=len(distinct_subjects),
        schedule_rows=len(ordered_schedule),
        roster_rows=len(ordered_roster),
    )


def export_schedule_from_db(
    conn: sqlite3.Connection,
    *,
    dataset_id: str | None = None,
    run_id: str | None = None,
) -> ExportedWorkbook:
    """Đọc lịch thi và phân phòng hiện hành (hoặc theo dataset_id/run_id) từ SQLite rồi xuất `.xlsx`."""
    ds_id, run_row = resolve_run_row(conn, dataset_id=dataset_id, run_id=run_id)
    if run_row is None:
        raise DomainValidationError("Chưa có lịch thi hiện hành để xuất Excel.")

    rid = run_row["run_id"]
    config = config_repo.get_exam_config(conn, ds_id)
    slot_times = [(s.start, s.end) for s in config.slot_times]
    subjects_map = dict(dataset_repo.load_subjects(conn, ds_id))
    students_map = dataset_repo.load_students_map(conn, ds_id)

    alloc_rows = conn.execute(
        "SELECT allocation_id, subject_id, color_id, room_id, student_count "
        "FROM room_allocations WHERE run_id = ? "
        "ORDER BY color_id ASC, room_id IS NULL ASC, room_id ASC, subject_id ASC",
        (rid,),
    ).fetchall()

    seat_rows = conn.execute(
        "SELECT ra.color_id, ra.room_id, ra.subject_id, ss.mssv "
        "FROM student_seats AS ss "
        "JOIN room_allocations AS ra ON ra.allocation_id = ss.allocation_id "
        "WHERE ra.run_id = ? "
        "ORDER BY ra.color_id ASC, ra.room_id IS NULL ASC, ra.room_id ASC, ra.subject_id ASC, ss.mssv ASC",
        (rid,),
    ).fetchall()

    slot_cache: dict[int, tuple[str, str, str]] = {}

    def _window(color_id: int) -> tuple[str, str, str]:
        if color_id not in slot_cache:
            try:
                slot_cache[color_id] = slot_window(
                    config.start_date, config.days_off, slot_times, color_id
                )
            except ValueError as exc:
                raise DomainValidationError(str(exc)) from exc
        return slot_cache[color_id]

    schedule_rows: list[ScheduleExportRow] = []
    for row in alloc_rows:
        exam_day, start_str, end_str = _window(row["color_id"])
        sid = row["subject_id"]
        schedule_rows.append(
            ScheduleExportRow(
                date=exam_day,
                color_id=row["color_id"],
                start=start_str,
                end=end_str,
                subject_id=sid,
                subject_name=subjects_map.get(sid, sid),
                room_id=row["room_id"],
                student_count=row["student_count"],
            )
        )

    roster_rows: list[RoomRosterRow] = []
    for row in seat_rows:
        exam_day, start_str, end_str = _window(row["color_id"])
        sid = row["subject_id"]
        mssv = row["mssv"]
        roster_rows.append(
            RoomRosterRow(
                date=exam_day,
                color_id=row["color_id"],
                start=start_str,
                end=end_str,
                room_id=row["room_id"],
                subject_id=sid,
                subject_name=subjects_map.get(sid, sid),
                mssv=mssv,
                full_name=students_map.get(mssv),
            )
        )

    return build_schedule_workbook_bytes(
        schedule_rows,
        roster_rows,
        filename=_safe_export_filename(ds_id),
    )

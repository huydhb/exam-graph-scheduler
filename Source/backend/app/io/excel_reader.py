"""F01 – Đọc, kiểm tra và làm sạch dữ liệu đầu vào từ file Excel (.xlsx) hoặc CSV (.csv).

Hỗ trợ hai chế độ nạp theo đặc tả F01_nhap_du_lieu.md:
  1. Một file `.xlsx` gồm 2 sheet `dang_ky` và `phong` (hoặc kèm `rooms_file` riêng).
  2. File `.csv` UTF-8 (có hoặc không có BOM) cho `dang_ky`, kèm `rooms_file` tùy chọn.

Trả về `ParsedImport` gồm:
  - `result`: schema `ImportResult` (khớp JSON API `POST /api/datasets/import`);
  - `subjects`, `students`, `enrollments`, `rooms`: dữ liệu sạch đúng định dạng đầu vào
    của `dataset_repo.save_dataset(...)` và giữ nguyên `input_order` theo thứ tự xuất hiện.
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import re
import uuid
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from xml.etree.ElementTree import ParseError

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from app.schemas.dataset import (
    DatasetSummary,
    ImportIssue,
    ImportResult,
    PreviewRow,
    RowResult,
)

MAX_IMPORT_FILE_BYTES = 5 * 1024 * 1024  # 5 MB theo F01 và file 06
DEFAULT_PREVIEW_LIMIT = 20

SHEET_REGISTRATIONS = "dang_ky"
SHEET_ROOMS = "phong"

REQUIRED_REG_COLUMNS = ("mssv", "ma_mon")
REQUIRED_ROOM_COLUMNS = ("ma_phong", "suc_chua")

FORMULA_PREFIXES = ("=", "+", "-", "@")
CONTROL_PREFIXES = ("\t", "\r", "\n")


@dataclass
class ParsedImport:
    """Kết quả đọc và làm sạch dữ liệu đầu vào, sẵn sàng trả API hoặc lưu SQLite."""

    result: ImportResult
    subjects: list[tuple[str, str]] = field(default_factory=list)
    students: list[tuple[str, str | None]] = field(default_factory=list)
    enrollments: list[tuple[str, str]] = field(default_factory=list)
    rooms: list[tuple[str, int, str | None]] = field(default_factory=list)


def is_formula_cell(value: Any, *, allow_leading_minus: bool = False) -> bool:
    """Kiểm tra giá trị ô có bắt đầu bằng ký tự kích hoạt công thức Excel hay không."""
    if not isinstance(value, str) or value == "":
        return False
    if value[0] in CONTROL_PREFIXES:
        return True
    stripped = value.lstrip()
    if not stripped:
        return False
    # Chặn cả trường hợp có dấu cách đứng trước ký tự điều khiển (\t, \r, \n) như " \t=CMD".
    leading = value[: len(value) - len(stripped)]
    if any(ch in CONTROL_PREFIXES for ch in leading):
        return True
    prefixes = ("=", "+", "@") if allow_leading_minus else FORMULA_PREFIXES
    return stripped[0] in prefixes


def sanitize_excel_text(value: str) -> str:
    """Thêm tiền tố `'` khi chuỗi có thể bị Excel hiểu nhầm là công thức (file 06 mục 4)."""
    if is_formula_cell(value):
        return f"'{value}"
    return value


def _cell_to_text(value: Any) -> str:
    """Chuyển giá trị ô Excel/CSV sang chuỗi sạch, giữ MSSV dạng số nguyên không bị `.0`."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return str(value)
    return str(value)


def _normalize_header_name(value: Any) -> str:
    text = _cell_to_text(value).replace("\ufeff", "").strip().lower()
    return re.sub(r"\s+", "_", text)


def _normalize_subject_code(raw_code: str) -> str:
    return re.sub(r"\s+", "", raw_code).upper()


def _parse_positive_int(value: Any) -> int | None:
    """Chấp nhận số nguyên dương từ Excel (int/float tròn) hoặc chuỗi chữ số."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value > 0 else None
    if isinstance(value, float):
        if value.is_integer() and value > 0:
            return int(value)
        return None
    text = str(value).strip()
    if re.fullmatch(r"[1-9]\d*", text):
        return int(text)
    return None


def _is_empty_row(row: list[Any]) -> bool:
    return all(_cell_to_text(cell).strip() == "" for cell in row)


def _default_dataset_id() -> str:
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    return f"upload-{stamp}-{uuid.uuid4().hex[:6]}"


def _find_duplicate_headers(header: list[str]) -> list[str]:
    """Trả về danh sách tên cột tiêu đề (khác rỗng) bị lặp lại trong cùng một bảng."""
    seen: set[str] = set()
    duplicates: list[str] = []
    for col in header:
        if not col:
            continue
        if col in seen and col not in duplicates:
            duplicates.append(col)
        seen.add(col)
    return duplicates


def _read_csv_rows(
    data: bytes,
    *,
    file_kind: str,
    errors: list[ImportIssue],
) -> tuple[list[str], list[tuple[int, list[str]]]] | None:
    """Đọc CSV UTF-8 (hỗ trợ UTF-8 BOM, dấu `,` hoặc `;`) trả về (header, [(row_num, cells)])."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message="File CSV không đúng mã hóa UTF-8.",
            )
        )
        return None

    if "\x00" in text:
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message="File CSV chứa ký tự NUL không hợp lệ.",
            )
        )
        return None

    lines = [line for line in text.splitlines() if line.strip() != ""]
    if not lines:
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message="File CSV đang trống, không có dòng tiêu đề.",
            )
        )
        return None

    first_line = lines[0]
    delimiter = ";" if ("," not in first_line and ";" in first_line) else ","

    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    header: list[str] | None = None
    data_rows: list[tuple[int, list[str]]] = []
    try:
        for row_num, raw_row in enumerate(reader, start=1):
            if header is None:
                if _is_empty_row(raw_row):
                    continue
                header = [_normalize_header_name(cell) for cell in raw_row]
                continue
            if _is_empty_row(raw_row):
                continue
            data_rows.append((row_num, raw_row))
    except csv.Error:
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message="File CSV không hợp lệ hoặc có ô vượt quá giới hạn độ dài cho phép.",
            )
        )
        return None

    if header is None:
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message="File CSV đang trống, không có dòng tiêu đề.",
            )
        )
        return None
    return header, data_rows


def _read_xlsx_sheet_rows(
    wb: Any,
    sheet_name: str,
    *,
    file_kind: str,
    errors: list[ImportIssue],
) -> tuple[list[str], list[tuple[int, list[Any]]]] | None:
    matched_sheet = next(
        (name for name in wb.sheetnames if name.strip().lower() == sheet_name.lower()),
        None,
    )
    if matched_sheet is None:
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message=f"Thiếu sheet '{sheet_name}' trong file Excel.",
            )
        )
        return None

    ws = wb[matched_sheet]
    header: list[str] | None = None
    data_rows: list[tuple[int, list[Any]]] = []
    for row_num, raw_tuple in enumerate(ws.iter_rows(values_only=True), start=1):
        row = list(raw_tuple)
        if header is None:
            if _is_empty_row(row):
                continue
            header = [_normalize_header_name(cell) for cell in row]
            continue
        if _is_empty_row(row):
            continue
        data_rows.append((row_num, row))

    if header is None:
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message=f"Sheet '{sheet_name}' đang trống, không có dòng tiêu đề.",
            )
        )
        return None
    return header, data_rows


def _open_workbook(
    data: bytes,
    *,
    file_kind: str,
    errors: list[ImportIssue],
) -> Any | None:
    """Mở workbook với `data_only=False` để bắt được nguyên văn chuỗi công thức `=...`."""
    try:
        return load_workbook(io.BytesIO(data), read_only=True, data_only=False)
    except (InvalidFileException, zipfile.BadZipFile, KeyError, ParseError, ValueError, OSError):
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message="File .xlsx không hợp lệ hoặc bị hỏng, không thể đọc.",
            )
        )
        return None


def _get_cell(row: list[Any], idx: int | None) -> Any:
    if idx is None or idx >= len(row):
        return None
    return row[idx]


def _validate_registrations(
    header: list[str],
    rows: list[tuple[int, list[Any]]],
    *,
    preview_limit: int,
    errors: list[ImportIssue],
    warnings: list[ImportIssue],
) -> tuple[
    list[tuple[str, str]],
    list[tuple[str, str | None]],
    list[tuple[str, str]],
    list[PreviewRow],
]:
    duplicate_headers = _find_duplicate_headers(header)
    if duplicate_headers:
        for col in duplicate_headers:
            errors.append(
                ImportIssue(
                    file="registration",
                    row=1,
                    column=col,
                    message=f"Cột tiêu đề '{col}' bị trùng lặp trong dữ liệu đăng ký thi.",
                )
            )
        return [], [], [], []

    col_index = {name: i for i, name in enumerate(header) if name}
    missing = [col for col in REQUIRED_REG_COLUMNS if col not in col_index]
    if missing:
        for col in missing:
            errors.append(
                ImportIssue(
                    file="registration",
                    column=col,
                    message=f"Thiếu cột bắt buộc '{col}' trong dữ liệu đăng ký thi.",
                )
            )
        return [], [], [], []

    mssv_idx = col_index["mssv"]
    ho_ten_idx = col_index.get("ho_ten")
    ma_mon_idx = col_index["ma_mon"]
    ten_mon_idx = col_index.get("ten_mon")

    subjects_map: dict[str, str | None] = {}
    students_map: dict[str, str | None] = {}
    enrollments: list[tuple[str, str]] = []
    seen_pairs: set[tuple[str, str]] = set()
    preview: list[PreviewRow] = []

    duplicate_count = 0
    normalized_count = 0

    for row_num, row in rows:
        raw_mssv = _cell_to_text(_get_cell(row, mssv_idx))
        raw_ho_ten = _cell_to_text(_get_cell(row, ho_ten_idx))
        raw_ma_mon = _cell_to_text(_get_cell(row, ma_mon_idx))
        raw_ten_mon = _cell_to_text(_get_cell(row, ten_mon_idx))

        mssv = raw_mssv.strip()
        ho_ten = raw_ho_ten.strip()
        ma_mon_stripped = raw_ma_mon.strip()
        code = _normalize_subject_code(raw_ma_mon)
        ten_mon = raw_ten_mon.strip()

        formula_col: str | None = None
        for col_name, raw_val in (
            ("mssv", raw_mssv),
            ("ho_ten", raw_ho_ten),
            ("ma_mon", raw_ma_mon),
            ("ten_mon", raw_ten_mon),
        ):
            if is_formula_cell(raw_val):
                formula_col = col_name
                break

        row_result: RowResult | None = None
        if formula_col is not None:
            row_result = "formula_blocked"
            errors.append(
                ImportIssue(
                    file="registration",
                    row=row_num,
                    column=formula_col,
                    message="Ô bắt đầu bằng =, +, - hoặc @ bị chặn để tránh chèn công thức.",
                )
            )
        elif mssv == "":
            row_result = "missing_mssv"
            errors.append(
                ImportIssue(
                    file="registration",
                    row=row_num,
                    column="mssv",
                    message="Thiếu MSSV.",
                )
            )
        elif code == "":
            errors.append(
                ImportIssue(
                    file="registration",
                    row=row_num,
                    column="ma_mon",
                    message="Thiếu mã môn.",
                )
            )
        elif (mssv, code) in seen_pairs:
            row_result = "duplicate"
            duplicate_count += 1
        else:
            if code != raw_ma_mon:
                row_result = "normalized"
                normalized_count += 1
            else:
                row_result = "valid"

            seen_pairs.add((mssv, code))
            enrollments.append((mssv, code))

            # Giữ tên môn đầu tiên gặp cho mỗi mã môn (F01 mục 2), đồng thời giữ input_order.
            if code not in subjects_map:
                subjects_map[code] = ten_mon or None
            elif subjects_map[code] is None and ten_mon:
                subjects_map[code] = ten_mon

            if mssv not in students_map:
                students_map[mssv] = ho_ten or None
            elif students_map[mssv] is None and ho_ten:
                students_map[mssv] = ho_ten

        if len(preview) < preview_limit:
            preview.append(
                PreviewRow(
                    row=row_num,
                    mssv=mssv or "—",
                    ma_mon=code or ma_mon_stripped or "—",
                    ten_mon=ten_mon or None,
                    result=row_result,
                )
            )

    if normalized_count > 0:
        warnings.append(
            ImportIssue(
                file="registration",
                message=f"Đã chuẩn hóa {normalized_count} mã môn sang chữ hoa và bỏ khoảng trắng.",
            )
        )
    if duplicate_count > 0:
        warnings.append(
            ImportIssue(
                file="registration",
                message=f"Đã bỏ {duplicate_count} dòng trùng (mssv, ma_mon).",
            )
        )
    if not enrollments and not errors:
        errors.append(
            ImportIssue(
                file="registration",
                message="Không tìm thấy dòng đăng ký thi hợp lệ nào.",
            )
        )

    subjects = [(sid, sname or sid) for sid, sname in subjects_map.items()]
    students = list(students_map.items())
    return subjects, students, enrollments, preview


def _validate_rooms(
    header: list[str],
    rows: list[tuple[int, list[Any]]],
    *,
    errors: list[ImportIssue],
    warnings: list[ImportIssue],
) -> list[tuple[str, int, str | None]]:
    duplicate_headers = _find_duplicate_headers(header)
    if duplicate_headers:
        for col in duplicate_headers:
            errors.append(
                ImportIssue(
                    file="rooms",
                    row=1,
                    column=col,
                    message=f"Cột tiêu đề '{col}' bị trùng lặp trong danh sách phòng.",
                )
            )
        return []

    col_index = {name: i for i, name in enumerate(header) if name}
    missing = [col for col in REQUIRED_ROOM_COLUMNS if col not in col_index]
    if missing:
        for col in missing:
            errors.append(
                ImportIssue(
                    file="rooms",
                    column=col,
                    message=f"Thiếu cột bắt buộc '{col}' trong danh sách phòng.",
                )
            )
        return []

    ma_phong_idx = col_index["ma_phong"]
    suc_chua_idx = col_index["suc_chua"]
    toa_nha_idx = col_index.get("toa_nha")

    rooms: list[tuple[str, int, str | None]] = []
    seen_rooms: set[str] = set()
    duplicate_rooms = 0

    for row_num, row in rows:
        raw_ma_phong = _cell_to_text(_get_cell(row, ma_phong_idx))
        raw_suc_chua_obj = _get_cell(row, suc_chua_idx)
        raw_suc_chua_text = _cell_to_text(raw_suc_chua_obj)
        raw_toa_nha = _cell_to_text(_get_cell(row, toa_nha_idx))

        room_id = raw_ma_phong.strip()
        toa_nha = raw_toa_nha.strip() or None

        formula_col: str | None = None
        if is_formula_cell(raw_ma_phong):
            formula_col = "ma_phong"
        elif is_formula_cell(raw_toa_nha):
            formula_col = "toa_nha"
        elif is_formula_cell(raw_suc_chua_text, allow_leading_minus=True):
            formula_col = "suc_chua"

        if formula_col is not None:
            errors.append(
                ImportIssue(
                    file="rooms",
                    row=row_num,
                    column=formula_col,
                    message="Ô bắt đầu bằng =, +, - hoặc @ bị chặn để tránh chèn công thức.",
                )
            )
            continue

        row_has_error = False
        if room_id == "":
            errors.append(
                ImportIssue(
                    file="rooms",
                    row=row_num,
                    column="ma_phong",
                    message="Thiếu mã phòng.",
                )
            )
            row_has_error = True

        capacity = _parse_positive_int(raw_suc_chua_obj)
        if capacity is None:
            errors.append(
                ImportIssue(
                    file="rooms",
                    row=row_num,
                    column="suc_chua",
                    message="Sức chứa phải là số nguyên dương.",
                )
            )
            row_has_error = True

        if row_has_error:
            continue

        if room_id in seen_rooms:
            duplicate_rooms += 1
            continue

        seen_rooms.add(room_id)
        assert capacity is not None
        rooms.append((room_id, capacity, toa_nha))

    if duplicate_rooms > 0:
        warnings.append(
            ImportIssue(
                file="rooms",
                message=f"Đã bỏ {duplicate_rooms} dòng trùng mã phòng.",
            )
        )
    if not rooms and not errors:
        errors.append(
            ImportIssue(
                file="rooms",
                message="Không tìm thấy dòng phòng thi hợp lệ nào.",
            )
        )
    return rooms


def _validate_extension_and_size(
    data: bytes,
    filename: str,
    *,
    file_kind: str,
    errors: list[ImportIssue],
) -> str | None:
    ext = Path(filename).suffix.lower()
    if ext not in {".xlsx", ".csv"}:
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message=f"Định dạng file '{ext or filename}' không được hỗ trợ. Chỉ nhận .xlsx hoặc .csv.",
            )
        )
        return None
    if len(data) > MAX_IMPORT_FILE_BYTES:
        errors.append(
            ImportIssue(
                file=file_kind,  # type: ignore[arg-type]
                message="Dung lượng file vượt quá giới hạn tối đa 5 MB.",
            )
        )
        return None
    return ext


def parse_import_bytes(
    file_bytes: bytes,
    filename: str,
    *,
    rooms_bytes: bytes | None = None,
    rooms_filename: str | None = None,
    dataset_id: str | None = None,
    preview_limit: int = DEFAULT_PREVIEW_LIMIT,
) -> ParsedImport:
    """Đọc và kiểm chứng dữ liệu tải lên dạng bytes (phù hợp với FastAPI `UploadFile`)."""
    ds_id = dataset_id or _default_dataset_id()
    errors: list[ImportIssue] = []
    warnings: list[ImportIssue] = []

    subjects: list[tuple[str, str]] = []
    students: list[tuple[str, str | None]] = []
    enrollments: list[tuple[str, str]] = []
    rooms: list[tuple[str, int, str | None]] = []
    preview: list[PreviewRow] = []

    main_ext = _validate_extension_and_size(
        file_bytes, filename, file_kind="registration", errors=errors
    )

    rooms_ext: str | None = None
    if rooms_bytes is not None:
        rooms_ext = _validate_extension_and_size(
            rooms_bytes,
            rooms_filename or "phong.csv",
            file_kind="rooms",
            errors=errors,
        )

    reg_table: tuple[list[str], list[tuple[int, list[Any]]]] | None = None
    room_table: tuple[list[str], list[tuple[int, list[Any]]]] | None = None

    if main_ext == ".xlsx":
        wb = _open_workbook(file_bytes, file_kind="registration", errors=errors)
        if wb is not None:
            try:
                reg_table = _read_xlsx_sheet_rows(
                    wb, SHEET_REGISTRATIONS, file_kind="registration", errors=errors
                )
                if rooms_bytes is None:
                    room_table = _read_xlsx_sheet_rows(
                        wb, SHEET_ROOMS, file_kind="rooms", errors=errors
                    )
            finally:
                wb.close()
    elif main_ext == ".csv":
        reg_table = _read_csv_rows(file_bytes, file_kind="registration", errors=errors)

    if rooms_bytes is not None and rooms_ext is not None:
        if rooms_ext == ".csv":
            room_table = _read_csv_rows(rooms_bytes, file_kind="rooms", errors=errors)
        elif rooms_ext == ".xlsx":
            wb_rooms = _open_workbook(rooms_bytes, file_kind="rooms", errors=errors)
            if wb_rooms is not None:
                try:
                    room_table = _read_xlsx_sheet_rows(
                        wb_rooms, SHEET_ROOMS, file_kind="rooms", errors=errors
                    )
                finally:
                    wb_rooms.close()

    if reg_table is not None:
        subjects, students, enrollments, preview = _validate_registrations(
            reg_table[0],
            reg_table[1],
            preview_limit=preview_limit,
            errors=errors,
            warnings=warnings,
        )

    if room_table is not None:
        rooms = _validate_rooms(
            room_table[0],
            room_table[1],
            errors=errors,
            warnings=warnings,
        )

    result = ImportResult(
        dataset_id=ds_id,
        summary=DatasetSummary(
            students=len(students),
            subjects=len(subjects),
            enrollments=len(enrollments),
            rooms=len(rooms),
        ),
        preview=preview,
        errors=errors,
        warnings=warnings,
        can_use=len(errors) == 0 and len(enrollments) > 0,
    )
    return ParsedImport(
        result=result,
        subjects=subjects,
        students=students,
        enrollments=enrollments,
        rooms=rooms,
    )


def parse_import_files(
    file_path: Path | str,
    rooms_path: Path | str | None = None,
    *,
    dataset_id: str | None = None,
    preview_limit: int = DEFAULT_PREVIEW_LIMIT,
) -> ParsedImport:
    """Đọc và kiểm chứng dữ liệu trực tiếp từ đường dẫn file trên đĩa."""
    main_p = Path(file_path)
    rooms_bytes: bytes | None = None
    rooms_name: str | None = None
    if rooms_path is not None:
        rooms_p = Path(rooms_path)
        rooms_bytes = rooms_p.read_bytes()
        rooms_name = rooms_p.name

    return parse_import_bytes(
        main_p.read_bytes(),
        main_p.name,
        rooms_bytes=rooms_bytes,
        rooms_filename=rooms_name,
        dataset_id=dataset_id,
        preview_limit=preview_limit,
    )

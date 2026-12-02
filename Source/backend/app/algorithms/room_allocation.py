"""F05 – Phân phòng theo sức chứa (First-Fit Decreasing theo môn).

Quy định đã chốt (Quân xác nhận ngày 02/12/2026):
  - một môn được chia ra nhiều phòng trong cùng ca nếu đông hơn phòng lớn nhất;
  - mỗi sinh viên chỉ ngồi một phòng;
  - mỗi phòng chỉ chứa MỘT môn trong một ca (không ghép nhiều môn chung phòng).

Python thuần, không đọc file hay CSDL. Chỉ truyền vào các phòng đang bật (active).
"""

from dataclasses import dataclass, field


@dataclass
class Allocation:
    subject_id: str
    room_id: str | None  # None: các sinh viên này chưa có chỗ vì thiếu phòng
    student_ids: list[str]

    @property
    def student_count(self) -> int:
        return len(self.student_ids)


@dataclass
class SlotAllocation:
    color_id: int
    allocations: list[Allocation] = field(default_factory=list)
    warnings: list[dict] = field(default_factory=list)  # {"color_id", "message", "shortage"}

    @property
    def shortage(self) -> int:
        """Tổng số sinh viên chưa có chỗ trong ca này."""
        return sum(a.student_count for a in self.allocations if a.room_id is None)


def allocate_slot(color_id: int, rooms: list[tuple[str, int]],
                  subjects: list[tuple[str, list[str]]]) -> SlotAllocation:
    """Phân phòng cho một ca.

    rooms: [(room_id, capacity), ...] các phòng đang bật.
    subjects: [(subject_id, [mssv, ...]), ...] các môn thi trong ca.
    Độ phức tạp O(m log m + p log p + m * p) với m môn, p phòng.
    """
    slot = SlotAllocation(color_id=color_id)
    exam_subjects = [s for s in subjects if s[1]]  # môn không có sinh viên thì không cần phòng
    _precheck(slot, rooms, exam_subjects)

    # Môn xếp theo sĩ số GIẢM dần (Decreasing); sorted ổn định nên bằng sĩ số giữ thứ tự đầu vào.
    ordered = sorted(exam_subjects, key=lambda s: -len(s[1]))
    # Phòng xếp theo sức chứa TĂNG dần: phòng đầu tiên đủ chỗ chính là phòng nhỏ nhất vừa đủ.
    free = sorted(rooms, key=lambda r: r[1])

    for subject_id, students in ordered:
        picked = _pick_rooms(free, len(students))
        slot.allocations += _seat_students(subject_id, sorted(students), picked)
    _warn_shortage(slot, color_id)
    return slot


def allocate_rooms(rooms: list[tuple[str, int]], color: dict[str, int],
                   students_of: dict[str, list[str]], order: list[str]) -> list[SlotAllocation]:
    """Phân phòng mọi ca. color là kết quả tô màu {mã môn: color_id}; order là thứ tự đầu vào."""
    slots = sorted(set(color.values()))
    result = []
    for c in slots:
        members = [(v, students_of.get(v, [])) for v in order if color.get(v) == c]
        result.append(allocate_slot(c, rooms, members))
    return result


def _precheck(slot: SlotAllocation, rooms: list[tuple[str, int]],
              subjects: list[tuple[str, list[str]]]) -> None:
    """Kiểm tra nhanh trước khi phân phòng: đủ phòng cho số môn và đủ ghế cho tổng sĩ số."""
    c = slot.color_id
    if len(subjects) > len(rooms):
        slot.warnings.append({
            "color_id": c, "shortage": None,
            "message": f"Ca {c + 1} có {len(subjects)} môn nhưng chỉ có {len(rooms)} phòng "
                       f"(mỗi phòng chỉ một môn mỗi ca).",
        })
    total = sum(len(s[1]) for s in subjects)
    seats = sum(r[1] for r in rooms)
    if total > seats:
        slot.warnings.append({
            "color_id": c, "shortage": None,
            "message": f"Ca {c + 1} có {total} sinh viên nhưng tổng sức chứa chỉ {seats} chỗ.",
        })


def _pick_rooms(free: list[tuple[str, int]], size: int) -> list[tuple[str, int]]:
    """Lấy phòng cho một môn từ danh sách phòng trống (đã sắp tăng dần) và bỏ chúng khỏi free."""
    for room in free:  # First-Fit: phòng nhỏ nhất vẫn đủ chỗ
        if room[1] >= size:
            free.remove(room)
            return [room]
    # Môn quá đông: ghép các phòng LỚN nhất còn trống cho tới khi đủ chỗ (hoặc hết phòng).
    picked, seats = [], 0
    while free and seats < size:
        room = free.pop()  # phần tử cuối là phòng lớn nhất
        picked.append(room)
        seats += room[1]
    return picked


def _seat_students(subject_id: str, students: list[str],
                   rooms: list[tuple[str, int]]) -> list[Allocation]:
    """Chia sinh viên (đã sắp theo MSSV) lần lượt vào các phòng; người thừa không có chỗ (room_id None)."""
    out, start = [], 0
    for room_id, capacity in rooms:
        chunk = students[start:start + capacity]
        if chunk:
            out.append(Allocation(subject_id, room_id, chunk))
        start += capacity
    if start < len(students):
        out.append(Allocation(subject_id, None, students[start:]))
    return out


def _warn_shortage(slot: SlotAllocation, color_id: int) -> None:
    missing = slot.shortage
    if missing == 0:
        return
    by_subject: dict[str, int] = {}
    for a in slot.allocations:
        if a.room_id is None:
            by_subject[a.subject_id] = by_subject.get(a.subject_id, 0) + a.student_count
    detail = ", ".join(f"{s} thiếu {n}" for s, n in by_subject.items())
    slot.warnings.append({
        "color_id": color_id, "shortage": missing,
        "message": f"Ca {color_id + 1} thiếu {missing} chỗ ngồi ({detail}). "
                   f"Có thể thêm phòng, tăng số ca hoặc chuyển một môn sang ca khác.",
    })

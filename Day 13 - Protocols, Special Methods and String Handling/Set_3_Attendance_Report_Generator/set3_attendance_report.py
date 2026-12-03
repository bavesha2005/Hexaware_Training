from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol, NamedTuple, Final
from time import perf_counter
from io import StringIO
from datetime import date

@dataclass
class Learner:
    learner_id: str
    name: str

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Learner):
            return NotImplemented
        return self.learner_id == other.learner_id

    def __hash__(self) -> int:
        return hash(self.learner_id)

    @staticmethod
    def is_valid_id(learner_id: str) -> bool:
        return (learner_id.startswith("L")
                and learner_id[1:].isdigit()
                and len(learner_id) == 4)

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Learner":
        learner = cls(data["learner_id"], data["name"])
        if not cls.is_valid_id(learner.learner_id):
            raise ValueError(f"Invalid learner ID: {learner.learner_id}")
        return learner


@dataclass
class Course:
    course_code: str
    course_name: str

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Course):
            return NotImplemented
        return self.course_code == other.course_code

    def __hash__(self) -> int:
        return hash(self.course_code)


@dataclass(frozen=True)
class AttendanceRecord:
    learner_id: str
    course_code: str
    attendance_date: date
    status: str


def parse_attendance_line(line: str):
    parts = [part.strip() for part in line.strip().split("|")]
    if len(parts) != 4:
        raise ValueError("Expected exactly four fields separated by |")

    learner_id, name, date_text, status = parts
    if not Learner.is_valid_id(learner_id):
        raise ValueError("Invalid learner ID")
    if not name:
        raise ValueError("Learner name cannot be empty")
    try:
        attendance_date = date.fromisoformat(date_text)
    except ValueError as exc:
        raise ValueError("Date must be in YYYY-MM-DD format") from exc
    if status not in {"P", "A"}:
        raise ValueError("Status must be P or A")

    return learner_id, name, attendance_date, status


def generate_attendance_report(records: list[tuple[str, str, date, str]]) -> str:
    title = "BATCH ATTENDANCE REPORT".center(64)
    separator = "-" * 64
    header = (
        f"{'Learner ID':<14}"
        f"{'Learner Name':<24}"
        f"{'Date':<14}"
        f"{'Status':>8}"
    )
    rows = [title, separator, header, separator]
    present_count = 0

    for learner_id, name, attendance_date, status in records:
        present_count += status == "P"
        rows.append(
            f"{learner_id:<14}{name:<24}"
            f"{attendance_date.strftime('%Y-%m-%d'):<14}{status:>8}"
        )

    total = len(records)
    percentage = (present_count / total * 100) if total else 0.0
    rows.extend([
        separator,
        f"{'Present:':>42} {present_count:>3}/{total:<3}",
        f"{'Attendance percentage:':>42} {percentage:>7.2f}%",
        separator,
    ])
    return "\\n".join(rows)


def demo_set3():
    print("\\n" + "=" * 18 + " SET 3 " + "=" * 18)

    learner1 = Learner("L101", "Asha")
    learner2 = Learner("L102", "Ravi")
    learner_duplicate = Learner("L101", "Asha Kumar")
    course1 = Course("CS101", "Python Programming")
    course_duplicate = Course("CS101", "Python")

    attendance = {
        learner1: {course1: 90.0},
        learner2: {course1: 85.0},
    }
    print("Dictionary lookup using an equal Learner key:",
          attendance[learner_duplicate])
    print("Course equality:", course1 == course_duplicate)
    print("Course dictionary lookup:", {course1: "Python"}[course_duplicate])

    raw_lines = [
        "L101|Asha|2024-03-01|P",
        "L102|Ravi|2024-03-01|A",
        "L103|Meera|2024-03-01|P",
        "BAD|Wrong ID|2024-03-01|P",
        "L104|Kiran|not-a-date|P",
        "L105|Nila|2024-03-01|X",
        "L106|Missing date fields",
    ]

    valid_records = []
    print("\\nParsing attendance lines:")
    for line in raw_lines:
        try:
            record = parse_attendance_line(line)
            valid_records.append(record)
            print("VALID  :", line)
        except ValueError as error:
            print("INVALID:", line, "->", error)

    print("\\nAttendance report:")
    print(generate_attendance_report(valid_records))

    frozen_record = AttendanceRecord(
        "L101", "CS101", date(2024, 3, 1), "P"
    )
    print("\\nFrozen attendance record:", frozen_record)
    try:
        frozen_record.status = "A"
    except Exception as error:
        print("Modification failed as expected:",
              type(error).__name__, "-", error)

    print("\\nstaticmethod validation:")
    print("L101 valid:", Learner.is_valid_id("L101"))
    print("ABC valid:", Learner.is_valid_id("ABC"))

    print("\\nclassmethod from dictionary:")
    learner_from_dict = Learner.from_dict(
        {"learner_id": "L107", "name": "Divya"}
    )
    print(learner_from_dict)

if __name__ == '__main__':
    demo_set3()

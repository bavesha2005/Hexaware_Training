from __future__ import annotations
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import total_ordering
from heapq import heappush, heappop
from itertools import count
from operator import attrgetter
from typing import Generic, TypeVar, Iterator

@dataclass
class Registration:
    learner_id: str
    learner_name: str
    course: str
    seniority: int            
    registered_at: datetime
    score: float
    completed_courses: set[str]


def create_waitlist(registrations: list[Registration]):
    heap = []
    sequence = count()
    for learner in registrations:
        heappush(
            heap,
            (-learner.seniority, learner.registered_at,
             learner.learner_id, next(sequence), learner)
        )
    return heap


def promote_learners(heap, seats: int):
    promoted = []
    while heap and len(promoted) < seats:
        promoted.append(heappop(heap)[-1])
    return promoted


def remove_duplicate_registrations(
    registrations: list[Registration]
) -> list[Registration]:
    seen = set()
    unique = []
    for registration in registrations:
        key = (registration.learner_id, registration.course.casefold())
        if key not in seen:
            seen.add(key)
            unique.append(registration)
    return unique


@total_ordering
@dataclass
class RosterEntry:
    learner_id: str
    learner_name: str
    course: str
    score: float

    def __eq__(self, other):
        if not isinstance(other, RosterEntry):
            return NotImplemented
        return (self.course, self.score, self.learner_name.casefold()) == (
            other.course, other.score, other.learner_name.casefold()
        )

    def __lt__(self, other):
        if not isinstance(other, RosterEntry):
            return NotImplemented
        return (self.course.casefold(), -self.score,
                self.learner_name.casefold()) < (
            other.course.casefold(), -other.score,
            other.learner_name.casefold()
        )


def batch_generator(learners: list[Registration], batch_size: int) -> Iterator[list[Registration]]:
    if batch_size <= 0:
        raise ValueError("batch_size must be greater than zero")

    for start in range(0, len(learners), batch_size):
        yield learners[start:start + batch_size]


def is_eligible(completed_courses: set[str],
                mandatory_courses: frozenset[str]) -> bool:
    return mandatory_courses.issubset(completed_courses)


def demo_set3():
    print("\\n" + "=" * 18 + " SET 3: COURSE WAITLIST " + "=" * 18)

    base = datetime(2026, 10, 14, 10, 0)
    registrations = [
        Registration("L101", "Asha", "Python", 3, base, 91, {"Basics", "Math"}),
        Registration("L102", "Ravi", "Python", 2, base + timedelta(minutes=2), 85, {"Basics"}),
        Registration("L103", "Meera", "Python", 4, base + timedelta(minutes=5), 94, {"Basics", "Math"}),
        Registration("L104", "Kiran", "Python", 4, base + timedelta(minutes=1), 88, {"Basics", "Math"}),
        Registration("L105", "Divya", "Python", 1, base + timedelta(minutes=3), 90, {"Basics", "Math"}),
        Registration("L101", "Asha", "Python", 3, base + timedelta(minutes=10), 91, {"Basics", "Math"}),
        Registration("L106", "Arun", "Data Science", 2, base + timedelta(minutes=7), 87, {"Basics", "Math"}),
    ]

    print("Initial registrations:", len(registrations))
    unique = remove_duplicate_registrations(registrations)
    print("After duplicate removal:", len(unique))
    print("Duplicates removed:", len(registrations) - len(unique))

    python_waitlist = [r for r in unique if r.course == "Python"]
    heap = create_waitlist(python_waitlist)
    promoted = promote_learners(heap, seats=3)

    print("\\nPromoted to Python course (seniority, then registration time):")
    for learner in promoted:
        print(learner.learner_id, learner.learner_name,
              "seniority:", learner.seniority,
              "registered:", learner.registered_at.strftime("%H:%M"))

    print("\\nFinal roster sorted by course, score descending, name:")
    roster = [
        RosterEntry(r.learner_id, r.learner_name, r.course, r.score)
        for r in unique
    ]
    sorted_roster = sorted(
        roster,
        key=lambda learner: (
            learner.course.casefold(),
            -learner.score,
            learner.learner_name.casefold()
        )
    )
    for learner in sorted_roster:
        print(f"{learner.course:<14} {learner.score:>5.1f} "
              f"{learner.learner_name:<10} {learner.learner_id}")

    print("\\nComparator-style total_ordering demonstration:")
    comparator_sorted = sorted(roster)
    for learner in comparator_sorted:
        print(learner.course, learner.score, learner.learner_name)

    print("\\nGenerator-based batches (batch size = 2):")
    for batch_number, batch in enumerate(batch_generator(unique, 2), start=1):
        print(f"Batch {batch_number}:",
              [learner.learner_name for learner in batch])

    mandatory = frozenset({"Basics", "Math"})
    print("\\nMandatory prerequisites:", mandatory)
    for learner in unique:
        eligible = is_eligible(learner.completed_courses, mandatory)
        print(learner.learner_name,
              "eligible" if eligible else "not eligible")

    completed_by_asha = {"Basics", "Math", "Python"}
    print("Missing prerequisites for Asha:",
          mandatory - completed_by_asha)
    print("Asha has all prerequisites:",
          mandatory.issubset(completed_by_asha))

if __name__ == '__main__':
    demo_set3()

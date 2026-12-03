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
class Ticket:
    ticket_no: int
    user: str
    summary: str
    priority: int                 
    created_at: datetime
    category: str
    resolved: bool = False


def remove_duplicate_tickets(tickets: list[Ticket]) -> list[Ticket]:
    
    earliest_by_key = {}

    for ticket in tickets:
        key = (ticket.user.casefold().strip(),
               ticket.summary.casefold().strip())
        if key not in earliest_by_key or ticket.created_at < earliest_by_key[key].created_at:
            earliest_by_key[key] = ticket

    return list(earliest_by_key.values())


def sort_tickets(tickets: list[Ticket]) -> list[Ticket]:
    return sorted(
        tickets,
        key=lambda ticket: (-ticket.priority,
                            ticket.created_at,
                            ticket.ticket_no)
    )


def sort_tickets_attrgetter(tickets: list[Ticket]) -> list[Ticket]:
    
    return sorted(
        tickets,
        key=lambda ticket: (-ticket.priority,
                            *attrgetter("created_at", "ticket_no")(ticket))
    )


def build_ticket_heap(tickets: list[Ticket]):
    
    heap = []
    sequence = count()  
    for ticket in tickets:
        heappush(
            heap,
            (-ticket.priority, ticket.created_at, next(sequence), ticket)
        )
    return heap


def serve_tickets(heap):
    while heap:
        _, _, _, ticket = heappop(heap)
        print(f"Serving #{ticket.ticket_no}: {ticket.summary} "
              f"(priority {ticket.priority})")


def ticket_reports(tickets: list[Ticket]):
    by_category = Counter(ticket.category for ticket in tickets)

    by_user = defaultdict(int)
    for ticket in tickets:
        by_user[ticket.user] += 1

    print("Tickets per category:", dict(by_category))
    print("Tickets per user:", dict(by_user))


class UnresolvedTicketIterator:
    def __init__(self, tickets: list[Ticket]):
        self._tickets = tickets
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self._index < len(self._tickets):
            ticket = self._tickets[self._index]
            self._index += 1
            if not ticket.resolved:
                return ticket
        raise StopIteration


def create_sample_tickets() -> list[Ticket]:
    base = datetime(2026, 10, 14, 9, 0)
    categories = ["Login", "Payment", "Network", "Hardware"]
    users = ["Asha", "Ravi", "Meera", "Kiran", "Divya", "Arun"]
    summaries = [
        "Cannot login", "Payment failed", "VPN not connecting",
        "Laptop issue", "Reset password", "Slow network",
        "Email not working", "Software installation"
    ]

    tickets = []
    for i in range(30):
        user = users[i % len(users)]
        summary = summaries[i % len(summaries)]

        if i in (12, 20, 27):
            user = "Asha"
            summary = "Cannot login"
        created = base + timedelta(minutes=i * 7)
        ticket = Ticket(
            ticket_no=1001 + i,
            user=user,
            summary=summary,
            priority=(i % 5) + 1,
            created_at=created,
            category=categories[i % len(categories)],
            resolved=(i % 4 == 0)
        )
        tickets.append(ticket)

    tickets[12].user = tickets[20].user = tickets[27].user = "Asha"
    tickets[12].summary = tickets[20].summary = tickets[27].summary = "Cannot login"
    return tickets


def demo_set1():
    print("\\n" + "=" * 18 + " SET 1: SUPPORT TICKETS " + "=" * 18)
    tickets = create_sample_tickets()
    print("Original ticket count:", len(tickets))

    unique_tickets = remove_duplicate_tickets(tickets)
    print("After duplicate removal:", len(unique_tickets))
    print("Duplicates removed:", len(tickets) - len(unique_tickets))

    print("\\nSorted tickets (priority desc, time asc, ticket no):")
    for ticket in sort_tickets(unique_tickets):
        print(f"#{ticket.ticket_no:<5} P{ticket.priority} "
              f"{ticket.created_at:%H:%M} {ticket.user:<8} "
              f"{ticket.summary}")

    print("\\nHeap service order:")
    heap = build_ticket_heap(unique_tickets)
    serve_tickets(heap)

    print("\\nTicket reports:")
    ticket_reports(unique_tickets)

    print("\\nUnresolved tickets:")
    for ticket in UnresolvedTicketIterator(unique_tickets):
        print(f"#{ticket.ticket_no}: {ticket.summary} "
              f"(resolved={ticket.resolved})")

if __name__ == '__main__':
    demo_set1()

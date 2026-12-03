from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from functools import partial, reduce
from typing import Callable, Optional
from zoneinfo import ZoneInfo

@dataclass
class Invoice:
    invoice_id: str
    customer: str
    invoice_timestamp: datetime
    amount: float

    @property
    def due_date(self) -> date:
        return self.invoice_timestamp.date() + timedelta(days=30)


def overdue_days(due: date, as_of: date) -> int:
    return max(0, (as_of - due).days)


def convert_timestamp(timestamp: datetime, target_zone: str) -> datetime:
    if timestamp.tzinfo is None:
        raise ValueError("Timestamp must be timezone-aware")
    return timestamp.astimezone(ZoneInfo(target_zone))


def next_working_day(start: date, holidays: set[date] | None = None) -> date:
    holidays = holidays or set()
    candidate = start + timedelta(days=1)
    while candidate.weekday() >= 5 or candidate in holidays:
        candidate += timedelta(days=1)
    return candidate


def find_invoice_by_id(
    invoices: list[Invoice],
    invoice_id: str,
) -> Optional[Invoice]:
    return next((invoice for invoice in invoices if invoice.invoice_id == invoice_id), None)


def list_overdue_invoices(invoices: list[Invoice], as_of: date) -> list[tuple[Invoice, int]]:
    overdue = [
        (invoice, overdue_days(invoice.due_date, as_of))
        for invoice in invoices
    ]
    overdue = [(invoice, days) for invoice, days in overdue if days > 0]
    return sorted(overdue, key=lambda item: (-item[1], -item[0].amount))


def demo_set3():
    print("\n" + "=" * 18 + " SET 3: INVOICE DATE & TIME ZONES " + "=" * 18)

    invoice_date = date(2026, 10, 1)
    due = invoice_date + timedelta(days=30)
    as_of = date(2026, 11, 10)
    print("Invoice date:", invoice_date)
    print("Due date (+30 days):", due)
    print("Overdue days:", overdue_days(due, as_of))

    utc_timestamp = datetime(2026, 10, 14, 12, 0, tzinfo=timezone.utc)
    india_timestamp = convert_timestamp(utc_timestamp, "Asia/Kolkata")
    new_york_timestamp = convert_timestamp(utc_timestamp, "America/New_York")
    print("\nTimezone conversion:")
    print("UTC:          ", utc_timestamp.isoformat())
    print("Asia/Kolkata: ", india_timestamp.isoformat())
    print("New York:     ", new_york_timestamp.isoformat())

    naive = datetime(2026, 10, 14, 12, 0)
    aware = datetime(2026, 10, 14, 12, 0, tzinfo=timezone.utc)
    print("\nNaive datetime:", naive, "| tzinfo:", naive.tzinfo)
    print("Aware datetime:", aware, "| tzinfo:", aware.tzinfo)
    print("Naive has no timezone/UTC offset; aware identifies an instant in time.")

    holidays = {date(2026, 10, 16), date(2026, 10, 19)}
    start_days = [
        date(2026, 10, 14),  # Wednesday
        date(2026, 10, 15),  # Thursday; Friday is holiday
        date(2026, 10, 16),  # Holiday
        date(2026, 10, 17),  # Saturday
        date(2026, 10, 18),  # Sunday
    ]
    print("\nNext working day boundary cases:")
    for start in start_days:
        print(start, "->", next_working_day(start, holidays))

    invoices = [
        Invoice("INV-01", "Asha", datetime(2026, 8, 1, 10, 0, tzinfo=timezone.utc), 12000),
        Invoice("INV-02", "Ravi", datetime(2026, 9, 15, 10, 0, tzinfo=timezone.utc), 25000),
        Invoice("INV-03", "Meera", datetime(2026, 10, 20, 10, 0, tzinfo=timezone.utc), 18000),
        Invoice("INV-04", "Kiran", datetime(2026, 9, 1, 10, 0, tzinfo=timezone.utc), 30000),
    ]

    print("\nOptional invoice lookup with guard clause:")
    invoice = find_invoice_by_id(invoices, "INV-02")
    if invoice is None:
        print("Invoice not found")
    else:
        print("Found:", invoice.invoice_id, invoice.customer)

    missing = find_invoice_by_id(invoices, "INV-99")
    if missing is None:
        print("INV-99 was not found; safely handled None.")

    print("\nOverdue invoices (days overdue desc, amount desc):")
    for invoice, days in list_overdue_invoices(invoices, date(2026, 11, 10)):
        print(f"{invoice.invoice_id} | {invoice.customer:<8} "
              f"Due: {invoice.due_date} | Overdue: {days:>3} days "
              f"| Amount: Rs. {invoice.amount:,.2f}")

    due_today = date(2026, 11, 10)
    print("\nBoundary check – due today, overdue days:",
          overdue_days(due_today, date(2026, 11, 10)))
    assert overdue_days(due_today, date(2026, 11, 10)) == 0

if __name__ == "__main__":
    demo_set3()

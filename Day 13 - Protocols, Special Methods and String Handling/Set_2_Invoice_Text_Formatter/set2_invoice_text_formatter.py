from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol, NamedTuple, Final
from time import perf_counter
from io import StringIO
from datetime import date

TAX_RATE: Final[float] = 0.18

@dataclass
class InvoiceLine:
    description: str
    quantity: int
    unit_price: float

    @property
    def amount(self) -> float:
        return self.quantity * self.unit_price

    def __str__(self) -> str:
        return f"{self.description}: {self.quantity} x {self.unit_price:.2f}"

    def __repr__(self) -> str:
        return (f"InvoiceLine(description={self.description!r}, "
                f"quantity={self.quantity!r}, unit_price={self.unit_price!r})")


@dataclass
class Invoice:
    invoice_number: str
    customer: str
    lines: list[InvoiceLine]

    @property
    def subtotal(self) -> float:
        return sum(line.amount for line in self.lines)

    @property
    def tax(self) -> float:
        return self.subtotal * TAX_RATE

    @property
    def total(self) -> float:
        return self.subtotal + self.tax

    def __str__(self) -> str:
        return f"Invoice {self.invoice_number} for {self.customer}: Rs. {self.total:,.2f}"

    def __repr__(self) -> str:
        return (f"Invoice(invoice_number={self.invoice_number!r}, "
                f"customer={self.customer!r}, lines={self.lines!r})")


def build_with_plus(items: list[str]) -> str:
    result = ""
    for item in items:
        result += item
    return result


def build_with_join(items: list[str]) -> str:
    return "".join(items)


def build_with_stringio(items: list[str]) -> str:
    buffer = StringIO()
    for item in items:
        buffer.write(item)
    return buffer.getvalue()


class Printable(Protocol):
    def print_text(self) -> str:
        ...


class InvoicePrintable:
    def print_text(self) -> str:
        return "Invoice printable content"


class AttendancePrintable:
    def print_text(self) -> str:
        return "Attendance report printable content"


def print_document(document: Printable) -> None:
    print(document.print_text())


def format_invoice(invoice: Invoice) -> str:
    lines = [
        f"INVOICE {invoice.invoice_number}",
        f"Customer: {invoice.customer}",
        "-" * 62,
        f"{'Description':<30}{'Qty':>6}{'Unit Price':>13}{'Amount':>13}",
        "-" * 62,
    ]
    for line in invoice.lines:
        lines.append(
            f"{line.description:<30}{line.quantity:>6}"
            f"{line.unit_price:>13,.2f}{line.amount:>13,.2f}"
        )
    lines.extend([
        "-" * 62,
        f"{'Subtotal':>49}{invoice.subtotal:>13,.2f}",
        f"{'Tax (18%)':>49}{invoice.tax:>13,.2f}",
        f"{'TOTAL':>49}{invoice.total:>13,.2f}",
        "Currency: Rs.",
    ])
    # Triple-quoted template for the final invoice heading.
    heading = f
    return heading + "\\n" + "\\n".join(lines)


def demo_set2():
    print("\\n" + "=" * 18 + " SET 2 " + "=" * 18)

    # 1,000 line items as requested.
    items = [f"Line item {i:04d}\\n" for i in range(1, 1001)]

    builders = [
        ("+= ", build_with_plus),
        ("join", build_with_join),
        ("StringIO", build_with_stringio),
    ]
    timings = []
    for label, builder in builders:
        start = perf_counter()
        result = builder(items)
        elapsed = perf_counter() - start
        timings.append((label, elapsed, len(result)))

    print("Timing results (seconds; actual values depend on machine/Python):")
    print(f"{'Method':<12}{'Time (s)':>15}{'Characters':>15}")
    for label, elapsed, size in timings:
        print(f"{label:<12}{elapsed:>15.6f}{size:>15}")

    invoice = Invoice(
        "INV-1001",
        "Asha Kumar",
        [
            InvoiceLine("Keyboard", 2, 1250.00),
            InvoiceLine("Wireless Mouse", 1, 799.00),
            InvoiceLine("USB-C Hub", 3, 1499.50),
        ],
    )
    print("\\nSample invoice output:")
    print(format_invoice(invoice))
    print("\\nstr(invoice):", str(invoice))
    print("repr(invoice):", repr(invoice))
    print("str(invoice line):", str(invoice.lines[0]))
    print("repr(invoice line):", repr(invoice.lines[0]))

    print("\\n__str__ is intended for readable, user-facing output.")
    print("__repr__ is intended for an unambiguous developer/debug representation.")

    print("\\nProtocol demonstration:")
    print_document(InvoicePrintable())
    print_document(AttendancePrintable())

    print("\\nFinal constant:")
    print("TAX_RATE =", TAX_RATE)
    print("A static type checker reports an error if TAX_RATE is reassigned, "
          "because it is annotated as Final.")
    print("Python itself does not enforce Final at runtime.")

if __name__ == '__main__':
    demo_set2()

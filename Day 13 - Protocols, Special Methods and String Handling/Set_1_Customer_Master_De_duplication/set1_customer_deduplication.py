from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol, NamedTuple, Final
from time import perf_counter
from io import StringIO
from datetime import date

def normalise_email(email: str) -> str:
    return email.strip().casefold()


class Customer:
    def __init__(self, name: str, email: str, phone: str):
        self.name = name.strip()
        self.email = normalise_email(email)
        self.phone = phone.strip()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Customer):
            return NotImplemented
        return self.email == other.email

    def __hash__(self) -> int:
        return hash(self.email)

    def __repr__(self) -> str:
        return (f"Customer(name={self.name!r}, "
                f"email={self.email!r}, phone={self.phone!r})")

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"

    @classmethod
    def from_csv_line(cls, line: str) -> "Customer":
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 3:
            raise ValueError("Customer CSV line must contain name,email,phone")
        return cls(*parts)

    @staticmethod
    def is_valid_email(email: str) -> bool:
        email = normalise_email(email)
        return "@" in email and "." in email.rsplit("@", 1)[-1]


@dataclass(frozen=True)
class CustomerData:
    name: str
    email: str
    phone: str

    def __post_init__(self):
        object.__setattr__(self, "name", self.name.strip())
        object.__setattr__(self, "email", normalise_email(self.email))
        object.__setattr__(self, "phone", self.phone.strip())


class CustomerTuple(NamedTuple):
    name: str
    email: str
    phone: str


class Notifier(Protocol):
    def send(self, recipient: str, message: str) -> None:
        ...


class EmailNotifier:
    def send(self, recipient: str, message: str) -> None:
        print(f"Email sent to {recipient}: {message}")


class SmsNotifier:
    def send(self, recipient: str, message: str) -> None:
        print(f"SMS sent to {recipient}: {message}")


def notify_customer(notifier: Notifier, recipient: str, message: str) -> None:
    notifier.send(recipient, message)


def clean_customer_details(full_name: str, phone: str):
    cleaned_name = " ".join(full_name.strip().split())
    name_parts = cleaned_name.split()
    first_name = name_parts[0] if name_parts else ""
    last_name = name_parts[-1] if len(name_parts) > 1 else ""
    digits = "".join(ch for ch in phone if ch.isdigit())
    masked_phone = "*" * max(0, len(digits) - 4) + digits[-4:]
    return cleaned_name, first_name, last_name, masked_phone


def demo_set1():
    print("\\n" + "=" * 18 + " SET 1 " + "=" * 18)

    customers = [
        Customer("Asha Kumar", " ASHA@example.com ", "9876543210"),
        Customer("Asha K.", "asha@example.com", "9000011111"),
        Customer("Ravi Das", "ravi@example.com", "9123456780"),
    ]
    unique_customers = set(customers)
    print("Customers after duplicate removal:")
    for customer in unique_customers:
        print(customer)
    print("Original count:", len(customers))
    print("Unique count:", len(unique_customers))
    print("repr example:", repr(customers[0]))

    frozen_customer = CustomerData(" Asha Kumar ", " ASHA@example.com ", "9876543210")
    tuple_customer = CustomerTuple("Asha Kumar", "asha@example.com", "9876543210")
    print("\\nFrozen dataclass:", frozen_customer)
    print("NamedTuple:", tuple_customer)
    print("Both are hashable:", hash(frozen_customer), hash(tuple_customer))

    print("\\nValue-object comparison:")
    print("Regular class: mutable; custom equality/hash required.")
    print("Frozen dataclass: immutable; equality and hash generated automatically.")
    print("NamedTuple: immutable tuple; tuple-like indexing/unpacking and hashable.")
    print("Memory: NamedTuple is generally compact; dataclass instances have more "
          "object overhead unless slots=True is used. Exact memory depends on Python.")

    original = "  Asha Kumar  "
    cleaned = original.strip()
    print("\\nString immutability:")
    print("Original:", repr(original), "id:", id(original))
    print("Cleaned: ", repr(cleaned), "id:", id(cleaned))
    print("Original remains unchanged:", repr(original))

    name, first, last, masked = clean_customer_details(
        "  Asha   Kumar  ", "+91 98765 43210"
    )
    print("Cleaned name:", name)
    print("First name:", first, "| Last name:", last)
    print("Masked phone:", masked)

    a = "customer"
    b = "customer"
    c = "".join(["cus", "tomer"])
    print("\\nString interning/id demonstration:")
    print("a == b:", a == b, "| a is b:", a is b)
    print("a == c:", a == c, "| a is c:", a is c)
    print("Use == for value comparison; do not rely on id() for string equality.")

    print("\\nProtocol demonstration:")
    notify_customer(EmailNotifier(), "asha@example.com", "Welcome!")
    notify_customer(SmsNotifier(), "9876543210", "Your account is ready.")

    parsed = Customer.from_csv_line("Meera,meera@example.com,9988776655")
    print("\\nclassmethod constructor:", parsed)
    print("staticmethod email validation:", Customer.is_valid_email("meera@example.com"))

if __name__ == '__main__':
    demo_set1()

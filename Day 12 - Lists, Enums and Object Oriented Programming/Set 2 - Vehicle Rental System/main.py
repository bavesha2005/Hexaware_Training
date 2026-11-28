from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class VehicleType(Enum):
    CAR = "Car"
    BIKE = "Bike"
    VAN = "Van"


class Vehicle(ABC):
    def __init__(self, registration_number: str, mileage: float) -> None:
        self.registration_number = registration_number
        self.mileage = mileage

    @property
    def registration_number(self) -> str:
        return self.__registration_number

    @registration_number.setter
    def registration_number(self, value: str) -> None:
        cleaned: str = value.strip().upper()
        if not cleaned:
            raise ValueError("Registration number cannot be empty.")
        self.__registration_number = cleaned

    @property
    def mileage(self) -> float:
        return self.__mileage

    @mileage.setter
    def mileage(self, value: float) -> None:
        if value < 0:
            raise ValueError("Mileage cannot be negative.")
        self.__mileage = float(value)

    @property
    @abstractmethod
    def vehicle_type(self) -> VehicleType:
        pass

    @abstractmethod
    def daily_rate(self) -> float:
        pass

    @abstractmethod
    def late_fee(self, days: int) -> float:
        pass


class Car(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.CAR

    def daily_rate(self) -> float:
        return 2500.0

    def late_fee(self, days: int) -> float:
        if days < 0:
            raise ValueError("Late days cannot be negative.")
        return days * 500.0


class Bike(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.BIKE

    def daily_rate(self) -> float:
        return 800.0

    def late_fee(self, days: int) -> float:
        if days < 0:
            raise ValueError("Late days cannot be negative.")
        return days * 150.0


class Van(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.VAN

    def daily_rate(self) -> float:
        return 3500.0

    def late_fee(self, days: int) -> float:
        if days < 0:
            raise ValueError("Late days cannot be negative.")
        return days * 750.0


@dataclass
class Customer:
    customer_id: str
    name: str

    def __post_init__(self) -> None:
        if not self.customer_id.strip() or not self.name.strip():
            raise ValueError("Customer ID and name are required.")


@dataclass
class Rental:
    rental_id: str
    vehicle: Vehicle
    customer: Customer
    days: int
    late_days: int = 0

    def __post_init__(self) -> None:
        if self.days <= 0:
            raise ValueError("Rental days must be at least one.")
        if self.late_days < 0:
            raise ValueError("Late days cannot be negative.")

    def rental_amount(self) -> float:
        return self.vehicle.daily_rate() * self.days + self.vehicle.late_fee(self.late_days)


class BillingService:
    def create_bill(self, rental: Rental) -> dict[str, float]:
        base: float = rental.vehicle.daily_rate() * rental.days
        late: float = rental.vehicle.late_fee(rental.late_days)
        return {"base": base, "late_fee": late, "total": base + late}


class RentalReport:
    def print_report(self, rentals: list[Rental]) -> None:
        total_revenue: float = 0.0
        print("CURRENT RENTALS")
        print(f"{'RENTAL':<10}{'CUSTOMER':<14}{'VEHICLE':<10}{'REGISTRATION':<16}"
              f"{'DAYS':>6}{'LATE':>6}{'AMOUNT (₹)':>14}")
        print("-" * 76)
        for rental in rentals:
            amount: float = rental.rental_amount()
            total_revenue += amount
            print(f"{rental.rental_id:<10}{rental.customer.name:<14}"
                  f"{rental.vehicle.vehicle_type.value:<10}"
                  f"{rental.vehicle.registration_number:<16}{rental.days:>6}"
                  f"{rental.late_days:>6}{amount:>14.2f}")
        print("-" * 76)
        print(f"{'TOTAL REVENUE':>62}: ₹{total_revenue:.2f}")


def main() -> None:
    customers: list[Customer] = [
        Customer("C001", "Ananya"),
        Customer("C002", "Bharat"),
        Customer("C003", "Charan"),
    ]
    rentals: list[Rental] = [
        Rental("R001", Car("TN01AB1234", 18000), customers[0], 3, 1),
        Rental("R002", Bike("TN39CD5678", 9000), customers[1], 2, 0),
        Rental("R003", Van("TN45EF9012", 42000), customers[2], 4, 2),
    ]

    BillingService().create_bill(rentals[0])
    RentalReport().print_report(rentals)


if __name__ == "__main__":
    main()

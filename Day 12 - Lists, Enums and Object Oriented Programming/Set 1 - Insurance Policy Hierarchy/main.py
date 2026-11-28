from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum


class PolicyStatus(Enum):
    DRAFT = "Draft"
    ACTIVE = "Active"
    LAPSED = "Lapsed"
    CANCELLED = "Cancelled"


class Policy(ABC):
    def __init__(self, policy_number: str, holder: str, status: PolicyStatus) -> None:
        self.policy_number = policy_number
        self.holder = holder
        self.status = status

    @property
    def policy_number(self) -> str:
        return self.__policy_number

    @policy_number.setter
    def policy_number(self, value: str) -> None:
        cleaned: str = value.strip()
        if not cleaned or len(cleaned) < 4:
            raise ValueError("Policy number must contain at least four non-space characters.")
        self.__policy_number = cleaned

    @abstractmethod
    def calculate_premium(self) -> float:

class MotorPolicy(Policy):
    def __init__(self, policy_number: str, holder: str, status: PolicyStatus,
                 vehicle_value: float) -> None:
        super().__init__(policy_number, holder, status)
        if vehicle_value <= 0:
            raise ValueError("Vehicle value must be positive.")
        self.vehicle_value = vehicle_value

    def calculate_premium(self) -> float:
        return self.vehicle_value * 0.02 + 1000 if self.status is PolicyStatus.ACTIVE else 0.0

class HealthPolicy(Policy):
    def __init__(self, policy_number: str, holder: str, status: PolicyStatus,
                 sum_insured: float, members: int) -> None:
        super().__init__(policy_number, holder, status)
        if sum_insured <= 0 or members < 1:
            raise ValueError("Sum insured must be positive and members must be at least one.")
        self.sum_insured = sum_insured
        self.members = members

    def calculate_premium(self) -> float:
        return self.sum_insured * 0.015 + self.members * 500 if self.status is PolicyStatus.ACTIVE else 0.0


class TravelPolicy(Policy):
    def __init__(self, policy_number: str, holder: str, status: PolicyStatus,
                 trip_days: int, travellers: int) -> None:
        super().__init__(policy_number, holder, status)
        if trip_days <= 0 or travellers <= 0:
            raise ValueError("Trip days and traveller count must be positive.")
        self.trip_days = trip_days
        self.travellers = travellers

    def calculate_premium(self) -> float:
        return self.trip_days * 100 * self.travellers if self.status is PolicyStatus.ACTIVE else 0.0

class HomePolicy(Policy):
    def __init__(self, policy_number: str, holder: str, status: PolicyStatus,
                 property_value: float) -> None:
        super().__init__(policy_number, holder, status)
        if property_value <= 0:
            raise ValueError("Property value must be positive.")
        self.property_value = property_value

    def calculate_premium(self) -> float:
        return self.property_value * 0.001 + 750 if self.status is PolicyStatus.ACTIVE else 0.0


def print_collection_totals(collections: list[list[float]], regions: list[str],
                            months: list[str]) -> None:
    if not collections or any(len(row) != len(months) for row in collections):
        raise ValueError("Collection matrix must have one value per month in every region.")
    print("\nMONTHLY PREMIUM COLLECTIONS (₹)")
    print(f"{'REGION':<12}" + "".join(f"{month:>10}" for month in months) + f"{'ROW TOTAL':>13}")
    column_totals: list[float] = [0.0] * len(months)
    for region, row in zip(regions, collections):
        row_total: float = sum(row)
        print(f"{region:<12}" + "".join(f"{value:>10.2f}" for value in row) + f"{row_total:>13.2f}")
        for index, value in enumerate(row):
            column_totals[index] += value
    print(f"{'COL TOTAL':<12}" + "".join(f"{value:>10.2f}" for value in column_totals)
          + f"{sum(column_totals):>13.2f}")


def main() -> None:
    policies: list[Policy] = [
        MotorPolicy("MTR1001", "Arun", PolicyStatus.ACTIVE, 800000),
        HealthPolicy("HLT1002", "Bhavya", PolicyStatus.ACTIVE, 500000, 2),
        TravelPolicy("TRV1003", "Charan", PolicyStatus.ACTIVE, 12, 2),
        MotorPolicy("MTR1004", "Divya", PolicyStatus.LAPSED, 650000),
        HealthPolicy("HLT1005", "Eshan", PolicyStatus.DRAFT, 300000, 1),
        TravelPolicy("TRV1006", "Farah", PolicyStatus.ACTIVE, 7, 1),
        MotorPolicy("MTR1007", "Gokul", PolicyStatus.CANCELLED, 900000),
        HomePolicy("HOM1008", "Hema", PolicyStatus.ACTIVE, 6000000),
    ]

    print("INSURANCE POLICY PREMIUM REPORT")
    print(f"{'POLICY':<12}{'HOLDER':<12}{'TYPE':<16}{'STATUS':<12}{'PREMIUM (₹)':>14}")
    print("-" * 66)
    for policy in policies:
        policy_type: str = type(policy).__name__
        print(f"{policy.policy_number:<12}{policy.holder:<12}{policy_type:<16}"
              f"{policy.status.value:<12}{policy.calculate_premium():>14.2f}")

    regions: list[str] = ["North", "South", "West"]
    months: list[str] = ["Jan", "Feb", "Mar"]
    collections: list[list[float]] = [
        [12000, 15000, 14000],
        [18000, 17000, 19000],
        [11000, 13000, 16000],
    ]
    print_collection_totals(collections, regions, months)


if __name__ == "__main__":
    main()

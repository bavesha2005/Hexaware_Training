from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class VisitType(Enum):
    OUTPATIENT = "Outpatient"
    INPATIENT = "Inpatient"
    EMERGENCY = "Emergency"


@dataclass
class Patient:
    patient_id: str
    name: str

    def __post_init__(self) -> None:
        if not self.patient_id.strip() or not self.name.strip():
            raise ValueError("Patient ID and name are required.")


@dataclass
class Doctor:
    doctor_id: str
    name: str
    department: str

    def __post_init__(self) -> None:
        if not self.doctor_id.strip() or not self.name.strip() or not self.department.strip():
            raise ValueError("Doctor ID, name and department are required.")


class Visit(ABC):
    def __init__(self, visit_id: str, patient: Patient, doctor: Doctor) -> None:
        if not visit_id.strip():
            raise ValueError("Visit ID cannot be empty.")
        self.visit_id = visit_id
        self.patient = patient
        self.doctor = doctor

    @property
    def patient_id(self) -> str:
        return self.patient.patient_id

    @abstractmethod
    def calculate_bill(self) -> float:
        pass

    @property
    @abstractmethod
    def visit_type(self) -> VisitType:
        pass


class OutPatientVisit(Visit):
    def __init__(self, visit_id: str, patient: Patient, doctor: Doctor,
                 consultation_fee: float, test_charges: float) -> None:
        super().__init__(visit_id, patient, doctor)
        if consultation_fee < 0 or test_charges < 0:
            raise ValueError("Charges cannot be negative.")
        self.consultation_fee = consultation_fee
        self.test_charges = test_charges

    @property
    def visit_type(self) -> VisitType:
        return VisitType.OUTPATIENT

    def calculate_bill(self) -> float:
        return self.consultation_fee + self.test_charges


class InPatientVisit(Visit):
    def __init__(self, visit_id: str, patient: Patient, doctor: Doctor,
                 admission_fee: float, per_day_charge: float,
                 treatment_charges: float, days: int) -> None:
        super().__init__(visit_id, patient, doctor)
        if min(admission_fee, per_day_charge, treatment_charges) < 0 or days <= 0:
            raise ValueError("Charges must be non-negative and inpatient days must be positive.")
        self.admission_fee = admission_fee
        self.per_day_charge = per_day_charge
        self.treatment_charges = treatment_charges
        self.days = days

    @property
    def visit_type(self) -> VisitType:
        return VisitType.INPATIENT

    def calculate_bill(self) -> float:
        return self.admission_fee + self.per_day_charge * self.days + self.treatment_charges


class EmergencyVisit(Visit):
    def __init__(self, visit_id: str, patient: Patient, doctor: Doctor,
                 consultation_fee: float, treatment_charges: float,
                 surcharge_rate: float = 0.20) -> None:
        super().__init__(visit_id, patient, doctor)
        if consultation_fee < 0 or treatment_charges < 0 or surcharge_rate < 0:
            raise ValueError("Charges and surcharge rate cannot be negative.")
        self.consultation_fee = consultation_fee
        self.treatment_charges = treatment_charges
        self.surcharge_rate = surcharge_rate

    @property
    def visit_type(self) -> VisitType:
        return VisitType.EMERGENCY

    def calculate_bill(self) -> float:
        subtotal: float = self.consultation_fee + self.treatment_charges
        return subtotal * (1 + self.surcharge_rate)


def print_department_totals(departments: list[str], months: list[str],
                            totals: list[list[float]]) -> None:
    if len(departments) != len(totals) or any(len(row) != len(months) for row in totals):
        raise ValueError("Department totals must be a rectangular matrix matching the labels.")
    print("\nDEPARTMENT-WISE MONTHLY BILL TOTALS (₹)")
    print(f"{'DEPARTMENT':<16}" + "".join(f"{month:>12}" for month in months)
          + f"{'ROW TOTAL':>14}")
    column_totals: list[float] = [0.0] * len(months)
    for department, row in zip(departments, totals):
        print(f"{department:<16}" + "".join(f"{value:>12.2f}" for value in row)
              + f"{sum(row):>14.2f}")
        for index, value in enumerate(row):
            column_totals[index] += value
    print(f"{'MONTH TOTAL':<16}" + "".join(f"{value:>12.2f}" for value in column_totals)
          + f"{sum(column_totals):>14.2f}")


def main() -> None:
    patients: list[Patient] = [
        Patient("P1001", "Aarav"),
        Patient("P1002", "Diya"),
        Patient("P1003", "Ishaan"),
    ]
    doctors: list[Doctor] = [
        Doctor("D01", "Dr Meera", "Cardiology"),
        Doctor("D02", "Dr Kiran", "Orthopaedics"),
        Doctor("D03", "Dr Nila", "Emergency"),
    ]

    visits: list[Visit] = [
        OutPatientVisit("V001", patients[0], doctors[0], 600, 850),
        InPatientVisit("V002", patients[1], doctors[1], 1500, 2500, 4000, 3),
        EmergencyVisit("V003", patients[2], doctors[2], 1200, 5800),
        OutPatientVisit("V004", patients[1], doctors[0], 600, 400),
        EmergencyVisit("V005", patients[0], doctors[2], 1000, 3000, 0.20),
    ]

    print("HOSPITAL VISIT BILL SUMMARY")
    print(f"{'VISIT':<9}{'PATIENT ID':<13}{'PATIENT':<12}{'DOCTOR':<14}"
          f"{'TYPE':<13}{'BILL (₹)':>12}")
    print("-" * 73)
    grand_total: float = 0.0
    for visit in visits:
        amount: float = visit.calculate_bill()
        grand_total += amount
        print(f"{visit.visit_id:<9}{visit.patient_id:<13}{visit.patient.name:<12}"
              f"{visit.doctor.name:<14}{visit.visit_type.value:<13}{amount:>12.2f}")
    print("-" * 73)
    print(f"{'GRAND TOTAL':>61}: ₹{grand_total:.2f}")

    departments: list[str] = ["Cardiology", "Orthopaedics", "Emergency"]
    months: list[str] = ["Jan", "Feb", "Mar"]
    monthly_totals: list[list[float]] = [
        [25000, 28000, 31000],
        [18000, 22000, 20000],
        [12000, 16000, 19000],
    ]
    print_department_totals(departments, months, monthly_totals)


if __name__ == "__main__":
    main()

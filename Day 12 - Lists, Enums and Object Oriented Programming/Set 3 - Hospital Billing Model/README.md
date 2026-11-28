# Set 3 – Hospital Billing Model

## Files
- `main.py` – visit enum, abstract visit hierarchy, patient/doctor associations, billing and department totals.

## Run
```bash
python main.py
```

## Design and assumptions

`VisitType` contains outpatient, inpatient and emergency categories. `Visit` is abstract and defines `calculate_bill()`. `OutPatientVisit`, `InPatientVisit`, and `EmergencyVisit` implement their own billing rules. The patient identifier is exposed through a read-only property.

Illustrative billing assumptions (not supplied by the assignment):
- Outpatient: consultation fee + test charges.
- Inpatient: admission fee + per-day room charge + treatment charges.
- Emergency: consultation fee + treatment charges + 20% emergency surcharge on those charges.

`Patient` and `Doctor` are separate classes associated with a `Visit` by composition. A visit HAS-A patient and HAS-A doctor; neither patient nor doctor IS-A visit.

The visits are stored in one list and billed with one polymorphic loop. A nested list stores department-wise monthly totals; row and column totals are calculated.

## Class diagram

```text
                 <<abstract>> Visit
          - __patient_id: str (read-only)
          - patient: Patient
          - doctor: Doctor
          + calculate_bill(): float
                         ▲
              ┌──────────┼────────────┐
              │          │            │
       OutPatientVisit InPatientVisit EmergencyVisit

        Visit ───── HAS-A ─────► Patient
        Visit ───── HAS-A ─────► Doctor
```


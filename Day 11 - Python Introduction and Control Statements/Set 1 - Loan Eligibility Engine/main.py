from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Applicant:
    applicant_id: str
    name: str
    age: int
    monthly_income: float
    proposed_emi: float
    credit_score: int
    employment_type: str
    existing_loans: int


@dataclass
class Decision:
    applicant_id: str
    name: str
    eligible: bool
    status: str
    credit_band: str
    interest_rate: float | None
    loan_product: str
    reason: str


def credit_offer(score: int) -> tuple[str, float | None, str]:
    if 750 <= score <= 900:
        band: str = "Excellent"
    elif 700 <= score < 750:
        band = "Good"
    elif 650 <= score < 700:
        band = "Fair"
    else:
        band = "Poor"

    match band:
        case "Excellent":
            return band, 8.5, "Personal Plus"
        case "Good":
            return band, 10.0, "Personal Standard"
        case "Fair":
            return band, 12.0, "Secured Review"
        case _:
            return band, None, "No offer"


def evaluate_applicant(applicant: Applicant) -> Decision:
    if applicant.age < 0:
        return Decision(applicant.applicant_id, applicant.name, False, "INVALID",
                        "-", None, "-", "Negative age")
    if applicant.monthly_income <= 0:
        return Decision(applicant.applicant_id, applicant.name, False, "INVALID",
                        "-", None, "-", "Income must be greater than zero")
    if applicant.proposed_emi < 0 or applicant.existing_loans < 0:
        return Decision(applicant.applicant_id, applicant.name, False, "INVALID",
                        "-", None, "-", "EMI and loan count cannot be negative")
    if not 300 <= applicant.credit_score <= 900:
        return Decision(applicant.applicant_id, applicant.name, False, "INVALID",
                        "-", None, "-", "Credit score must be 300–900")

    age_ok: bool = 21 <= applicant.age <= 60

    income_emi_ok: bool = (
        applicant.proposed_emi == 0
        or applicant.monthly_income / applicant.proposed_emi >= 2.0
    )

    band, rate, product = credit_offer(applicant.credit_score)
    credit_ok: bool = band != "Poor"

    employment: str = applicant.employment_type.strip().lower()
    if employment == "salaried":
        employment_ok: bool = True
    elif employment == "self-employed":
        employment_ok = True
    else:
        employment_ok = False

    existing_loan_ok: bool = applicant.existing_loans <= 2
    if age_ok:
        if income_emi_ok and credit_ok:
            if employment_ok and existing_loan_ok:
                eligible: bool = True
            else:
                eligible = False
        else:
            eligible = False
    else:
        eligible = False

    reasons: list[str] = []
    if not age_ok:
        reasons.append("age outside 21–60")
    if not income_emi_ok:
        reasons.append("income/EMI ratio below 2")
    if not credit_ok:
        reasons.append("credit score below 650")
    if not employment_ok:
        reasons.append("unsupported employment type")
    if not existing_loan_ok:
        reasons.append("more than 2 existing loans")

    reason: str = "All checks passed" if eligible else "; ".join(reasons)
    return Decision(
        applicant.applicant_id, applicant.name, eligible,
        "APPROVED" if eligible else "REJECTED",
        band, rate if eligible else None, product if eligible else "No offer", reason
    )


def main() -> None:
    applicants: list[Applicant] = [
        Applicant("A01", "Asha", 28, 80000, 25000, 780, "salaried", 1),
        Applicant("A02", "Bala", 35, 60000, 20000, 720, "self-employed", 0),
        Applicant("A03", "Charan", 19, 50000, 10000, 760, "salaried", 0),
        Applicant("A04", "Divya", 42, 45000, 25000, 680, "salaried", 2),
        Applicant("A05", "Eshan", 31, 70000, 20000, 610, "salaried", 0),
        Applicant("A06", "Farah", 29, 90000, 30000, 800, "unemployed", 0),
        Applicant("A07", "Gokul", 51, 100000, 30000, 755, "salaried", 3),
        Applicant("A08", "Hema", 45, 0, 10000, 760, "salaried", 0),
        Applicant("A09", "Irfan", -2, 50000, 10000, 700, "salaried", 0),
        Applicant("A10", "Jaya", 38, 75000, 25000, 740, "salaried", 1),
    ]

    print(f"{'ID':<5} {'APPLICANT':<12} {'STATUS':<10} {'BAND':<10} {'RATE':>7}  REASON")
    print("-" * 90)

    approval_limit: int = 3
    approvals: int = 0

    for applicant in applicants:
        decision: Decision = evaluate_applicant(applicant)
        if decision.status == "INVALID":
            print(f"{decision.applicant_id:<5} {decision.name:<12} "
                  f"{decision.status:<10} {decision.credit_band:<10} {'-':>7}  {decision.reason}")
            continue

        rate_text: str = f"{decision.interest_rate:.1f}%" if decision.interest_rate is not None else "-"
        print(f"{decision.applicant_id:<5} {decision.name:<12} "
              f"{decision.status:<10} {decision.credit_band:<10} {rate_text:>7}  {decision.reason}")

        if decision.eligible:
            approvals += 1
            if approvals >= approval_limit:
                print(f"\nDaily approval limit of {approval_limit} reached. Stopping batch.")
                break
    else:
        print("\nApplicant batch completed; approval limit was not reached.")

    print(f"\nTotal approvals in this run: {approvals}")


if __name__ == "__main__":
    main()

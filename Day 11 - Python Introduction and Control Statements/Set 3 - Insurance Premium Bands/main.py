from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Applicant:
    applicant_id: str
    name: str
    age: int
    height_m: float
    weight_kg: float
    smoker: bool
    policy_term: int


@dataclass
class PremiumResult:
    applicant_id: str
    name: str
    eligible: bool
    bmi: float | None
    bmi_category: str
    bmi_loading: float
    smoker_loading: float
    base_premium: float | None
    final_premium: float | None
    reason: str


def bmi_details(height_m: float, weight_kg: float) -> tuple[float, str, float]:
    if height_m <= 0 or weight_kg <= 0:
        raise ValueError("Height and weight must be greater than zero.")

    bmi: float = weight_kg / (height_m ** 2)

    if bmi < 18.5:
        category: str = "Underweight"
        loading: float = 0.0
    else:
        if bmi < 25:
            category = "Normal"
            loading = 0.0
        else:
            if bmi < 30:
                category = "Overweight"
                loading = 0.10
            else:
                category = "Obese"
                loading = 0.20
    return bmi, category, loading


def base_premium(age: int, term: int) -> float | None:
    match age:
        case x if 18 <= x <= 30:
            match term:
                case 10:
                    return 5000.0
                case 20:
                    return 7000.0
                case 30 if age <= 50:
                    return 9000.0
                case _:
                    return None
        case x if 31 <= x <= 45:
            match term:
                case 10:
                    return 7000.0
                case 20:
                    return 9000.0
                case 30 if age <= 50:
                    return 12000.0
                case _:
                    return None
        case x if 46 <= x <= 60:
            match term:
                case 10:
                    return 10000.0
                case 20:
                    return 13000.0
                case _:
                    return None
        case x if 61 <= x <= 65:
            match term:
                case 10:
                    return 15000.0
                case _:
                    return None
        case _:
            return None


def calculate_premium(applicant: Applicant) -> PremiumResult:
    if applicant.age < 0:
        return PremiumResult(applicant.applicant_id, applicant.name, False, None,
                             "-", 0.0, 0.0, None, None, "Negative age")
    if applicant.height_m <= 0 or applicant.weight_kg <= 0:
        return PremiumResult(applicant.applicant_id, applicant.name, False, None,
                             "-", 0.0, 0.0, None, None, "Height and weight must be positive")

    bmi, category, bmi_loading = bmi_details(applicant.height_m, applicant.weight_kg)
    smoker_loading: float = 0.25 if applicant.smoker else 0.0
    base: float | None = base_premium(applicant.age, applicant.policy_term)

    age_valid: bool = 18 <= applicant.age <= 65
    term_valid: bool = applicant.policy_term in (10, 20, 30)
    long_term_valid: bool = applicant.policy_term != 30 or applicant.age <= 50
    eligible: bool = age_valid and term_valid and long_term_valid and (base is not None)

    if not eligible:
        return PremiumResult(applicant.applicant_id, applicant.name, False, bmi,
                             category, bmi_loading, smoker_loading, base, None,
                             "Age/term combination is not eligible")

    assert base is not None
    final: float = base * (1 + bmi_loading + smoker_loading)
    return PremiumResult(applicant.applicant_id, applicant.name, True, bmi,
                         category, bmi_loading, smoker_loading, base, final,
                         "Eligible")


def safe_int(raw_value: str, field_name: str) -> int:
    cleaned: str = raw_value.strip()
    if cleaned == "":
        raise ValueError(f"{field_name} cannot be empty.")
    try:
        converted: int = int(cleaned)
    except ValueError as error:
        raise ValueError(f"{field_name} must contain a whole number; received {raw_value!r}.") from error
    return converted


def demonstrate_conversion_errors() -> None:
    print("\nTYPE CONVERSION ERROR HANDLING")
    for raw in ("abc", ""):
        try:
            value: int = safe_int(raw, "age")
            print(f"Converted {raw!r} to {value}.")
        except ValueError as error:
            print(f"Input {raw!r}: ValueError – {error}")

    print("Interpreter note: int('abc') and int('') both raise ValueError;")
    print("the conversion is not performed and execution continues only if the exception is handled.")


def print_result(result: PremiumResult) -> None:
    bmi_text: str = f"{result.bmi:.2f}" if result.bmi is not None else "-"
    base_text: str = f"₹{result.base_premium:.2f}" if result.base_premium is not None else "-"
    final_text: str = f"₹{result.final_premium:.2f}" if result.final_premium is not None else "-"
    print(f"{result.applicant_id:<5} {result.name:<10} "
          f"{'YES' if result.eligible else 'NO':<5} {bmi_text:>7} "
          f"{result.bmi_category:<12} {base_text:>12} {final_text:>12}  {result.reason}")


def main() -> None:
    applicants: list[Applicant] = [
        Applicant("I01", "Anu", 25, 1.62, 55, False, 10),
        Applicant("I02", "Bharat", 34, 1.75, 82, True, 20),
        Applicant("I03", "Charu", 29, 1.60, 78, False, 30),
        Applicant("I04", "Deepak", 43, 1.70, 92, True, 20),
        Applicant("I05", "Esha", 51, 1.58, 48, False, 10),
        Applicant("I06", "Farhan", 60, 1.80, 105, True, 20),
        Applicant("I07", "Gita", 63, 1.55, 68, False, 10),
        Applicant("I08", "Hari", 38, 1.72, 70, False, 30),
    ]

    print("INSURANCE PREMIUM RESULTS – EIGHT APPLICANTS")
    print(f"{'ID':<5} {'NAME':<10} {'ELIG?':<5} {'BMI':>7} "
          f"{'CATEGORY':<12} {'BASE':>12} {'FINAL':>12}  REASON")
    print("-" * 100)

    for applicant in applicants:
        result: PremiumResult = calculate_premium(applicant)
        print_result(result)
        if not result.eligible:
            print("Batch validation stopped: an ineligible applicant was found.")
            break
    else:
        # This runs because all eight applicants in the demonstration batch are valid.
        print("\nBatch validation complete: all eight applicants are valid.")

    print("\nBREAK DEMONSTRATION WITH AN INELIGIBLE RECORD")
    validation_batch: list[Applicant] = [
        Applicant("V01", "Valid", 30, 1.70, 65, False, 10),
        Applicant("V02", "TooYoung", 17, 1.65, 60, False, 10),
        Applicant("V03", "NotReached", 35, 1.75, 75, False, 20),
    ]
    for applicant in validation_batch:
        result = calculate_premium(applicant)
        print(f"{applicant.applicant_id}: {result.name} – "
              f"{'valid' if result.eligible else 'ineligible'}")
        if not result.eligible:
            print("Ineligible applicant found; break exits the validation loop.")
            break

    demonstrate_conversion_errors()


if __name__ == "__main__":
    main()

from __future__ import annotations

import argparse


def energy_charge(units: float) -> float:
    if units < 0:
        raise ValueError("Consumption cannot be negative.")

    if units <= 100:
        charge: float = units * 1.50
    elif units <= 200:
        charge = 100 * 1.50 + (units - 100) * 2.50
    elif units <= 400:
        charge = 100 * 1.50 + 100 * 2.50 + (units - 200) * 4.00
    else:
        charge = 100 * 1.50 + 100 * 2.50 + 200 * 4.00 + (units - 400) * 6.00
    return charge


def fixed_charge(category: str) -> float:
    normalized: str = category.strip().lower()
    match normalized:
        case "domestic":
            return 50.0
        case "commercial":
            return 150.0
        case "industrial":
            return 500.0
        case _:
            raise ValueError("Category must be domestic, commercial, or industrial.")


def calculate_bill(
    units: float,
    category: str,
    late_payment: bool = False,
    online_payment: bool = False,
) -> dict[str, float]:
    if units < 0:
        raise ValueError("Consumption cannot be negative.")
    energy: float = energy_charge(units)
    fixed: float = fixed_charge(category)
    base_amount: float = energy + fixed

    adjustment: float = (
        (base_amount * 0.05) if late_payment
        else (-(base_amount * 0.02)) if online_payment
        else 0.0
    )
    total: float = base_amount + adjustment

    return {
        "units": units,
        "energy": energy,
        "fixed": fixed,
        "base": base_amount,
        "adjustment": adjustment,
        "total": total,
    }


def print_bill(units: float, category: str, late: bool, online: bool) -> None:
    bill: dict[str, float] = calculate_bill(units, category, late, online)
    print(f"\n{'ELECTRICITY BILL':^42}")
    print(f"{'Consumer category':<25}: {category.title():>14}")
    print(f"{'Consumption (units)':<25}: {bill['units']:>14.2f}")
    print(f"{'Energy charge':<25}: ₹{bill['energy']:>13.2f}")
    print(f"{'Fixed charge':<25}: ₹{bill['fixed']:>13.2f}")
    print(f"{'Base amount':<25}: ₹{bill['base']:>13.2f}")
    print(f"{'Surcharge / rebate':<25}: ₹{bill['adjustment']:>13.2f}")
    print(f"{'AMOUNT PAYABLE':<25}: ₹{bill['total']:>13.2f}")


def print_annual_statement(monthly_units: list[float], category: str) -> None:
    if len(monthly_units) != 12:
        raise ValueError("A yearly statement must contain exactly 12 readings.")

    print(f"\n12-MONTH CONSUMPTION STATEMENT – {category.upper()}")
    print(f"{'MONTH':<12}{'UNITS':>10}{'ENERGY CHARGE':>18}{'TOTAL (NO ADJUSTMENT)':>24}")
    print("-" * 64)
    for index, units in enumerate(monthly_units, start=1):
        bill: dict[str, float] = calculate_bill(units, category)
        print(f"{index:<12}{units:>10.1f}{bill['energy']:>18.2f}{bill['total']:>24.2f}")


def interactive_readings(category: str) -> None:
    print("\nEnter monthly consumption in units. Enter 'q' to finish.")
    while True:
        raw_reading: str = input("Units (or q): ").strip()
        if raw_reading.lower() == "q":
            print("Reading entry completed.")
            break
        try:
            units: float = float(raw_reading)
            if units < 0:
                print("Invalid reading: units cannot be negative.")
                continue
            print_bill(units, category, late=False, online=True)
        except ValueError as error:
            print(f"Invalid reading: {error}")


def show_boundaries() -> None:
    boundaries: list[float] = [100, 101, 200, 201, 400, 401]
    print("\nSLAB BOUNDARY TESTS (DOMESTIC, NO ADJUSTMENT)")
    print(f"{'UNITS':>8}{'ENERGY CHARGE':>18}{'TOTAL':>14}")
    for units in boundaries:
        bill: dict[str, float] = calculate_bill(units, "domestic")
        print(f"{units:>8.0f}{bill['energy']:>18.2f}{bill['total']:>14.2f}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Utility Billing Calculator")
    parser.add_argument("--interactive", action="store_true",
                        help="accept readings until q is entered")
    parser.add_argument("--category", default="domestic",
                        choices=["domestic", "commercial", "industrial"])
    args = parser.parse_args()

    monthly_units: list[float] = [85, 110, 145, 190, 205, 240,
                                  275, 310, 355, 405, 430, 480]
    print_annual_statement(monthly_units, args.category)
    print_bill(250, args.category, late=True, online=False)
    show_boundaries()

    if args.interactive:
        interactive_readings(args.category)


if __name__ == "__main__":
    main()

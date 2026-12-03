from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from functools import partial, reduce
from typing import Callable, Optional
from zoneinfo import ZoneInfo

class DiscountRule:
    
    def __init__(self, name: str, rate: float):
        if not 0 <= rate <= 1:
            raise ValueError("Discount rate must be between 0 and 1")
        self.name = name
        self.rate = rate

    def __call__(self, amount: float) -> float:
        return amount * (1 - self.rate)

    def __repr__(self):
        return f"DiscountRule({self.name!r}, rate={self.rate:.0%})"


def apply_discount_chain(amount: float, rules: list[DiscountRule]) -> float:
    return reduce(lambda current, rule: rule(current), rules, amount)


def procedural_fee_calculation(
    base_fee: float,
    early_bird: bool,
    sibling: bool,
    scholarship_rate: float,
) -> float:
    fee = base_fee
    if early_bird:
        fee = fee * 0.90
    if sibling:
        fee = fee * 0.95
    if scholarship_rate > 0:
        fee = fee * (1 - scholarship_rate)
    return fee

def functional_fee_calculation(
    base_fee: float,
    early_bird: bool,
    sibling: bool,
    scholarship_rate: float,
) -> float:
    discount_functions = [
        (lambda value: value * 0.90) if early_bird else (lambda value: value),
        (lambda value: value * 0.95) if sibling else (lambda value: value),
        (lambda value: value * (1 - scholarship_rate))
        if scholarship_rate > 0 else (lambda value: value),
    ]
    return reduce(lambda value, fn: fn(value), discount_functions, base_fee)


class Learner:
    def __init__(self, name: str, fee: float):
        self.name = name
        self.fee = fee

    def fee_with_tax(self, tax_rate: float) -> float:
        return self.fee * (1 + tax_rate)

    def display_name(self) -> str:
        return self.name.title()


def normalize_name(name: str) -> str:
    return name.strip().title()


def create_learner(name: str, fee: float) -> Learner:
    return Learner(name, fee)


def demo_set2():
    print("\n" + "=" * 18 + " SET 2: FEE AND DISCOUNT ENGINE " + "=" * 18)

    early_bird = DiscountRule("Early bird", 0.10)
    sibling = DiscountRule("Sibling", 0.05)
    scholarship = DiscountRule("Scholarship", 0.20)
    rules = [early_bird, sibling, scholarship]

    original_fee = 50000.0
    current = original_fee
    print("Discount application order:")
    for rule in rules:
        updated = rule(current)
        print(f"{rule.name}: {current:.2f} -> {updated:.2f}")
        current = updated

    chained_total = apply_discount_chain(original_fee, rules)
    print("Final fee using reduce:", round(chained_total, 2))

    print("\nProcedural vs functional calculation:")
    original = procedural_fee_calculation(50000, True, True, 0.20)
    refactored = functional_fee_calculation(50000, True, True, 0.20)
    print("Procedural:", original)
    print("Functional:", refactored)
    assert original == refactored

    learners = [
        Learner("asha", 45000),
        Learner("ravi", 38000),
        Learner("meera", 42000),
    ]
    print("\nBound method passed to map():")
    print(list(map(Learner.display_name, learners)))

    print("\nBound method passed to sorted():")
    print([learner.name for learner in sorted(learners, key=lambda item: item.fee)])

    names = ["  asha ", "ravi", "  MEERA"]
    normalized = list(map(normalize_name, names))
    print("\nFunction reference passed to map():", normalized)
    constructed = list(map(lambda name: create_learner(name, 30000), normalized))
    print("Constructor reference/callable result:",
          [(learner.name, learner.fee) for learner in constructed])

    operations = {
        "uppercase": str.upper,
        "lowercase": str.lower,
        "title": str.title,
    }
    text = "python functional programming"
    print("\nDictionary dispatch table:")
    for operation, function in operations.items():
        print(operation, "->", function(text))

    print("\nClosure late-binding problem:")
    bad_functions = []
    for rate in (0.10, 0.20, 0.30):
        bad_functions.append(lambda amount: amount * (1 - rate))
    print("Expected different results, but late-bound lambdas produce:",
          [function(100) for function in bad_functions])

    print("Fixed with default argument:")
    good_functions = []
    for rate in (0.10, 0.20, 0.30):
        good_functions.append(
            lambda amount, discount=rate: amount * (1 - discount)
        )
    print([function(100) for function in good_functions])

    assert round(early_bird(100), 2) == 90.00
    assert round(apply_discount_chain(100, rules), 2) == 68.40
    assert procedural_fee_calculation(1000, False, False, 0) == 1000
    assert functional_fee_calculation(1000, False, False, 0) == 1000
    print("All discount assertions passed.")

if __name__ == "__main__":
    demo_set2()

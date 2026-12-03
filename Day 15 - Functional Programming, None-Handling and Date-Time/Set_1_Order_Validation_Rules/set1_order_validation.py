from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from functools import partial, reduce
from typing import Callable, Optional
from zoneinfo import ZoneInfo

@dataclass
class Order:
    order_id: int
    amount: float
    pincode: str
    stock_available: bool
    coupon_expiry: date
    payment_mode: str
    tax_rate: float = 0.18

def amount_is_valid(order: Order) -> bool:
    return order.amount > 0


def pincode_is_valid(order: Order) -> bool:
    return len(order.pincode) == 6 and order.pincode.isdigit()


def stock_is_available(order: Order) -> bool:
    return order.stock_available


def coupon_is_not_expired(order: Order) -> bool:
    return order.coupon_expiry >= date.today()


ALLOWED_PAYMENT_MODES = {"UPI", "CARD", "NETBANKING"}


def payment_mode_is_allowed(order: Order) -> bool:
    return order.payment_mode in ALLOWED_PAYMENT_MODES


def and_(*rules: Callable[[Order], bool]) -> Callable[[Order], bool]:
    def combined(order: Order) -> bool:
        return all(rule(order) for rule in rules)
    return combined


def or_(*rules: Callable[[Order], bool]) -> Callable[[Order], bool]:
    def combined(order: Order) -> bool:
        return any(rule(order) for rule in rules)
    return combined


def negate(rule: Callable[[Order], bool]) -> Callable[[Order], bool]:
    return lambda order: not rule(order)


def calculate_tax(amount: float, rate: float, state: str) -> dict:
    return {
        "state": state,
        "tax": amount * rate,
        "total": amount * (1 + rate),
    }


tax_calculators = {
    "Tamil Nadu": partial(calculate_tax, rate=0.18, state="Tamil Nadu"),
    "Karnataka": partial(calculate_tax, rate=0.12, state="Karnataka"),
    "Maharashtra": partial(calculate_tax, rate=0.15, state="Maharashtra"),
}


def find_order_by_id(orders: list[Order], order_id: int) -> Order | None:
    return next((order for order in orders if order.order_id == order_id), None)


def find_order_result(orders: list[Order], order_id: int) -> tuple[bool, Order | str]:
    order = find_order_by_id(orders, order_id)
    if order is None:
        return False, f"Order {order_id} was not found"
    return True, order


def demo_set1():
    print("\n" + "=" * 18 + " SET 1: ORDER VALIDATION " + "=" * 18)

    today = date.today()
    orders = [
        Order(1001, 1500, "600001", True, today + timedelta(days=5), "UPI"),
        Order(1002, 0, "600002", True, today + timedelta(days=5), "CARD"),
        Order(1003, 2500, "560001", False, today + timedelta(days=2), "CARD"),
        Order(1004, 999, "400001", True, today - timedelta(days=1), "UPI"),
        Order(1005, 750, "600003", True, today + timedelta(days=4), "CASH"),
        Order(1006, 3200, "700001", True, today + timedelta(days=10), "CARD"),
        Order(1007, 1200, "600004", True, today + timedelta(days=1), "NETBANKING"),
        Order(1008, -50, "600005", True, today + timedelta(days=3), "UPI"),
        Order(1009, 4500, "500001", True, today + timedelta(days=7), "CARD"),
        Order(1010, 1800, "600006", True, today + timedelta(days=2), "UPI"),
    ]

    all_rules = and_(
        amount_is_valid,
        pincode_is_valid,
        stock_is_available,
        coupon_is_not_expired,
        payment_mode_is_allowed,
    )

    valid_orders = list(filter(all_rules, orders))
    print("All orders:")
    for order in orders:
        print(order.order_id, "VALID" if all_rules(order) else "INVALID")

    print("\nOrders passing all five rules:")
    for order in valid_orders:
        print(order.order_id, order.amount)

    has_stock_or_card_payment = or_(stock_is_available, payment_mode_is_allowed)
    invalid_amount_orders = list(filter(negate(amount_is_valid), orders))
    print("\nOrders with invalid amount:",
          [order.order_id for order in invalid_amount_orders])
    print("Order 1003 passes stock OR payment rule:",
          has_stock_or_card_payment(orders[2]))

    payable_values = list(map(lambda order: order.amount * (1 + order.tax_rate), valid_orders))
    total_payable = reduce(lambda total, value: total + value, payable_values, 0.0)
    highest_order_value = reduce(
        lambda highest, order: max(highest, order.amount),
        orders,
        float("-inf"),
    )
    print("\nPayable amounts for valid orders:", [round(v, 2) for v in payable_values])
    print("Total payable for valid orders:", round(total_payable, 2))
    print("Highest order value (before tax):", highest_order_value)

    print("\nState tax calculators created with functools.partial:")
    for state, calculator in tax_calculators.items():
        print(calculator(1000))

   def unsafe_get_order(orders: list[Order], order_id: int):
        for order in orders:
            if order.order_id == order_id:
                return order
        
    print("\nBefore: unsafe function may silently return None.")
    missing = unsafe_get_order(orders, 9999)
    print("Missing order result:", missing)

    print("After: explicit Optional return and guard clause.")
    found = find_order_by_id(orders, 1001)
    if found is None:
        print("Order not found")
    else:
        print("Found order:", found.order_id, found.amount)

    if (order := find_order_by_id(orders, 1006)) is not None:
        print("Walrus: found order", order.order_id, "amount", order.amount)
    else:
        print("Walrus: order not found")

    print("Result-style lookup:", find_order_result(orders, 9999))

if __name__ == "__main__":
    demo_set1()

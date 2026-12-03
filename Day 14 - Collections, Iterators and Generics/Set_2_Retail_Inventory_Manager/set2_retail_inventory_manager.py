from __future__ import annotations
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import total_ordering
from heapq import heappush, heappop
from itertools import count
from operator import attrgetter
from typing import Generic, TypeVar, Iterator

@total_ordering
@dataclass
class Product:
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int
    price: float

    def __eq__(self, other):
        if not isinstance(other, Product):
            return NotImplemented
        return self.sku == other.sku

    def __lt__(self, other):
        if not isinstance(other, Product):
            return NotImplemented
        return (self.category, self.quantity, self.name.casefold()) < (
            other.category, other.quantity, other.name.casefold()
        )

    def __repr__(self):
        return (f"Product(sku={self.sku!r}, name={self.name!r}, "
                f"category={self.category!r}, quantity={self.quantity}, "
                f"reorder_level={self.reorder_level}, price={self.price})")


class Inventory:
    def __init__(self):
        self.products: dict[str, Product] = {}

    def add(self, product: Product):
        if product.sku in self.products:
            raise ValueError(f"SKU already exists: {product.sku}")
        self.products[product.sku] = product

    def update_quantity(self, sku: str, new_quantity: int):
        if sku not in self.products:
            raise KeyError(f"Unknown SKU: {sku}")
        if new_quantity < 0:
            raise ValueError("Quantity cannot be negative")
        self.products[sku].quantity = new_quantity

    def remove(self, sku: str):
        if sku not in self.products:
            raise KeyError(f"Unknown SKU: {sku}")
        return self.products.pop(sku)

    def low_stock(self):
        return [
            product for product in self.products.values()
            if product.quantity <= product.reorder_level
        ]

    def sorted_products(self):
        return sorted(
            self.products.values(),
            key=lambda p: (p.category, -p.quantity, p.name.casefold())
        )


class ActivityLog:
    def __init__(self):
        self.activities = deque(maxlen=10)

    def add(self, movement: str):
        self.activities.append(movement)

    def show(self):
        for activity in self.activities:
            print(activity)


T = TypeVar("T")


class Repository(Generic[T]):
    def __init__(self):
        self._items: list[T] = []

    def add(self, item: T):
        self._items.append(item)

    def get_all(self) -> list[T]:
        return list(self._items)

    def find(self, predicate) -> list[T]:
        return [item for item in self._items if predicate(item)]

    def remove(self, item: T):
        self._items.remove(item)


@dataclass
class Supplier:
    supplier_id: str
    name: str
    city: str


def demo_set2():
    print("\\n" + "=" * 18 + " SET 2: INVENTORY " + "=" * 18)

    inventory = Inventory()
    sample_products = [
        Product("P101", "Wireless Mouse", "Accessories", 45, 10, 799.00),
        Product("P102", "Keyboard", "Accessories", 8, 10, 1299.00),
        Product("P103", "USB-C Hub", "Accessories", 20, 5, 1499.00),
        Product("P201", "Laptop", "Computers", 12, 3, 55000.00),
        Product("P202", "Monitor", "Computers", 4, 5, 12000.00),
        Product("P301", "Webcam", "Peripherals", 16, 5, 2499.00),
    ]

    for product in sample_products:
        inventory.add(product)

    print("Inventory stored in dict keyed by SKU:")
    print(inventory.products)

    inventory.update_quantity("P102", 18)
    print("\\nUpdated P102 quantity to 18.")

    inventory.add(Product("P302", "Headset", "Peripherals", 7, 8, 1999.00))
    print("Added P302.")

    removed = inventory.remove("P103")
    print("Removed:", removed.name)

    print("\\nLow-stock products:")
    for product in inventory.low_stock():
        print(product.sku, product.name, "- quantity:", product.quantity)

    print("\\nSorted products (category, quantity desc, name):")
    for product in inventory.sorted_products():
        print(f"{product.category:<14} {product.quantity:>4} "
              f"{product.name}")

    p_a = Product("X1", "Alpha", "Demo", 5, 2, 100)
    p_b = Product("X2", "Beta", "Demo", 10, 2, 100)
    print("\\nfunctools.total_ordering demonstration:")
    print("p_a < p_b:", p_a < p_b)
    print("p_a <= p_b:", p_a <= p_b)
    print("p_b > p_a:", p_b > p_a)

    print("\\nRecent stock movement log (maximum 10):")
    log = ActivityLog()
    for i in range(12):
        log.add(f"Movement {i + 1}: SKU P101 quantity changed")
    log.show()
    print("Number retained:", len(log.activities))

    print("\\nGeneric Repository[Product]:")
    product_repo: Repository[Product] = Repository()
    product_repo.add(Product("R101", "Tablet", "Computers", 9, 2, 22000))
    product_repo.add(Product("R102", "Stylus", "Accessories", 25, 5, 1200))
    for product in product_repo.get_all():
        print(product)

    print("\\nGeneric Repository[Supplier]:")
    supplier_repo: Repository[Supplier] = Repository()
    supplier_repo.add(Supplier("S01", "ABC Distributors", "Chennai"))
    supplier_repo.add(Supplier("S02", "Metro Supplies", "Bengaluru"))
    for supplier in supplier_repo.get_all():
        print(supplier)

    print("\\nInteger caching and is vs ==:")
    a = 100
    b = 100
    x = 1000
    y = 1000
    print("a == b:", a == b, "| a is b:", a is b)
    print("x == y:", x == y, "| x is y:", x is y)
    print("== compares values; is compares object identity.")
    print("CPython commonly caches small integers (often -5 to 256), "
          "but this is an implementation detail. Never use is for numeric equality.")

if __name__ == '__main__':
    demo_set2()

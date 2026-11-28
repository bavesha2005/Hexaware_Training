# Set 2 – Vehicle Rental System

## Files
- `main.py` – vehicle hierarchy, customer, rental composition, billing and reporting.

## Run
```bash
python main.py
```

## Design and assumptions

`VehicleType` is an enum. `Vehicle` is abstract and requires `daily_rate()` and `late_fee(days)`. `Car`, `Bike`, and `Van` provide different rates and late-fee rules. Registration number and mileage are stored in double-underscore attributes and exposed through validating properties.

Illustrative rates:
- Car: ₹2,500/day; late fee ₹500/day.
- Bike: ₹800/day; late fee ₹150/day.
- Van: ₹3,500/day; late fee ₹750/day.

Rental amount = daily rate × rental days + late fee. Late days are supplied separately to represent overdue return days.

`Rental` HAS-A `Vehicle` and HAS-A `Customer`. One loop totals revenue across all rental records.

## Class diagram

```text
            <<abstract>> Vehicle
       + daily_rate(): float
       + late_fee(days): float
                    ▲
          ┌─────────┼─────────┐
          Car      Bike      Van

Customer ◄──────── Rental ────────► Vehicle
             HAS-A          HAS-A

RentalService ──uses──► Rental
BillingService ─uses──► Rental
RentalReport   ─uses──► Rental
```

## God class refactoring and principle

A God class that rents vehicles, calculates bills and prints reports has too many unrelated responsibilities. This solution separates those responsibilities:
- `Rental` stores the rental and calculates its amount.
- `BillingService` creates a billing breakdown.
- `RentalReport` prints a report and totals revenue.

This applies the Single Responsibility Principle: each class has one focused reason to change.



# Set 1 – Insurance Policy Hierarchy

## Files
- `main.py` – enum, abstract base class, concrete policy classes, report loop and collection matrix.

## Run
```bash
python main.py
```

## Design and assumptions

`PolicyStatus` contains `DRAFT`, `ACTIVE`, `LAPSED`, and `CANCELLED`. `Policy` is an abstract base class with an abstract `calculate_premium()` method. The policy number is private (`__policy_number`) and exposed through a validating property.

Illustrative premium formulas (the assignment does not provide rates):
- Motor: vehicle value × 2% + ₹1,000.
- Health: sum insured × 1.5% + ₹500 per covered member.
- Travel: trip days × ₹100 × travellers.
- Home: property value × 0.1% + ₹750.

Only ACTIVE policies contribute a payable premium; non-active policies report ₹0. The report loop calls the same method on all policy objects, demonstrating runtime polymorphism.

The 2D collection matrix represents monthly collections for three regions. Row totals are region totals; column totals are month totals.

## Class diagram

```text
                  <<abstract>>
                     Policy
        --------------------------------
        - __policy_number: str
        - holder: str
        - status: PolicyStatus
        + policy_number: property
        + calculate_premium(): float
                       ▲
          ┌────────────┼─────────────┐
          │            │             │
       MotorPolicy HealthPolicy TravelPolicy
          │
       HomePolicy 
```



# Set 2 – Utility Billing Calculator

A slab-based electricity bill calculator with category fixed charges, late surcharge, online rebate, a 12-month statement.

## Files

- `main.py` – complete billing implementation.

## Run

```bash
python main.py
```

To enter readings interactively until `q` is entered:

```bash
python main.py --interactive
```

Python 3.10+ is required. No third-party packages are used.

## Illustrative tariff assumptions


| Consumption slab | Rate applied to units in that slab |
|---|---:|
| 0–100 units | ₹1.50/unit |
| 101–200 units | ₹2.50/unit |
| 201–400 units | ₹4.00/unit |
| Above 400 units | ₹6.00/unit |

| Consumer category | Fixed charge |
|---|---:|
| Domestic | ₹50 |
| Commercial | ₹150 |
| Industrial | ₹500 |

- Late-payment surcharge: 5% of energy charge plus fixed charge.
- Online-payment rebate: 2% of energy charge plus fixed charge.
- For demonstration, surcharge and rebate are mutually exclusive; late payment takes priority if both flags are true.



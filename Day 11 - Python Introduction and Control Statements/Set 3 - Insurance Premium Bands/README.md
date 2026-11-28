# Set 3 – Insurance Premium Bands

An illustrative insurance premium classifier using BMI categories, nested `if` statements, `match/case` guards, arithmetic/comparison/logical operators, batch validation, and safe type conversion.

## Files

- `main.py` – complete runnable implementation and eight-applicant batch.

## Run

```bash
python main.py
```

Python 3.10+ is required. No third-party packages are needed.

## Illustrative assumptions

### BMI classification and loading

BMI = weight in kilograms / (height in metres × height in metres).

| BMI | Classification | Loading |
|---|---|---:|
| Below 18.5 | Underweight | 0% |
| 18.5–24.9 | Normal | 0% |
| 25.0–29.9 | Overweight | 10% |
| 30.0 or above | Obese | 20% |

Smoker loading is an additional 25%.

### Base premium assumptions

`match/case` guards select the age band and base annual premium. Age 18–30 uses ₹5,000 for a 10-year term, ₹7,000 for 20 years, and ₹9,000 for 30 years. Age 31–45 uses ₹7,000, ₹9,000, and ₹12,000 respectively. Age 46–60 uses ₹10,000 for 10 years and ₹13,000 for 20 years; 30 years is not offered. Age 61–65 uses ₹15,000 for 10 years only. Applicants outside 18–65 are ineligible. A 30-year term is restricted to applicants aged 50 or below.

Final annual premium = base premium × (1 + BMI loading + smoker loading).

These sample values are for demonstrating Python concepts, not real insurance advice or insurer pricing.



# Set 1 – Loan Eligibility Engine

A command-line loan pre-screening program using type hints, f-strings, `if/elif`, nested conditions, `match/case`, loops, `continue`, `break`, and loop `else`.

## Files

- `main.py` – complete runnable implementation and applicant driver.

## Run

```bash
python main.py
```

Python 3.10+ is required for `match/case`. No external packages are needed.

## Implemented rules and illustrative assumptions

| Check | Rule |
|---|---|
| Age | Eligible age is 21–60 inclusive. |
| Income-to-EMI | Monthly income must be at least 2 times the proposed monthly EMI. |
| Credit score | 750–900: Excellent; 700–749: Good; 650–699: Fair; below 650: Poor. Valid score range is 300–900. |
| Employment | Salaried and self-employed applicants are accepted; unemployed applicants are rejected. |
| Existing loans | At most 2 existing loans. |
| Final decision | All five checks must pass. |
| Interest/product mapping | Excellent: 8.5% Personal Plus; Good: 10% Personal Standard; Fair: 12% Secured Review; Poor: no offer. |
| Daily approval cap | Stop after 3 approvals. |

These values are demonstration assumptions, not actual lending criteria.


## Design

The `evaluate_applicant()` function validates input and calculates each rule independently. `credit_offer()` uses `match/case` to map the credit band to a product and interest rate. The driver processes the applicant list and prints a compact decision table.

# Set 3 – Sales Analytics and SQL Reconciliation

Uses the included synthetic `sales.csv`. One row intentionally has a missing price to demonstrate `DataQualityError`; that row is excluded from revenue/basket calculations while valid rows continue through the pipeline.

### Six analytics
1. Revenue per category
2. Top-N customers by revenue
3. High-/low-value order partition
4. Month-wise sales
5. Repeat customers
6. Average basket value

Also includes `statistics.mean`, nested region → city → order-count grouping, SQL Server query equivalents, and a Python-versus-SQL-style results table.

## Requirements

- Python 3.10 or newer
- Standard library only; no third-party dependencies are required.

## Run

```bash
python python solution.py
```

## Files

- `python solution.py` — standalone solution for this set.
- `README.md` — set-specific explanation and execution instructions.





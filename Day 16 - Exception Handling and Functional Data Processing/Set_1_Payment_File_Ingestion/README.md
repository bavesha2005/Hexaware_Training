# Set 1 – Payment File Ingestion

Processes the included 200-row `payments.csv`. Valid rows are retained; invalid rows are written to `output/invalid_rows.csv`; `output/audit.log` records processing events; `output/error_summary.json` reports failure counts by exception type and totals by payment mode.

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



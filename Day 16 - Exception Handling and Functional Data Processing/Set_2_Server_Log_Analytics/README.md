# Set 2 – Server Log Analytics

Reads `application.log` lazily. Malformed records are collected as parse issues and do not stop valid records from flowing through the pipeline. The program reports error counts per hour, the first 10 errors, errors grouped by service, average response time by service, and maximum response time using both `reduce` and `max`.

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






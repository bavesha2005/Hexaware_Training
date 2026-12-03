from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from pathlib import Path

class PaymentError(Exception):
    """Base class for payment processing errors."""
class ValidationError(PaymentError):
    """A payment row failed field validation."""
class ReconciliationError(PaymentError):
    """A valid-looking payment failed reconciliation."""
class InvalidAmountError(ValidationError):
    """An amount is malformed or not positive."""

class AuditLog:
    """Context manager that guarantees the audit stream is closed."""
    def __init__(self, path): self.path, self.file = Path(path), None
    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open('w', encoding='utf-8')
        return self
    def write(self, message):
        if self.file is None or self.file.closed:
            raise RuntimeError('Audit log is not open')
        self.file.write(message.rstrip() + '\n')
    def __exit__(self, exc_type, exc, tb):
        if self.file and not self.file.closed: self.file.close()
        return False

def parse_payment(row, line_number):
    try:
        payment_id = row['payment_id'].strip()
        amount_text = row['amount'].strip()
        mode = row['payment_mode'].strip().upper()
        currency = row['currency'].strip().upper()
        status = row['status'].strip().upper()
    except KeyError as exc:
        raise ValidationError(f'line {line_number}: missing field {exc.args[0]}') from exc
    if not payment_id or not mode:
        raise ValidationError(f'line {line_number}: payment_id and payment_mode are required')
    try:
        amount = float(amount_text)
    except ValueError as exc:
        raise InvalidAmountError(f'line {line_number}: amount must be numeric') from exc
    if amount <= 0:
        cause = ValueError('amount must be greater than zero')
        raise InvalidAmountError(f'line {line_number}: amount must be positive') from cause
    if currency != 'INR':
        raise ReconciliationError(f'line {line_number}: unsupported currency {currency}')
    if status != 'SETTLED':
        raise ReconciliationError(f'line {line_number}: payment is not settled')
    return {'payment_id': payment_id, 'amount': amount, 'payment_mode': mode,
            'currency': currency, 'status': status}

def ingest(input_path, output_dir):
    output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)
    valid, invalid, failures = [], [], Counter()
    totals = defaultdict(float)
    audit_path = output_dir / 'audit.log'
    with AuditLog(audit_path) as audit:
        with Path(input_path).open(newline='', encoding='utf-8') as source:
            reader = csv.DictReader(source)
            for line_number, row in enumerate(reader, start=2):
                try:
                    payment = parse_payment(row, line_number)
                except InvalidAmountError as exc:
                    failures[type(exc).__name__] += 1
                    invalid.append({'line_number': line_number, 'error_type': type(exc).__name__, 'message': str(exc)})
                    audit.write(f'REJECTED line={line_number} type={type(exc).__name__}: {exc}')
                except ValidationError as exc:
                    failures[type(exc).__name__] += 1
                    invalid.append({'line_number': line_number, 'error_type': type(exc).__name__, 'message': str(exc)})
                    audit.write(f'REJECTED line={line_number} type={type(exc).__name__}: {exc}')
                except ReconciliationError as exc:
                    failures[type(exc).__name__] += 1
                    invalid.append({'line_number': line_number, 'error_type': type(exc).__name__, 'message': str(exc)})
                    audit.write(f'REJECTED line={line_number} type={type(exc).__name__}: {exc}')
                except PaymentError as exc:  # base class comes after its subclasses
                    failures[type(exc).__name__] += 1
                    invalid.append({'line_number': line_number, 'error_type': type(exc).__name__, 'message': str(exc)})
                    audit.write(f'REJECTED line={line_number} type={type(exc).__name__}: {exc}')
                else:
                    valid.append(payment)
                    totals[payment['payment_mode']] += payment['amount']
                    audit.write(f'ACCEPTED {payment["payment_id"]}')
                finally:
                    pass
    with (output_dir/'valid_payments.csv').open('w', newline='', encoding='utf-8') as f:
        fields=['payment_id','amount','payment_mode','currency','status']
        writer=csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(valid)
    with (output_dir/'invalid_rows.csv').open('w', newline='', encoding='utf-8') as f:
        fields=['line_number','error_type','message']
        writer=csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(invalid)
    summary={'rows_read': len(valid)+len(invalid), 'valid_rows': len(valid), 'failed_rows': len(invalid),
             'failures_per_error_type': dict(failures),
             'total_amount_per_payment_mode': {k: round(v,2) for k,v in sorted(totals.items())}}
    (output_dir/'error_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    return summary

def demonstrate_antipattern_fixes():
    return {
      'bare_except': 'Bad: except: hides the exception type and can catch system-exiting exceptions. Fix: catch the expected exception, e.g. except (ValueError, KeyError) as exc.',
      'swallowing': 'Bad: except Exception: pass loses the failed row and diagnostic. Fix: log/report the row and continue only when that failure is explicitly recoverable.'
    }

if __name__ == '__main__':
    here=Path(__file__).resolve().parent
    result=ingest(here/'payments.csv', here/'output')
    print(json.dumps(result, indent=2))
    print('\nAnti-pattern fixes:')
    for name, explanation in demonstrate_antipattern_fixes().items(): print(f'- {name}: {explanation}')

from __future__ import annotations
from collections import defaultdict
from datetime import datetime
from functools import reduce
from itertools import chain, groupby, islice
from pathlib import Path
from time import perf_counter

class LogParseError(ValueError): pass

def parse_line(line, line_number):
    parts=[part.strip() for part in line.split('|')]
    if len(parts) != 5:
        raise LogParseError(f'line {line_number}: expected 5 pipe-separated fields')
    timestamp, level, service, response, message=parts
    try: dt=datetime.fromisoformat(timestamp); response_ms=float(response)
    except ValueError as exc: raise LogParseError(f'line {line_number}: invalid timestamp/response time') from exc
    if response_ms < 0: raise LogParseError(f'line {line_number}: negative response time')
    return {'timestamp':dt, 'hour':dt.strftime('%Y-%m-%d %H:00'), 'level':level.upper(),
            'service':service, 'response_ms':response_ms, 'message':message, 'line_number':line_number}

def iter_records(path, issues=None):
    issues = issues if issues is not None else []
    with Path(path).open(encoding='utf-8') as f:
        for number, line in enumerate(f, start=1):
            try: yield parse_line(line, number)
            except LogParseError as exc: issues.append(str(exc))

def analyze(path):
    issues=[]
    records=list(iter_records(path, issues))
    errors=[r for r in records if r['level']=='ERROR']
    sorted_errors=sorted(errors, key=lambda r:r['hour'])
    errors_per_hour={hour:len(list(group)) for hour,group in groupby(sorted_errors,key=lambda r:r['hour'])}
    first_ten=list(islice(iter(errors),10))
    chained_count=sum(1 for _ in chain(errors, []))
    by_service=defaultdict(list)
    for row in records: by_service[row['service']].append(row)
    average_response={service:round(sum(r['response_ms'] for r in rows)/len(rows),2)
                      for service,rows in by_service.items()}
    response_values=[r['response_ms'] for r in records]
    max_reduce=reduce(lambda a,b: a if a>b else b, response_values) if response_values else None
    max_builtin=max(response_values, default=None)
    return {'records':records,'issues':issues,'error_count':len(errors),'errors_per_hour':errors_per_hour,
            'first_10_errors':first_ten,'errors_via_chain_count':chained_count,
            'errors_by_service':{k:v for k,v in by_service.items() if any(x['level']=='ERROR' for x in v)},
            'average_response_ms_by_service':average_response,'max_reduce':max_reduce,'max_builtin':max_builtin}

def benchmark_100k(n=100_000):
    values=((i*37)%1000 for i in range(n))
    data=list(values)
    start=perf_counter(); comp=[x*x for x in data if x%2==0]; comp_time=perf_counter()-start
    start=perf_counter(); loop=[]
    for x in data:
        if x%2==0: loop.append(x*x)
    loop_time=perf_counter()-start
    return {'input_lines':n,'matching_values':len(comp),'comprehension_seconds':round(comp_time,6),
            'loop_seconds':round(loop_time,6),'results_equal':comp==loop,
            'note':'Both approaches materialize the output list. A generator expression is more memory-efficient when the result can be consumed lazily; an explicit loop is clearer for multiple side effects or complex branching.'}

if __name__=='__main__':
    result=analyze(Path(__file__).resolve().parent/'application.log')
    print(f"Parsed records: {len(result['records'])}; malformed lines: {len(result['issues'])}")
    print('Malformed:', result['issues'])
    print('Error counts per hour:', result['errors_per_hour'])
    print('First 10 errors:', [(r['timestamp'].isoformat(),r['service'],r['message']) for r in result['first_10_errors']])
    print('Average response time by service:', result['average_response_ms_by_service'])
    print('Maximum response time (reduce/max):', result['max_reduce'], result['max_builtin'])
    print('100,000-line comparison:', benchmark_100k())

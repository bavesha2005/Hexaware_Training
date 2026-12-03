from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import mean
from itertools import groupby

class DataQualityError(ValueError):
    
def load_sales(path):
    valid=[]; rejected=[]
    with Path(path).open(newline='',encoding='utf-8') as f:
        for line_number,row in enumerate(csv.DictReader(f),start=2):
            try:
                if not row.get('price','').strip(): raise DataQualityError(f'line {line_number}: missing price')
                order={'order_id':row['order_id'],'customer_id':row['customer_id'],'category':row['category'],
                       'region':row['region'],'city':row['city'],'order_date':date.fromisoformat(row['order_date']),
                       'price':float(row['price']),'quantity':int(row['quantity'])}
                if order['price'] < 0 or order['quantity'] <= 0: raise DataQualityError(f'line {line_number}: invalid price/quantity')
                order['revenue']=order['price']*order['quantity']; valid.append(order)
            except (DataQualityError,ValueError,KeyError) as exc:
                rejected.append({'line_number':line_number,'error':str(exc)})
                # Explicitly continue; a bad record must not stop valid rows.
                continue
    return valid,rejected

def revenue_per_category(orders):
    totals=defaultdict(float)
    for o in orders: totals[o['category']]+=o['revenue']
    return {k:round(v,2) for k,v in sorted(totals.items())}

def top_n_customers(orders,n=3):
    totals=defaultdict(float)
    for o in orders: totals[o['customer_id']]+=o['revenue']
    return sorted(((k,round(v,2)) for k,v in totals.items()),key=lambda x:(-x[1],x[0]))[:n]

def partition_orders(orders,threshold=5000):
    high=[o for o in orders if o['revenue']>=threshold]
    low=[o for o in orders if o['revenue']<threshold]
    return high,low

def month_wise_sales(orders):
    totals=defaultdict(float)
    for o in orders: totals[o['order_date'].strftime('%Y-%m')]+=o['revenue']
    return {k:round(v,2) for k,v in sorted(totals.items())}

def repeat_customers(orders):
    counts=Counter(o['customer_id'] for o in orders)
    return sorted(customer for customer,count in counts.items() if count>1)

def average_basket(orders):
    return round(mean(o['revenue'] for o in orders),2) if orders else 0.0

def nested_region_city_counts(orders):
    counts=defaultdict(Counter)
    for o in orders: counts[o['region']][o['city']]+=1
    return {region:{city:count for city,count in sorted(cities.items())}
            for region,cities in sorted(counts.items())}

def analytics(orders):
    high,low=partition_orders(orders)
    return {'revenue_per_category':revenue_per_category(orders),'top_3_customers':top_n_customers(orders),
            'high_value_order_ids':[o['order_id'] for o in high], 'low_value_order_ids':[o['order_id'] for o in low],
            'month_wise_sales':month_wise_sales(orders),'repeat_customers':repeat_customers(orders),
            'average_basket':average_basket(orders),'average_order_quantity':round(mean(o['quantity'] for o in orders),2) if orders else 0,
            'region_city_order_counts':nested_region_city_counts(orders)}

def sql_style_reference(orders):
    category={}
    for category_name in sorted({o['category'] for o in orders}):
        category[category_name]=round(sum(o['revenue'] for o in orders if o['category']==category_name),2)
    customer_totals={}
    for customer in {o['customer_id'] for o in orders}:
        customer_totals[customer]=round(sum(o['revenue'] for o in orders if o['customer_id']==customer),2)
    months={}
    for month in sorted({o['order_date'].strftime('%Y-%m') for o in orders}):
        months[month]=round(sum(o['revenue'] for o in orders if o['order_date'].strftime('%Y-%m')==month),2)
    return {'revenue_per_category':category,
            'top_3_customers':sorted(customer_totals.items(),key=lambda x:(-x[1],x[0]))[:3],
            'month_wise_sales':months,
            'repeat_customers':sorted(c for c in {o['customer_id'] for o in orders} if sum(1 for x in orders if x['customer_id']==c)>1),
            'average_basket':round(sum(o['revenue'] for o in orders)/len(orders),2) if orders else 0.0}

def reconcile(py,sql):
    keys=['revenue_per_category','top_3_customers','month_wise_sales','repeat_customers','average_basket']
    return [{'metric':key,'python_result':py[key],'sql_style_result':sql[key],
             'match':py[key]==sql[key],'difference':'None; same valid rows, grouping and rounding rules.' if py[key]==sql[key] else 'Investigate filters, NULL handling, joins, grouping and rounding.'}
            for key in keys]

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    orders,rejected=load_sales(here/'sales.csv')
    py=analytics(orders); sql=sql_style_reference(orders); comparison=reconcile(py,sql)
    output={'valid_rows':len(orders),'rejected_rows':rejected,'analytics':py,'python_vs_sql':comparison}
    (here/'output').mkdir(exist_ok=True)
    (here/'output'/'results.json').write_text(json.dumps(output,indent=2,default=str),encoding='utf-8')
    with (here/'output'/'reconciliation.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['metric','python_result','sql_style_result','match','difference']); w.writeheader(); w.writerows(comparison)
    print(json.dumps(output,indent=2,default=str))

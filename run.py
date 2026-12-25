"""Build a deterministic SQLite database, run analysis, export five CSV tables."""
import csv, sqlite3, random
from pathlib import Path
from datetime import date, timedelta
ROOT = Path(__file__).resolve().parent
NAMES = ['monthly_revenue','category_rank','cohort_retention','repeat_customers','refund_rate']
SCHEMA = """CREATE TABLE orders(
 order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, order_date TEXT NOT NULL,
 channel TEXT NOT NULL, category TEXT NOT NULL, gross_inr INTEGER NOT NULL CHECK(gross_inr>0),
 refund_inr INTEGER NOT NULL CHECK(refund_inr BETWEEN 0 AND gross_inr),
 status TEXT NOT NULL CHECK(status IN ('completed','cancelled')))"""
def generate():
    r = random.Random(29)
    rows=[]
    for i in range(1,1201):
        customer=r.randint(1,260)
        d=date(2025,1,1)+timedelta(days=r.randrange(181))
        gross=r.randrange(500,10001,100)
        status='cancelled' if r.random()<.07 else 'completed'
        refund=(gross if r.random()<.3 else gross//5) if status=='completed' and r.random()<.11 else 0
        rows.append((i,customer,d.isoformat(),r.choice(['Web','App','Store']),r.choice(['Electronics','Home','Fashion']),gross,refund,status))
    with (ROOT/'orders.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['order_id','customer_id','order_date','channel','category','gross_inr','refund_inr','status']);w.writerows(rows)
    return rows
def execute(rows):
    with sqlite3.connect(':memory:') as db:
        db.execute(SCHEMA)
        db.executemany('INSERT INTO orders VALUES(?,?,?,?,?,?,?,?)',rows)
        statements=(ROOT/'analysis.sql').read_text().split(';')
        tables=[]
        for statement in statements:
            if not statement.strip(): continue
            cur=db.execute(statement)
            if cur.description: tables.append(([c[0] for c in cur.description],cur.fetchall()))
        assert len(tables)==len(NAMES)
        return tables
def main():
    rows=generate(); tables=execute(rows)
    for name,(header,records) in zip(NAMES,tables):
        with (ROOT/(name+'.csv')).open('w',newline='') as f:
            writer=csv.writer(f);writer.writerow(header);writer.writerows(records)
    completed=[r for r in rows if r[-1]=='completed']
    assert sum(x[2] for x in tables[0][1])==sum(r[5]-r[6] for r in completed)
    assert all(0<=x[-1]<=100 for x in tables[2][1])
    assert all(x[2]<=x[1] for x in tables[3][1])
    print(f"Validated {len(rows)} synthetic orders; exported {len(tables)} analyses.")
if __name__=='__main__': main()

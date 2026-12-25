# SQL Business Analytics | E-commerce Revenue & Retention

**SQL • SQLite • Window Functions • Cohort Analysis • Data Quality**

An end-to-end analytics case study investigating revenue changes, channel performance and repeat purchases using a reproducible synthetic dataset of 1,200 orders. No employer or client data is used.

![Monthly revenue analysis](dashboard.png)

## Business questions

| Question | SQL technique | Output |
|---|---|---|
| How is revenue trending? | CTE + LAG | [Monthly revenue](monthly_revenue.csv) |
| Which categories lead in each channel? | DENSE_RANK + window SUM | [Category rank](category_rank.csv) |
| How do acquisition cohorts return? | CTE + joins + aggregation | [Cohort retention](cohort_retention.csv) |
| Which channels acquire repeat customers? | ROW_NUMBER + COUNT OVER | [Repeat customers](repeat_customers.csv) |
| Where is refund value concentrated? | Conditional aggregation | [Refund rate](refund_rate.csv) |

## Sample findings

- April has the highest net revenue (₹1,003,960) in the demonstration period.
- June net revenue fell 14.39% from May.
- App has the highest refund-value rate (7.50%). Investigate reasons before proposing a policy change.

These numbers describe only generated demonstration data; they are not business results.

## Reproduce

Requires Python 3.10+ with SQLite; no third-party dependencies for the analytics.

```bash
python run.py
```

The runner generates `orders.csv`, executes [analysis.sql](analysis.sql), writes the five result CSVs, and validates revenue totals and percentage bounds. The optional chart can be regenerated with `python chart.py` after installing matplotlib.

## Definitions

- **Net revenue:** gross amount less recorded refund, for completed orders only; canceled orders excluded.
- **Cohort:** first completed purchase month within the available six-month observation window.
- **Repeat customer:** more than one completed order in this observation window; not lifetime retention.
- **Refund value rate:** refunded INR divided by gross INR. A partially refunded order remains completed.

The dataset is synthetic and generated with a fixed seed; the short observation window and randomized purchasing behavior limit interpretation.

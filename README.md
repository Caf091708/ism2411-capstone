# ISM2411 Capstone

## Run

```bash
python -m pip install -r requirements.txt
python capstone.py
```

The script reads `data/capstone_retail.csv` and creates cleaned data, three
charts in `charts/`, and `capstone_report.pdf`.

Cleaning removes invalid dates, missing required values, non-positive prices
or quantities, and quantities above 100. Missing regions are labeled
`Unknown`, and category spelling/case variants are standardized.

The supplied dataset has no return-status field or return transactions, so
the return-rate chart and report identify return rates as unavailable rather
than estimating them.
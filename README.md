## Capstone Presentation

YouTube Video: [Watch my presentation](https://youtu.be/KBaXlj3T_zQ)

# ISM2411 Capstone

## Project Overview

This project analyzes retail store sales data using Python. It cleans the dataset, examines sales patterns, and generates visualizations to help understand business performance.

## How to Run

Install the required libraries:

```bash
python -m pip install -r requirements.txt
```


```bash
python capstone.py
```

The script reads `data/capstone_retail.csv` and creates cleaned data, three charts in `charts/`, and `capstone_report.pdf`.

## Data Cleaning

Cleaning removes invalid dates, missing required values, non-positive prices or quantities, and quantities above 100. Missing regions are labeled `Unknown`, and category spelling and capitalization variations are standardized.

## Business Questions

1. Which product category generates the most sales revenue?
2. Which regions generate the most revenue?
3. How do sales differ across customer segments?

## Return Data

The supplied dataset has no return-status field or return transactions. Therefore, return rates are identified as unavailable rather than estimated.

## Project Files

- `capstone.py` – Main Python analysis script.
- `data/` – Original and cleaned datasets.
- `charts/` – Generated visualizations.
- `capstone_report.pdf` – Final analysis report.
- `requirements.txt` – Required Python libraries.

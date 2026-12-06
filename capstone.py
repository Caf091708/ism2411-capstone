"""
ISM2411 Lab 15 — Aggregate & Chart — Capstone Warm-up
Name: Carolyn Flubacher
Run command: python aggregate.py
"""

# ==========================================
# IMPORT LIBRARIES AND LOAD DATA
# ==========================================

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])

print("DATASET LOADED")
print(df.head())
print()

# ==========================================
# EXERCISE 1 — Q1: REVENUE BY REGION
# ==========================================

# Business question: Which region generates the most revenue?

region_revenue = (
    df.groupby("region")["revenue"]
    .sum()
    .reset_index()
    .sort_values("revenue", ascending=False)
)

print("Q1: Revenue by Region")
print(region_revenue)

top_region = region_revenue.iloc[0]

print(
    f"The top region is {top_region['region']} "
    f"with ${top_region['revenue']:,.2f} in revenue."
)

# Seaborn bar chart
plt.figure(figsize=(9, 6))

sns.barplot(
    data=region_revenue,
    x="region",
    y="revenue",
    color="steelblue"
)

plt.title("Total Revenue by Region")
plt.xlabel("Region")
plt.ylabel("Total Revenue ($)")
plt.tight_layout()
plt.savefig("charts/q1_revenue_by_region.png")
plt.show()


# ==========================================
# EXERCISE 2 — Q2: MONTHLY REVENUE TREND
# ==========================================

# Business question: Which month generates the most revenue?

df["month"] = df["order_date"].dt.month

monthly_revenue = (
    df.groupby("month")["revenue"]
    .sum()
    .reindex(range(1, 13), fill_value=0)
)

peak_month = monthly_revenue.idxmax()
peak_revenue = monthly_revenue.max()
average_revenue = monthly_revenue.mean()

percentage_above_average = (
    (peak_revenue - average_revenue) / average_revenue
) * 100

print("\nQ2: Monthly Revenue")
print(monthly_revenue)

print(
    f"Month {peak_month} is the peak month with "
    f"${peak_revenue:,.2f} in revenue, "
    f"which is {percentage_above_average:.2f}% above average."
)

plt.figure(figsize=(10, 6))

plt.plot(
    monthly_revenue.index,
    monthly_revenue.values,
    marker="o",
    color="green",
    linewidth=2
)

plt.xticks(range(1, 13))
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Total Revenue ($)")
plt.grid(True)
plt.tight_layout()
plt.savefig("charts/q2_monthly_trend.png")
plt.show()


# ==========================================
# EXERCISE 3 — Q3: ORDER SIZE DISTRIBUTION
# ==========================================

# Business question: How are order values distributed?

mean_order = df["revenue"].mean()
median_order = df["revenue"].median()
skewness = df["revenue"].skew()

print("\nQ3: Order Size Distribution")
print(f"Mean order size: ${mean_order:,.2f}")
print(f"Median order size: ${median_order:,.2f}")

if skewness > 0.5:
    distribution = "right-skewed"
    explanation = (
        "The mean can be pulled upward by unusually large orders, "
        "so the median may better represent a typical order."
    )
elif skewness < -0.5:
    distribution = "left-skewed"
    explanation = (
        "The mean can be pulled downward by unusually small orders, "
        "so the median may better represent a typical order."
    )
else:
    distribution = "approximately symmetric"
    explanation = (
        "The mean and median are relatively similar, "
        "so either can represent a typical order."
    )

print(
    f"The distribution is {distribution}. {explanation}"
)

plt.figure(figsize=(9, 6))

plt.hist(
    df["revenue"],
    bins=20,
    color="orange",
    edgecolor="black"
)

plt.title("Order Size Distribution")
plt.xlabel("Order Revenue ($)")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig("charts/q3_order_distribution.png")
plt.show()


# ==========================================
# EXERCISE 4 — Q4: YOUR OWN BUSINESS QUESTION
# ==========================================

# Business question: Which product categories generate the most revenue?
# A bar chart is appropriate because it makes comparing
# revenue across different product categories easy.

category_revenue = (
    df.groupby("product_category")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

print("\nQ4: Revenue by Product Category")
print(category_revenue)

plt.figure(figsize=(11, 6))

category_revenue.plot(
    kind="bar",
    color="purple",
    edgecolor="black"
)

plt.title("Total Revenue by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Total Revenue ($)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("charts/q4_custom.png")
plt.show()


# ==========================================
# EXERCISE 5 — SEABORN VERSION
# ==========================================

# Q1 was created using Seaborn instead of Matplotlib.
# Difference: Seaborn requires less code to create a
# professional-looking bar chart with its built-in styling.


# ==========================================
# EXERCISE 6 — MULTIPLE AGGREGATIONS
# ==========================================

# Business question: Which region has the most orders
# and which has the highest average order value?

region_stats = (
    df.groupby("region")
    .agg(
        total_revenue=("revenue", "sum"),
        order_count=("order_id", "count")
    )
    .reset_index()
)

region_stats["average_order_value"] = (
    region_stats["total_revenue"] / region_stats["order_count"]
)

print("\nQ6: Multiple Aggregations")
print(region_stats)

most_orders = region_stats.loc[
    region_stats["order_count"].idxmax()
]

highest_aov = region_stats.loc[
    region_stats["average_order_value"].idxmax()
]

print(
    f"Region {most_orders['region']} has the most orders "
    f"with {most_orders['order_count']} orders."
)

print(
    f"Region {highest_aov['region']} has the highest "
    f"average order value at "
    f"${highest_aov['average_order_value']:,.2f}."
)

# Answer: The region with the most orders is shown above.
# The region with the highest average order value is also shown above.


# ==========================================
# EXERCISE 7 — NOTEBOOK TIDY-UP
# ==========================================

# This is a Python script, so section comment blocks
# are included before each chart as required.


# ==========================================
# REFLECTION — SELF-ASSESSMENT
# ==========================================

# 1. All four charts have titles and labels to help someone
# understand the main findings. The titles and labels make
# it easier to compare revenue and understand the data.

# 2. The three required chart findings are printed above:
# Q1: Top region and its total revenue.
# Q2: Peak month and percentage above average.
# Q3: Mean, median, and distribution shape.

# 3. The most difficult part was grouping the data,
# calculating percentages, and creating different charts.
# I also had to make sure the charts were saved in the
# correct folder. This lab helped me practice skills
# that I will need for the capstone.

print("\nALL LAB 15 EXERCISES COMPLETED!")
print("Check the charts folder for all four saved charts.")
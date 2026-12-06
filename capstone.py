from pathlib import Path
import re

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CHARTS_DIR = ROOT / "charts"
INPUT_FILE = DATA_DIR / "capstone_retail.csv"
CLEAN_FILE = DATA_DIR / "clean_data.csv"
REPORT_FILE = ROOT / "capstone_report.pdf"

REQUIRED_COLUMNS = {
    "order_date",
    "product_category",
    "region",
    "unit_price",
    "quantity_sold",
    "customer_segment",
}
RETURN_COLUMNS = {
    "return",
    "returned",
    "is_returned",
    "return_status",
    "return_flag",
    "returned_flag",
}


def normalize_column_name(name: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")


def load_and_clean_data() -> tuple[pd.DataFrame, int, str | None, int]:
    if not INPUT_FILE.is_file():
        raise FileNotFoundError(f"Dataset not found: {INPUT_FILE}")

    raw = pd.read_csv(INPUT_FILE)
    raw.columns = [normalize_column_name(column) for column in raw.columns]

    missing_columns = REQUIRED_COLUMNS - set(raw.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Dataset is missing required columns: {missing}")

    rows_loaded = len(raw)
    data = raw.copy()
    data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
    data["product_category"] = (
        data["product_category"]
        .astype("string")
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
        .str.title()
        .replace({"Electronix": "Electronics", "Furnitu Re": "Furniture"})
    )
    data["customer_segment"] = (
        data["customer_segment"].astype("string").str.strip().str.title()
    )
    data["region"] = data["region"].astype("string").str.strip().str.title()
    data["unit_price"] = pd.to_numeric(
        data["unit_price"]
        .astype("string")
        .str.replace(r"[$,]", "", regex=True)
        .str.strip(),
        errors="coerce",
    )
    data["quantity_sold"] = pd.to_numeric(data["quantity_sold"], errors="coerce")

    return_column = next(
        (column for column in data.columns if column in RETURN_COLUMNS),
        None,
    )

    extreme_quantity_rows = int(data["quantity_sold"].gt(100).sum())
    required_values = [
        "order_date",
        "product_category",
        "unit_price",
        "quantity_sold",
        "customer_segment",
    ]
    valid_rows = data.dropna(subset=required_values)
    valid_rows = valid_rows[
        valid_rows["product_category"].ne("")
        & valid_rows["customer_segment"].ne("")
        & valid_rows["unit_price"].gt(0)
        & valid_rows["quantity_sold"].gt(0)
        & valid_rows["quantity_sold"].le(100)
    ].copy()
    valid_rows["region"] = valid_rows["region"].fillna("Unknown").replace("", "Unknown")
    valid_rows["revenue"] = valid_rows["unit_price"] * valid_rows["quantity_sold"]
    valid_rows = valid_rows.dropna(subset=["revenue"])

    return valid_rows, rows_loaded, return_column, extreme_quantity_rows


def make_bar_chart(
    values: pd.Series,
    title: str,
    x_label: str,
    y_label: str,
    color: str,
) -> plt.Figure:
    figure, axis = plt.subplots(figsize=(10, 6))
    values.sort_values(ascending=False).plot(kind="bar", ax=axis, color=color)
    axis.set_title(title)
    axis.set_xlabel(x_label)
    axis.set_ylabel(y_label)
    axis.tick_params(axis="x", labelrotation=35)
    for label in axis.get_xticklabels():
        label.set_horizontalalignment("right")
    figure.tight_layout()
    return figure


def make_return_chart(return_rates: pd.Series | None) -> plt.Figure:
    figure, axis = plt.subplots(figsize=(10, 6))
    if return_rates is None:
        axis.text(
            0.5,
            0.5,
            "Return rate unavailable\n"
            "The source dataset has no usable return-status field\n"
            "or return transaction records.",
            ha="center",
            va="center",
            fontsize=14,
            transform=axis.transAxes,
        )
        axis.set_axis_off()
    else:
        return_rates.sort_values(ascending=False).plot(
            kind="bar",
            ax=axis,
            color="darkorange",
        )
        axis.set_xlabel("Product Category")
        axis.set_ylabel("Return Rate (%)")
        axis.tick_params(axis="x", labelrotation=35)
        for label in axis.get_xticklabels():
            label.set_horizontalalignment("right")
    axis.set_title("Return Rate by Product Category")
    figure.tight_layout()
    return figure


def create_report(
    clean_data: pd.DataFrame,
    rows_loaded: int,
    extreme_quantity_rows: int,
    category_revenue: pd.Series,
    segment_revenue: pd.Series,
    return_rates: pd.Series | None,
    figures: list[plt.Figure],
) -> None:
    with PdfPages(REPORT_FILE) as report:
        summary, axis = plt.subplots(figsize=(8.5, 11))
        axis.axis("off")
        lines = [
            "Retail Sales Capstone Report",
            "",
            f"Rows loaded: {rows_loaded:,}",
            f"Rows retained after cleaning: {len(clean_data):,}",
            f"Rows removed: {rows_loaded - len(clean_data):,}",
            f"Extreme quantities over 100 removed: {extreme_quantity_rows:,}",
            f"Total revenue: ${clean_data['revenue'].sum():,.2f}",
            "",
            "Cleaning notes:",
            "Invalid dates, missing required values, and non-positive prices",
            "or quantities were removed. Quantities over 100 were treated as",
            "outliers; missing regions are labeled Unknown.",
            "",
            "Top product category:",
            f"{category_revenue.index[0]} — ${category_revenue.iloc[0]:,.2f}",
            "",
            "Top customer segment:",
            f"{segment_revenue.index[0]} — ${segment_revenue.iloc[0]:,.2f}",
            "",
        ]
        if return_rates is None:
            lines.extend(
                [
                    "Return-rate analysis: unavailable.",
                    "The source CSV contains no return-status field or return",
                    "transaction records. No return rate was estimated.",
                ]
            )
        else:
            top_return_category = return_rates.idxmax()
            lines.extend(
                [
                    "Highest return-rate category:",
                    f"{top_return_category} — "
                    f"{return_rates.loc[top_return_category]:.2f}%",
                ]
            )
        axis.text(
            0.08,
            0.92,
            "\n".join(lines),
            va="top",
            fontsize=13,
            family="sans-serif",
        )
        summary.tight_layout()
        report.savefig(summary)
        plt.close(summary)

        for figure in figures:
            report.savefig(figure)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    clean_data, rows_loaded, return_column, extreme_quantity_rows = (
        load_and_clean_data()
    )
    clean_data.to_csv(CLEAN_FILE, index=False)

    category_revenue = clean_data.groupby("product_category")["revenue"].sum()
    segment_revenue = clean_data.groupby("customer_segment")["revenue"].sum()

    return_rates = None
    if return_column is not None:
        status = (
            clean_data[return_column]
            .astype("string")
            .str.strip()
            .str.lower()
        )
        return_status = pd.Series(pd.NA, index=status.index, dtype="boolean")
        return_status.loc[status.isin({"1", "true", "yes", "y", "returned"})] = True
        return_status.loc[status.isin({"0", "false", "no", "n", "not returned"})] = (
            False
        )
        calculated_rates = (
            return_status.groupby(clean_data["product_category"])
            .mean()
            .mul(100)
        )
        if calculated_rates.notna().any():
            return_rates = calculated_rates.dropna()

    category_figure = make_bar_chart(
        category_revenue,
        "Revenue by Product Category",
        "Product Category",
        "Revenue ($)",
        "steelblue",
    )
    return_figure = make_return_chart(return_rates)
    segment_figure = make_bar_chart(
        segment_revenue,
        "Revenue by Customer Segment",
        "Customer Segment",
        "Revenue ($)",
        "seagreen",
    )

    chart_paths = [
        CHARTS_DIR / "category_revenue.png",
        CHARTS_DIR / "return_rate.png",
        CHARTS_DIR / "segment_revenue.png",
    ]
    figures = [category_figure, return_figure, segment_figure]
    for figure, path in zip(figures, chart_paths):
        figure.savefig(path, dpi=150, bbox_inches="tight")

    create_report(
        clean_data,
        rows_loaded,
        extreme_quantity_rows,
        category_revenue,
        segment_revenue,
        return_rates,
        figures,
    )
    for figure in figures:
        plt.close(figure)

    print(f"Rows loaded: {rows_loaded:,}")
    print(f"Rows retained after cleaning: {len(clean_data):,}")
    print(f"Rows removed: {rows_loaded - len(clean_data):,}")
    print(f"Extreme quantities over 100 removed: {extreme_quantity_rows:,}")
    print("\nRevenue by product category:")
    print(category_revenue.sort_values(ascending=False).to_string())
    print("\nRevenue by customer segment:")
    print(segment_revenue.sort_values(ascending=False).to_string())
    if return_rates is None:
        print(
            "\nReturn rates unavailable: the source CSV has no return-status "
            "field or return transaction records."
        )
    else:
        print("\nReturn rate by product category (%):")
        print(return_rates.sort_values(ascending=False).round(2).to_string())

    print("\nGenerated charts:")
    for path in chart_paths:
        print(f"  {path.relative_to(ROOT)}")
    print(f"PDF report: {REPORT_FILE.relative_to(ROOT)}")
    print(f"Capstone complete. Clean data saved to {CLEAN_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from load_data import load_records


RESULTS_PATH = Path(__file__).resolve().parent.parent / "results" / "answers.txt"
CHARTS_DIR = Path(__file__).resolve().parent.parent / "charts"


def count_rows(records):
    """Return total number of rows loaded from CSV."""
    return len(records)


def total_sales(records):
    """Return total revenue across all rows."""
    return sum(row["sales"] for row in records)


def average_sales(records):
    """Return average sales per line item."""
    if not records:
        return 0.0
    return total_sales(records) / len(records)


def sales_by_category(records):
    """Aggregate total sales for each product category."""
    totals = {}
    for row in records:
        cat = row["category"]
        totals[cat] = totals.get(cat, 0.0) + row["sales"]
    return totals


def top_category(records):
    """Return the category with the highest total sales and its value."""
    totals = sales_by_category(records)
    best_name = max(totals, key=totals.get)
    return best_name, totals[best_name]


def sales_by_month(records):
    """Aggregate total sales by YYYY-MM in chronological order."""
    totals = {}
    for row in records:
        ym = row["year_month"]
        totals[ym] = totals.get(ym, 0.0) + row["sales"]
    return dict(sorted(totals.items()))


def sales_by_year(records):
    """Aggregate total sales by year."""
    totals = {}
    for row in records:
        year = row["year"]
        totals[year] = totals.get(year, 0.0) + row["sales"]
    return dict(sorted(totals.items()))


def compare_cities(records, city_a, city_b):
    """Return total sales and order-line counts for two cities."""
    stats = {
        city_a: {"sales": 0.0, "rows": 0},
        city_b: {"sales": 0.0, "rows": 0},
    }
    for row in records:
        city = row["city"]
        if city in stats:
            stats[city]["sales"] += row["sales"]
            stats[city]["rows"] += 1
    return stats


def average_unit_price(records):
    """Compute sales / quantity per row and return the overall mean."""
    unit_prices = [
        row["sales"] / row["quantity"]
        for row in records
        if row["quantity"] > 0
    ]
    if not unit_prices:
        return 0.0
    return sum(unit_prices) / len(unit_prices)


def build_answers_text(records):
    """Format all required summary answers as plain text."""
    rows_count = count_rows(records)
    total = total_sales(records)
    avg = average_sales(records)
    cat_totals = sales_by_category(records)
    best_cat, best_cat_val = top_category(records)
    monthly = sales_by_month(records)
    best_month = max(monthly, key=monthly.get)
    yearly = sales_by_year(records)
    cities = compare_cities(records, "New York City", "Los Angeles")
    ny = cities["New York City"]
    la = cities["Los Angeles"]
    unit_price_avg = average_unit_price(records)

    lines = [
        f"Строк в файле: {rows_count}",
        f"Общая выручка: {total:,.2f} USD",
        f"Средняя выручка по позиции: {avg:,.2f} USD",
        f"Самая доходная категория: {best_cat} ({best_cat_val:,.2f} USD)",
        "Выручка по категориям:",
    ]
    for cat, val in sorted(cat_totals.items(), key=lambda x: x[1], reverse=True):
        lines.append(f"  {cat}: {val:,.2f} USD")

    lines.append(f"Месяц с максимальной выручкой: {best_month} ({monthly[best_month]:,.2f} USD)")
    lines.append("Выручка по годам:")
    for year, val in yearly.items():
        lines.append(f"  {year}: {val:,.2f} USD")

    lines.extend(
        [
            "Сравнение двух городов:",
            f"  New York City: {ny['sales']:,.2f} USD ({ny['rows']} позиций)",
            f"  Los Angeles: {la['sales']:,.2f} USD ({la['rows']} позиций)",
            f"Средняя цена за единицу товара (Sales / Quantity): {unit_price_avg:,.2f} USD",
        ]
    )
    return "\n".join(lines) + "\n"


def save_answers(text, output_path=RESULTS_PATH):
    """Write computed answers to results/answers.txt."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding="utf-8")


def run_numpy_analysis(records):
    """Compute NumPy statistics, boolean mask filter, and 2D slice."""
    values = np.array([row["sales"] for row in records], dtype=float)
    above_average = values[values > values.mean()]
    table = np.array(
        [[row["sales"], row["quantity"]] for row in records],
        dtype=float,
    )

    print("NumPy (столбец Sales):")
    print("  shape:", values.shape)
    print(f"  mean: {values.mean():.2f}, max: {values.max():.2f}")
    print("  выше среднего:", len(above_average))
    print("NumPy таблица [Sales, Quantity]:")
    print("  shape:", table.shape)
    print("  первые 3 строки:\n", table[:3, :2])


def plot_monthly_sales(records, charts_dir=CHARTS_DIR):
    """Save line chart of monthly revenue."""
    monthly = sales_by_month(records)
    months = list(monthly.keys())
    values = list(monthly.values())

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(months, values, marker="o", markersize=3.5, linewidth=1.8, color="#2b5c8f")
    ax.set_title("Выручка по месяцам (2015-2018)")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Выручка, USD")
    ax.set_xticks(range(0, len(months), 6))
    ax.set_xticklabels([months[i] for i in range(0, len(months), 6)], rotation=45, ha="right")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.savefig(charts_dir / "monthly_sales.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_by_category(records, charts_dir=CHARTS_DIR):
    """Save bar chart of total revenue by product category."""
    cat_totals = sales_by_category(records)
    sorted_items = sorted(cat_totals.items(), key=lambda x: x[1], reverse=True)
    categories = [item[0] for item in sorted_items]
    values = [item[1] for item in sorted_items]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(categories, values, color=["#2b5c8f", "#4a89aa", "#7cb5c9"], width=0.55)
    ax.set_ylim(0, max(values) * 1.12)
    ax.set_title("Выручка по категориям товаров")
    ax.set_xlabel("Категория")
    ax.set_ylabel("Выручка, USD")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + max(values) * 0.02,
            f"{val:,.0f}",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    fig.savefig(charts_dir / "by_category.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_sales_histogram(records, charts_dir=CHARTS_DIR):
    """Save histogram of sales values up to 1000 USD (95.3% of rows)."""
    sales_values = [row["sales"] for row in records if row["sales"] <= 1000]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(sales_values, bins=25, color="#4a89aa", edgecolor="white")
    ax.set_title("Распределение выручки по позициям (до 1000 USD)")
    ax.set_xlabel("Выручка по позиции, USD")
    ax.set_ylabel("Количество позиций")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.savefig(charts_dir / "sales_histogram.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_sales_vs_profit(records, charts_dir=CHARTS_DIR):
    """Save scatter plot comparing sales and profit."""
    sales_values = [row["sales"] for row in records]
    profit_values = [row["profit"] for row in records]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.scatter(sales_values, profit_values, alpha=0.4, s=16, color="#2b5c8f")
    ax.axhline(0, color="#c0392b", linestyle="--", linewidth=1)
    ax.set_title("Зависимость прибыли от суммы продажи")
    ax.set_xlabel("Выручка по позиции, USD")
    ax.set_ylabel("Прибыль, USD")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.savefig(charts_dir / "sales_vs_profit.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def build_charts(records, charts_dir=CHARTS_DIR):
    """Generate and save all Matplotlib charts."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    plot_monthly_sales(records, charts_dir)
    plot_by_category(records, charts_dir)
    plot_sales_histogram(records, charts_dir)
    plot_sales_vs_profit(records, charts_dir)


def main():
    records = load_records()
    answers_text = build_answers_text(records)
    print(answers_text)
    save_answers(answers_text)
    run_numpy_analysis(records)
    build_charts(records)


if __name__ == "__main__":
    main()

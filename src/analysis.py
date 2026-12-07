from pathlib import Path

import numpy as np

from load_data import load_records


RESULTS_PATH = Path(__file__).resolve().parent.parent / "results" / "answers.txt"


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


def main():
    records = load_records()
    answers_text = build_answers_text(records)
    print(answers_text)
    save_answers(answers_text)
    run_numpy_analysis(records)


if __name__ == "__main__":
    main()

from pathlib import Path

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


def main():
    records = load_records()
    print(f"Строк в файле: {count_rows(records)}")
    print(f"Общая выручка: {total_sales(records):.2f} USD")
    print(f"Средняя выручка по строке: {average_sales(records):.2f} USD")
    best_cat, best_val = top_category(records)
    print(f"Самая доходная категория: {best_cat} ({best_val:.2f} USD)")


if __name__ == "__main__":
    main()

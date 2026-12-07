import csv
from pathlib import Path


DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "source.csv"


def load_records(csv_path=DEFAULT_DATA_PATH):
    """Read the Superstore CSV file and convert numeric fields."""
    records = []
    with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            order_date = row["Order Date"].strip()
            year_str, month_str, _ = order_date.split("-")
            records.append(
                {
                    "order_id": row["Order ID"].strip(),
                    "order_date": order_date,
                    "year": int(year_str),
                    "month": int(month_str),
                    "year_month": f"{year_str}-{month_str}",
                    "city": row["City"].strip(),
                    "state": row["State"].strip(),
                    "region": row["Region"].strip(),
                    "category": row["Category"].strip(),
                    "sub_category": row["Sub-Category"].strip(),
                    "sales": float(row["Sales"]),
                    "quantity": int(row["Quantity"]),
                    "discount": float(row["Discount"]),
                    "profit": float(row["Profit"]),
                }
            )
    return records


if __name__ == "__main__":
    data = load_records()
    print(f"Loaded rows: {len(data)}")
    print("First row:", data[0])

#!/usr/bin/env python3
"""Clean a messy sales CSV and write a report of every fix.

Standard library only, so it runs anywhere Python 3.8+ is installed.

Usage:
    python3 clean_sales.py sample_sales_raw.csv
    python3 clean_sales.py sample_sales_raw.csv --out clean.csv --report report.md
"""

import argparse
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

COLUMNS = ["order_id", "order_date", "customer_name", "city",
           "product", "quantity", "unit_price"]
OUT_COLUMNS = COLUMNS + ["review_flag"]

TEXT_COLUMNS = ("order_id", "customer_name", "city", "product")

# Accepted date layouts. Slashed dates are read day-first (dd/mm/yyyy).
DATE_FORMATS = (
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%d/%m/%y",
    "%d.%m.%Y",
    "%b %d, %Y",
    "%d %b %Y",
    "%d %B %Y",
    "%B %d, %Y",
)

# Every spelling seen in the source data, mapped to one canonical name.
CITY_ALIASES = {
    "cairo": "Cairo",
    "cairo city": "Cairo",
    "القاهرة": "Cairo",
    "giza": "Giza",
    "gize": "Giza",
    "الجيزة": "Giza",
    "alexandria": "Alexandria",
    "alex": "Alexandria",
    "الاسكندرية": "Alexandria",
    "tanta": "Tanta",
    "طنطا": "Tanta",
    "mansoura": "Mansoura",
    "el mansoura": "Mansoura",
    "المنصورة": "Mansoura",
    "aswan": "Aswan",
    "اسوان": "Aswan",
}

CURRENCY_NOISE = re.compile(r"[$€£]|EGP|USD|LE\b", re.IGNORECASE)


def squeeze(value):
    """Trim the ends and collapse runs of spaces inside the text."""
    return re.sub(r"\s+", " ", value).strip()


def parse_date(value):
    """Return an ISO date string, or None when no known layout matches."""
    text = squeeze(value)
    if not text:
        return None
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def parse_number(value):
    """Turn '1,200', ' 12 ', '$1,250.00', '12.0' into a float, or None."""
    text = squeeze(value)
    if not text:
        return None
    text = CURRENCY_NOISE.sub("", text).replace(",", "").strip()
    try:
        return float(text)
    except ValueError:
        return None


def format_price(value):
    return "%.2f" % value


def format_quantity(value):
    return str(int(value)) if float(value).is_integer() else ("%.3f" % value).rstrip("0").rstrip(".")


def clean_rows(raw_rows):
    """Clean parsed rows. Returns (clean rows, stats dict)."""
    stats = {
        "raw_rows": len(raw_rows),
        "empty_rows_removed": 0,
        "duplicate_rows_removed": 0,
        "whitespace_fixed": 0,
        "numbers_converted": 0,
        "dates_normalized": 0,
        "cities_standardized": 0,
        "negative_quantity_rows": 0,
        "zero_quantity_rows": 0,
        "unreadable_rows": 0,
        "bad_dates": 0,
        "bad_numbers": 0,
        "unknown_cities": [],
    }

    # 1. Drop rows where every cell is blank.
    kept = []
    for row in raw_rows:
        if not any(squeeze(cell) for cell in row):
            stats["empty_rows_removed"] += 1
            continue
        kept.append(row)

    # 2. Drop exact duplicate rows, comparing the values as they arrived.
    seen = set()
    unique = []
    for row in kept:
        key = tuple(row)
        if key in seen:
            stats["duplicate_rows_removed"] += 1
            continue
        seen.add(key)
        unique.append(row)

    clean = []
    for row in unique:
        row = list(row) + [""] * (len(COLUMNS) - len(row))
        record = dict(zip(COLUMNS, row[:len(COLUMNS)]))

        # 3. Whitespace: trim and collapse inside text fields.
        for column in TEXT_COLUMNS:
            original = record[column]
            tidied = squeeze(original)
            if tidied != original:
                stats["whitespace_fixed"] += 1
            record[column] = tidied

        # 4. Dates in several layouts become ISO yyyy-mm-dd.
        original = record["order_date"]
        parsed = parse_date(original)
        if parsed is None:
            stats["bad_dates"] += 1
            record["order_date"] = ""
        else:
            if parsed != squeeze(original):
                stats["dates_normalized"] += 1
            record["order_date"] = parsed

        # 5. Numbers stored as text become real numbers.
        raw_quantity = squeeze(record["quantity"])
        raw_price = squeeze(record["unit_price"])

        quantity = parse_number(raw_quantity)
        if quantity is None:
            stats["bad_numbers"] += 1
            quantity = 0.0
        price = parse_number(raw_price)
        if price is None:
            stats["bad_numbers"] += 1
            price = 0.0

        record["quantity"] = format_quantity(quantity)
        record["unit_price"] = format_price(price)
        if raw_quantity != record["quantity"]:
            stats["numbers_converted"] += 1
        if raw_price != record["unit_price"]:
            stats["numbers_converted"] += 1

        # 6. One spelling per city.
        key = squeeze(record["city"]).lower()
        canonical = CITY_ALIASES.get(key)
        if canonical is None:
            if record["city"]:
                stats["unknown_cities"].append(record["city"])
            canonical = squeeze(record["city"]).title()
        else:
            if canonical != record["city"]:
                stats["cities_standardized"] += 1
        record["city"] = canonical

        # 7. Quantities that cannot be true are kept, but flagged.
        flags = []
        if quantity < 0:
            flags.append("negative quantity")
            stats["negative_quantity_rows"] += 1
        elif quantity == 0:
            flags.append("zero quantity")
            stats["zero_quantity_rows"] += 1
        record["review_flag"] = "; ".join(flags)

        clean.append(record)

    return clean, stats


def write_clean_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUT_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def write_report(rows, stats, source, out_path, report_path):
    before = stats["raw_rows"]
    after = len(rows)
    lines = []
    lines.append("# Cleaning report\n")
    lines.append("Source file: `%s`  " % source)
    lines.append("Clean file: `%s`\n" % out_path)
    lines.append("## Row count\n")
    lines.append("| Step | Rows |")
    lines.append("| --- | --- |")
    lines.append("| Raw data rows read | %d |" % before)
    lines.append("| Empty rows removed | -%d |" % stats["empty_rows_removed"])
    lines.append("| Duplicate rows removed | -%d |" % stats["duplicate_rows_removed"])
    lines.append("| **Clean rows written** | **%d** |" % after)
    lines.append("")
    lines.append("## Fixes applied\n")
    lines.append("| Fix | Count |")
    lines.append("| --- | --- |")
    lines.append("| Cells with extra spaces trimmed | %d |" % stats["whitespace_fixed"])
    lines.append("| Numbers stored as text converted | %d |" % stats["numbers_converted"])
    lines.append("| Dates rewritten as yyyy-mm-dd | %d |" % stats["dates_normalized"])
    lines.append("| City names standardised | %d |" % stats["cities_standardized"])
    lines.append("| Rows flagged: negative quantity | %d |" % stats["negative_quantity_rows"])
    lines.append("| Rows flagged: zero quantity | %d |" % stats["zero_quantity_rows"])
    lines.append("")
    if stats["bad_dates"] or stats["bad_numbers"]:
        lines.append("## Could not be parsed\n")
        lines.append("Unreadable dates: %d  " % stats["bad_dates"])
        lines.append("Unreadable numbers: %d\n" % stats["bad_numbers"])
    if stats["unknown_cities"]:
        lines.append("## City names with no mapping\n")
        lines.append(", ".join(sorted(set(stats["unknown_cities"]))) + "\n")
    lines.append("Rows with a negative or zero quantity are kept in the clean file "
                 "and marked in the `review_flag` column instead of being deleted, "
                 "so nothing disappears silently.\n")
    Path(report_path).write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Clean a messy sales CSV.")
    parser.add_argument("source", help="messy CSV to clean")
    parser.add_argument("--out", default="sample_sales_clean.csv", help="clean CSV to write")
    parser.add_argument("--report", default="cleaning_report.md", help="markdown report to write")
    args = parser.parse_args(argv)

    with open(args.source, newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration:
            sys.exit("The source file is empty.")
        if [h.strip().lower() for h in header] != COLUMNS:
            sys.exit("Unexpected columns: %s" % header)
        raw_rows = [row for row in reader]

    rows, stats = clean_rows(raw_rows)
    write_clean_csv(rows, args.out)
    write_report(rows, stats, args.source, args.out, args.report)

    print("raw rows:        %d" % stats["raw_rows"])
    print("empty removed:   %d" % stats["empty_rows_removed"])
    print("dupes removed:   %d" % stats["duplicate_rows_removed"])
    print("clean rows:      %d" % len(rows))
    print("report written:  %s" % args.report)


if __name__ == "__main__":
    main()

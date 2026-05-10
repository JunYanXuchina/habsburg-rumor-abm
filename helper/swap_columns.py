#!/usr/bin/env python3
"""
CSV column swapper utility.
Swaps the last two columns of a CSV file.
Usage: python swap_columns.py <input_csv_path>
"""

import csv
import os
import sys

def swap_last_two_columns(file_path):
    """Swap the last two columns of a CSV file and save as a new file."""
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows = list(reader)

    processed_rows = []
    for row in rows:
        if len(row) >= 6:
            new_row = row[:4] + [row[5], row[4]]
        elif len(row) == 5:
            new_row = row
        else:
            new_row = row
        processed_rows.append(new_row)

    new_file_path = file_path.replace('.csv', '_swapped.csv')
    with open(new_file_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerows(processed_rows)

    print(f"Done! Processed {len(rows)} rows.")
    print(f"New file: {new_file_path}")

    print("\nFirst 5 rows for verification:")
    for i in range(min(5, len(processed_rows))):
        print(f"Row {i+1}: {processed_rows[i]}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python swap_columns.py <input_csv_path>")
        sys.exit(1)
    swap_last_two_columns(sys.argv[1])

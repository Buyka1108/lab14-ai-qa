
import csv
import re
import sys


def check_data(filename):
    errors = []
    seen_emails = set()

    with open(filename, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    # DQ-01: Хэрэглэгчийн тоо шалгах
    if len(rows) != 20:
        errors.append(
            f"DQ-01: Expected 20 rows, got {len(rows)}"
        )

    for row_number, row in enumerate(rows, start=2):

        email = (row.get("email") or "").strip()

        # DQ-02: Давхардсан и-мэйл шалгах
        if email:
            if email in seen_emails:
                errors.append(
                    f"DQ-02: Row {row_number}: Duplicate email: {email}"
                )
            seen_emails.add(email)

        # DQ-03: И-мэйлийн формат шалгах
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            errors.append(
                f"DQ-03: Row {row_number}: Invalid email: {email}"
            )

        # DQ-04: Насны хязгаар шалгах
        try:
            age = int(row.get("age") or "")

            if not 0 < age < 120:
                errors.append(
                    f"DQ-04: Row {row_number}: Invalid age: {age}"
                )

        except ValueError:
            errors.append(
                f"DQ-04: Row {row_number}: Age must be an integer"
            )

        # DQ-05: Хоосон талбар шалгах
        for field in ["name", "email", "age", "country", "role"]:
            if not (row.get(field) or "").strip():
                errors.append(
                    f"DQ-05: Row {row_number}: Empty field: {field}"
                )

    print(f"File: {filename}")
    print("-" * 50)

    for error in errors:
        print(error)

    print("-" * 50)
    print(f"Total rows: {len(rows)}")
    print(f"Total errors: {len(errors)}")

    if not errors:
        print("PASS: All data quality checks passed.")
    else:
        print("FAIL: Data quality violations found.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 check_data.py <csv_file>")
        sys.exit(1)

    check_data(sys.argv[1])


#!/usr/bin/env python3

import csv
import re
import sys
from collections import Counter
from datetime import date


AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)

REQUIRED_FIELDS = (
    "staff_id", "lastname", "firstname",
    "unit_id", "unit_name", "job_title",
    "education", "email", "hire_date", "updated_at"
)

OPTIONAL_FIELDS = ("ext_phone", "room")

PLACEHOLDERS = {
    "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"
}

JOB_TITLES = {
    "Профессор",
    "Дэд профессор",
    "Ахлах багш",
    "Багш",
    "Туслах багш",
    "Мэргэжилтэн",
    "Ахлах мэргэжилтэн",
    "Нягтлан бодогч",
    "Номын санч",
    "Инженер",
    "Менежер"
}

EDUCATIONS = {
    "Бакалавр", "Магистр", "Доктор"
}


def load(path):
    with open(path, encoding="utf-8", newline="") as f:
        return [
            (n, r)
            for n, r in enumerate(csv.DictReader(f), start=2)
        ]


def is_missing(value):
    return (
        value is None
        or not value.strip()
        or value.strip().lower() in PLACEHOLDERS
    )


def parse_date(value):
    if not value or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value
    ):
        return None

    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# --------------------------------------------------
# 1. Uniqueness
# --------------------------------------------------

def check_uniqueness(rows):
    found = []
    seen = set()
    seen_ids = {}

    for n, r in rows:
        key = tuple(r.values())

        # U1: Яг ижил мөр
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))

        seen.add(key)

        staff_id = r.get("staff_id")
        person = (r.get("lastname"), r.get("firstname"))

        # U2: Нэг ID өөр хүнд олгогдсон
        if not is_missing(staff_id):
            if staff_id in seen_ids:
                if seen_ids[staff_id] != person:
                    found.append((n, "U2 staff_id зөрчил"))
            else:
                seen_ids[staff_id] = person

    return found


# --------------------------------------------------
# 2. Completeness
# --------------------------------------------------

def check_completeness(rows):
    found = []

    for n, r in rows:
        for field in REQUIRED_FIELDS + OPTIONAL_FIELDS:
            value = r.get(field)

            # C2: Орлуулагч утга
            if value is not None and (
                value.strip().lower() in PLACEHOLDERS
                or (value != "" and not value.strip())
            ):
                found.append(
                    (n, f"C2 орлуулагч утга: {field}")
                )

            # C1: Заавал бөглөх талбар хоосон
            elif field in REQUIRED_FIELDS and is_missing(value):
                found.append(
                    (n, f"C1 хоосон талбар: {field}")
                )

    return found


# --------------------------------------------------
# 3. Validity
# --------------------------------------------------

def check_validity(rows):
    found = []

    for n, r in rows:
        staff_id = r.get("staff_id")
        email = r.get("email")
        phone = r.get("ext_phone")
        room = r.get("room")
        hire_date = r.get("hire_date")
        updated_at = r.get("updated_at")

        # V1: Staff ID формат
        if not is_missing(staff_id):
            if not re.fullmatch(r"S[0-9]{5}", staff_id):
                found.append((n, "V1 staff_id формат"))

        # V2: Яг нэг зөв форматтай и-мэйл
        if not is_missing(email):
            if not re.fullmatch(
                r"[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+",
                email
            ):
                found.append((n, "V2 email формат"))

        # V3: Дотоод утас 4 орон
        if not is_missing(phone):
            if not re.fullmatch(r"[0-9]{4}", phone):
                found.append((n, "V3 ext_phone формат"))

        # V4: Өрөөний дугаар
        if not is_missing(room):
            if not re.fullmatch(
                r"[0-9]{3}[а-яёөү]?", room
            ):
                found.append((n, "V4 room формат"))

        # V5: Ажилд орсон огноо
        if not is_missing(hire_date):
            parsed = parse_date(hire_date)

            if parsed is None or parsed > AS_OF:
                found.append((n, "V5 hire_date зөрчил"))

        # V6: Шинэчилсэн огнооны формат
        if not is_missing(updated_at):
            if parse_date(updated_at) is None:
                found.append((n, "V6 updated_at формат"))

    return found


# --------------------------------------------------
# 4. Consistency
# --------------------------------------------------

def check_consistency(rows):
    found = []

    for n, r in rows:
        for field in ("lastname", "firstname"):
            value = r.get(field)

            if is_missing(value):
                continue

            # S1: Кирилл бус тэмдэгт
            without_spaces = re.sub(r"\s", "", value)

            if not re.fullmatch(
                r"[А-Яа-яЁёӨөҮү-]+", without_spaces
            ):
                found.append(
                    (n, f"S1 кирилл бус тэмдэгт: {field}")
                )

            # S2: Илүү зай
            if re.search(r"\s", value):
                found.append(
                    (n, f"S2 илүү зай: {field}")
                )

        # S3: Албан тушаалын ангилал
        job_title = r.get("job_title")

        if not is_missing(job_title):
            if job_title not in JOB_TITLES:
                found.append((n, "S3 job_title ангилал"))

        # S4: Боловсролын ангилал
        education = r.get("education")

        if not is_missing(education):
            if education not in EDUCATIONS:
                found.append((n, "S4 education ангилал"))

    return found


# --------------------------------------------------
# 5. Accuracy
# --------------------------------------------------

def check_accuracy(rows, units):
    found = []

    for n, r in rows:
        unit_id = r.get("unit_id")
        unit_name = r.get("unit_name")

        if is_missing(unit_id):
            continue

        # A1: Лавлахад байхгүй ID
        if unit_id not in units:
            found.append((n, "A1 unit_id лавлахад байхгүй"))

        # A2: Лавлах нэртэй таарахгүй
        elif not is_missing(unit_name):
            if unit_name != units[unit_id]:
                found.append((n, "A2 unit_name зөрчил"))

    return found


# --------------------------------------------------
# 6. Timeliness
# --------------------------------------------------

def check_timeliness(rows):
    found = []

    for n, r in rows:
        value = r.get("updated_at")

        if is_missing(value):
            continue

        updated = parse_date(value)

        # T1: Хоёр жилээс илүү хуучирсан
        if updated is not None and updated < STALE_BEFORE:
            found.append((n, "T1 хуучирсан бичлэг"))

    return found


# --------------------------------------------------
# 7. De-identification
# --------------------------------------------------

def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    keys = [
        tuple(r.get(field) for field in qi)
        for _, r in rows
    ]

    counts = Counter(keys)

    return [
        n
        for (n, _), key in zip(rows, keys)
        if counts[key] == 1
    ]


# --------------------------------------------------
# Үндсэн ажиллуулах хэсэг
# --------------------------------------------------

DIMENSIONS = [
    ("Uniqueness", check_uniqueness),
    ("Completeness", check_completeness),
    ("Validity", check_validity),
    ("Consistency", check_consistency),
    ("Accuracy", check_accuracy),
    ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)

    units = {
        r["unit_id"]: r["unit_name"]
        for _, r in load(units_path)
    }

    total, summary = len(rows), {}

    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)

        print(f"\n== {dim} ==")

        for n, why in found:
            print(f"  Мөр {n}: {why}")

        summary[dim] = len({n for n, _ in found})

    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")

    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(
            f"{dim:<14}{b:>15}"
            f"{100 * (total - b) / total:>8.1f}%"
        )

    print(
        "\nk-anonymity (unit_id, job_title, education): "
        f"ганц таарах (k=1) мөр — {len(k_anonymity(rows))}"
    )

    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(
            "Хэрэглээ: python3 check_staff.py staff.csv units.csv"
        )

    run(sys.argv[1], sys.argv[2])

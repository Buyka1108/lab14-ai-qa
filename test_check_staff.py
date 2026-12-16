
import pytest

from check_staff import (
    check_uniqueness,
    check_completeness,
    check_validity,
    check_consistency,
    check_accuracy,
    check_timeliness,
    k_anonymity,
)


def row(**kw):
    base = {
        "staff_id": "S10001",
        "lastname": "Бат",
        "firstname": "Болд",
        "unit_id": "U01",
        "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш",
        "education": "Магистр",
        "email": "bold.b@example.edu",
        "ext_phone": "1234",
        "room": "304",
        "hire_date": "2015-09-01",
        "updated_at": "2026-03-01",
    }

    base.update(kw)
    return base


def rows_of(*dicts):
    return [
        (n, d)
        for n, d in enumerate(dicts, start=2)
    ]


def has_rule(found, number, rule):
    return any(
        n == number and reason.split()[0] == rule
        for n, reason in found
    )


UNITS = {
    "U01": "Компьютерийн ухааны тэнхим",
    "U02": "Программ хангамжийн тэнхим",
}


# ==========================================
# 1. Uniqueness
# ==========================================

def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(
        row(),
        row(
            staff_id="S10002",
            firstname="Сүх",
            email="sukh.b@example.edu"
        )
    )
    assert check_uniqueness(rows) == []


def test_u2_conflicting_staff_id():
    rows = rows_of(
        row(),
        row(firstname="Сүх")
    )
    assert has_rule(check_uniqueness(rows), 3, "U2")


def test_u2_same_person_not_conflicting():
    rows = rows_of(
        row(),
        row(room="305")
    )
    assert check_uniqueness(rows) == []


# ==========================================
# 2. Completeness
# ==========================================

def test_c1_required_email_missing():
    rows = rows_of(row(email=""))
    assert has_rule(check_completeness(rows), 2, "C1")


@pytest.mark.parametrize(
    "value",
    ["-", "0", " ", "мэдээлэл байхгүй", "мэдээлэл байхгvй"]
)
def test_c2_placeholder(value):
    rows = rows_of(row(room=value))
    assert has_rule(check_completeness(rows), 2, "C2")


def test_completeness_clean():
    assert check_completeness(rows_of(row())) == []


def test_optional_fields_can_be_empty():
    rows = rows_of(row(ext_phone="", room=""))
    assert check_completeness(rows) == []


# ==========================================
# 3. Validity
# ==========================================

@pytest.mark.parametrize(
    "field,value,rule",
    [
        ("staff_id", "S1234", "V1"),
        ("staff_id", "X12345", "V1"),
        ("email", "bold.example.edu", "V2"),
        ("email", "bold@example", "V2"),
        ("email", "bold@@example.edu", "V2"),
        (
            "email",
            "a@example.edu;b@example.edu",
            "V2"
        ),
        ("ext_phone", "123", "V3"),
        ("ext_phone", "12A4", "V3"),
        ("room", "30", "V4"),
        ("room", "304a", "V4"),
        ("hire_date", "2026-09-02", "V5"),
        ("hire_date", "2025-02-30", "V5"),
        ("hire_date", "01/09/2025", "V5"),
        ("updated_at", "2026-13-01", "V6"),
        ("updated_at", "2026-9-1", "V6"),
    ]
)
def test_validity_invalid_values(field, value, rule):
    rows = rows_of(row(**{field: value}))
    assert has_rule(check_validity(rows), 2, rule)


def test_validity_clean():
    assert check_validity(rows_of(row())) == []


def test_validity_boundary_hire_date():
    rows = rows_of(row(hire_date="2026-09-01"))
    assert check_validity(rows) == []


def test_validity_valid_cyrillic_room():
    rows = rows_of(row(room="321а"))
    assert check_validity(rows) == []


def test_missing_values_not_counted_as_validity():
    rows = rows_of(
        row(
            email="",
            ext_phone="0",
            room="мэдээлэл байхгvй"
        )
    )
    assert check_validity(rows) == []


# ==========================================
# 4. Consistency
# ==========================================

@pytest.mark.parametrize(
    "field,value,rule",
    [
        ("firstname", "Tэмүүлэн", "S1"),
        ("lastname", "Эpдэнэ", "S1"),
        ("firstname", "Жaргал", "S1"),
        ("firstname", " Болд", "S2"),
        ("lastname", "Бат ", "S2"),
        ("firstname", "Бат  Болд", "S2"),
        ("job_title", "Developer", "S3"),
        ("education", "MSc", "S4"),
        ("education", "магистр", "S4"),
        ("education", "Магистр ", "S4"),
    ]
)
def test_consistency_invalid_values(field, value, rule):
    rows = rows_of(row(**{field: value}))
    assert has_rule(check_consistency(rows), 2, rule)


def test_consistency_clean():
    assert check_consistency(rows_of(row())) == []


def test_consistency_valid_hyphenated_name():
    rows = rows_of(row(firstname="Бат-Эрдэнэ"))
    assert check_consistency(rows) == []


# ==========================================
# 5. Accuracy
# ==========================================

def test_a1_unknown_unit_id():
    rows = rows_of(row(unit_id="U99"))
    assert has_rule(check_accuracy(rows, UNITS), 2, "A1")


def test_a2_unit_name_mismatch():
    rows = rows_of(
        row(unit_name="Программ хангамжийн тэнхим")
    )
    assert has_rule(check_accuracy(rows, UNITS), 2, "A2")


def test_accuracy_clean():
    assert check_accuracy(rows_of(row()), UNITS) == []


def test_accuracy_exact_name_required():
    rows = rows_of(
        row(unit_name="Компьютерийн ухааны тэнхим ")
    )
    assert has_rule(check_accuracy(rows, UNITS), 2, "A2")


# ==========================================
# 6. Timeliness
# ==========================================

def test_timeliness_stale():
    rows = rows_of(row(updated_at="2024-08-31"))
    assert has_rule(check_timeliness(rows), 2, "T1")


def test_timeliness_boundary():
    rows = rows_of(row(updated_at="2024-09-01"))
    assert check_timeliness(rows) == []


def test_timeliness_after_boundary():
    rows = rows_of(row(updated_at="2024-09-02"))
    assert check_timeliness(rows) == []


def test_timeliness_clean():
    assert check_timeliness(rows_of(row())) == []


def test_invalid_date_not_counted_as_stale():
    rows = rows_of(row(updated_at="invalid"))
    assert check_timeliness(rows) == []


# ==========================================
# 7. k-anonymity
# ==========================================

def test_k_anonymity_unique_combination():
    rows = rows_of(
        row(),
        row(staff_id="S10002"),
        row(staff_id="S10003", education="Доктор")
    )
    assert k_anonymity(rows) == [4]


def test_k_anonymity_no_unique_combination():
    rows = rows_of(
        row(),
        row(staff_id="S10002")
    )
    assert k_anonymity(rows) == []


def test_k_anonymity_single_row():
    assert k_anonymity(rows_of(row())) == [2]

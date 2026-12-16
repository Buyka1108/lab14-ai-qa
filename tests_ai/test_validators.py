"""
validators.py модулийн нэгжийн тестүүд.

Хүлээгдэх үр дүнг ЗӨВХӨН спецификациас гаргасан. Хэрэгжүүлэлтээс гаргаагүй.
Параметр бүрийн дээрх тайлбар нь хүлээгдэх үр дүнгийн үндэслэл.
Ш1..Ш4 = is_valid_email функцийн 1..4-р шаардлага.

Ажиллуулах:  pytest -v test_validators.py
"""

import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------------------
# is_valid_email: POSITIVE
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        # Ш1-Ш4 бүгд биелсэн энгийн хаяг (спецификацийн b.co жишээ)
        pytest.param("a@b.co", id="minimal"),
        # '@'-ийн өмнөх '.' хориглогдоогүй, бусад шаардлага биелсэн
        pytest.param("user.name@example.com", id="dot-in-local"),
        # Ш2 "дор хаяж нэг" цэг гэсэн тул олон цэг зөвшөөрөгдөнө
        pytest.param("user@mail.example.co", id="several-dots"),
        # Ш3 хоосон биш байхыг л шаарддаг: 1 тэмдэгт хангалттай
        pytest.param("x@example.org", id="one-char-local"),
        # mytest.com нь test.com-оос өөр домэйн тул Ш4 хамаарахгүй
        pytest.param("a@mytest.com", id="mytest-is-another-domain"),
        # test.co нь test.com биш
        pytest.param("a@test.co", id="test-co-is-another-domain"),
        # Ш4 домэйнд хамаарна. '@'-ийн өмнөх "test.com" хамаагүй
        pytest.param("test.com@example.org", id="testcom-in-local"),
    ],
)
def test_email_valid(email):
    assert is_valid_email(email) is True


# ---------------------------------------------------------------------------
# is_valid_email: Ш1 - '@' яг нэг байх
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        # '@' огт байхгүй (0 ширхэг)
        pytest.param("ab.co", id="no-at"),
        # Хоосон мөрөнд '@' байхгүй
        pytest.param("", id="empty-string"),
        # Зэрэгцээ 2 '@' (зааг: 1-ээс нэгээр их)
        pytest.param("a@@b.co", id="double-at"),
        # Тусдаа байрласан 2 '@'
        pytest.param("a@b@c.co", id="two-separated-at"),
        # Төгсгөлд илүү '@'
        pytest.param("a@b.co@", id="trailing-at"),
    ],
)
def test_email_requires_exactly_one_at(email):
    assert is_valid_email(email) is False


# ---------------------------------------------------------------------------
# is_valid_email: Ш2 - '@'-ийн дараах хэсэгт '.' байх
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        # Домэйнд цэг байхгүй
        pytest.param("a@b", id="domain-without-dot"),
        # Цэг зөвхөн '@'-ийн өмнө байгаа нь тооцогдохгүй
        pytest.param("first.last@com", id="dot-only-before-at"),
        # '@'-ийн дараах хэсэг хоосон тул цэг байхгүй
        pytest.param("a@", id="empty-domain"),
    ],
)
def test_email_requires_dot_after_at(email):
    assert is_valid_email(email) is False


# ---------------------------------------------------------------------------
# is_valid_email: Ш3 - '@'-ийн өмнөх хэсэг хоосон биш байх
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        # Домэйн зөв боловч өмнөх хэсэг хоосон
        pytest.param("@b.co", id="empty-local"),
        # Зөвхөн '@': өмнөх хэсэг хоосон, домэйнд цэг ч алга
        pytest.param("@", id="only-at"),
    ],
)
def test_email_requires_non_empty_local_part(email):
    assert is_valid_email(email) is False


# ---------------------------------------------------------------------------
# is_valid_email: Ш4 - test.com домэйныг хүлээж авахгүй
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        # Бусад бүх шаардлага биелсэн ч домэйн нь test.com
        pytest.param("a@test.com", id="test-com"),
        # '@'-ийн өмнөх хэсэг ямар байхаас үл хамаарна
        pytest.param("user.name@test.com", id="test-com-dotted-local"),
    ],
)
def test_email_rejects_test_com(email):
    assert is_valid_email(email) is False


# ---------------------------------------------------------------------------
# password_strength: урт < 8 -> 'weak' (агуулгаас үл хамаарна)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "pw",
    [
        # Урт 0 < 8
        pytest.param("", id="len0"),
        # Урт 1 < 8
        pytest.param("a", id="len1"),
        # Зааг 7: зөвхөн үсэг
        pytest.param("abcdefg", id="len7-letters"),
        # Зааг 7: зөвхөн тоо
        pytest.param("1234567", id="len7-digits"),
        # Зааг 7: үсэг+тоо байсан ч урт хүрэхгүй
        pytest.param("abcdef1", id="len7-mixed"),
        # Зааг 7: зөвхөн тусгай тэмдэгт
        pytest.param("!@#$%^&", id="len7-symbols"),
    ],
)
def test_password_weak(pw):
    assert password_strength(pw) == "weak"


# ---------------------------------------------------------------------------
# password_strength: урт >= 8, тоо эсвэл үсэг дутуу -> 'medium'
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "pw",
    [
        # Зааг 8: тоо дутуу
        pytest.param("abcdefgh", id="len8-letters"),
        # Зааг 8: үсэг дутуу
        pytest.param("12345678", id="len8-digits"),
        # 9: тоо дутуу
        pytest.param("abcdefghi", id="len9-letters"),
        # 9: үсэг дутуу
        pytest.param("123456789", id="len9-digits"),
        # Үсэг ба тусгай тэмдэгт: тоо дутуу
        pytest.param("abcd!@#$", id="len8-letters-symbols"),
        # Тоо ба тусгай тэмдэгт: үсэг дутуу
        pytest.param("1234!@#$", id="len8-digits-symbols"),
        # Хоёулаа дутуу: 'strong' биш, урт >= 8 тул 'weak' ч биш
        pytest.param("!@#$%^&*", id="len8-symbols-only"),
    ],
)
def test_password_medium(pw):
    assert password_strength(pw) == "medium"


# ---------------------------------------------------------------------------
# password_strength: урт >= 8, тоо БА үсэг -> 'strong'
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "pw",
    [
        # Зааг 8: нэг тоо (доод хязгаар)
        pytest.param("abcdefg1", id="len8-one-digit"),
        # Зааг 8: нэг үсэг (доод хязгаар)
        pytest.param("1234567a", id="len8-one-letter"),
        # Тоо эхэнд: байрлал нөлөөлөхгүй
        pytest.param("1abcdefg", id="len8-digit-first"),
        # Том үсэг мөн үсэг
        pytest.param("ABCDEFG1", id="len8-uppercase"),
        # 9 тэмдэгт
        pytest.param("abcdefgh1", id="len9-mixed"),
        # Тусгай тэмдэгт нэмэгдсэн ч тоо, үсэг хоёулаа бий
        pytest.param("abc123!@#", id="len9-with-symbols"),
        # Дээд хязгаар заагаагүй тул урт нууц үг strong хэвээр
        pytest.param("a1" * 50, id="len100"),
    ],
)
def test_password_strong(pw):
    assert password_strength(pw) == "strong"
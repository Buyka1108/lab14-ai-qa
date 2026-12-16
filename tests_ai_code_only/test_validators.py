"""is_valid_email болон password_strength функцийн нэгжийн тестүүд.

Хүлээгдэх утгууд нь одоогийн хэрэгжүүлэлтийн зан төлөвийг тусгана
(characterization тест). Энэ нь и-мэйл стандартын шаардлага биш.
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------------------
# is_valid_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "email",
    [
        pytest.param("user@example.com", id="ordinary"),
        pytest.param("first.last+tag@mail.example.mn", id="dots-plus-subdomain"),
        pytest.param("хэрэглэгч@жишээ.мон", id="cyrillic"),
    ],
)
def test_email_positive(email):
    assert is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("", id="empty"),
        pytest.param("   ", id="spaces-only"),
        pytest.param("userexample.com", id="no-at"),
        pytest.param("user＠example.com", id="fullwidth-at"),
        pytest.param("user@test.com", id="blocked-domain"),
        pytest.param("@test.com", id="blocked-suffix-only"),
        pytest.param("a@b@test.com", id="two-at-blocked-suffix"),
    ],
)
def test_email_negative(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("user@TEST.com", id="uppercase-domain"),
        pytest.param("user@Test.Com", id="mixed-case-domain"),
        pytest.param("user@test.com ", id="trailing-space"),
        pytest.param("user@test.com\n", id="trailing-newline"),
        pytest.param("user@test.com.mn", id="suffix-extended"),
        pytest.param("user@test.co", id="one-char-shorter"),
        pytest.param("user@sub.test.com", id="subdomain"),
        pytest.param("user@mytest.com", id="similar-domain"),
    ],
)
def test_email_blocked_suffix_boundary(email):
    """Зөвхөн яг '@test.com'-оор төгссөн мөрийг хориглоно."""
    assert is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("@", id="at-only"),
        pytest.param("user@", id="no-domain"),
        pytest.param("@example.com", id="no-local-part"),
        pytest.param("a@@b", id="double-at"),
        pytest.param("us er@exa mple.com", id="inner-spaces"),
        pytest.param("a" * 10_000 + "@example.com", id="very-long"),
    ],
)
def test_email_malformed_but_accepted(email):
    """Формат буруу ч код '@' байгаа эсэхийг л шалгадаг тул True."""
    assert is_valid_email(email) is True


@pytest.mark.parametrize(
    "value, error",
    [
        pytest.param(None, TypeError, id="none"),
        pytest.param(123, TypeError, id="int"),
        pytest.param(["@"], AttributeError, id="list-with-at"),
    ],
)
def test_email_invalid_type(value, error):
    with pytest.raises(error):
        is_valid_email(value)


# ---------------------------------------------------------------------------
# password_strength
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "pw, expected",
    [
        # Уртын хил: 7 / 8 / 9
        pytest.param("abcdef1", "weak", id="len7-mixed"),
        pytest.param("abcdefg1", "strong", id="len8-mixed"),
        pytest.param("abcdefgh1", "strong", id="len9-mixed"),
        pytest.param("abcdefg", "weak", id="len7-alpha"),
        pytest.param("abcdefgh", "medium", id="len8-alpha"),
        pytest.param("1234567", "weak", id="len7-digits"),
        pytest.param("12345678", "medium", id="len8-digits"),
    ],
)
def test_password_length_boundary(pw, expected):
    assert password_strength(pw) == expected


@pytest.mark.parametrize(
    "pw, expected",
    [
        pytest.param("", "weak", id="empty"),
        pytest.param("a1!", "weak", id="short-all-classes"),
        pytest.param("Passw0rd", "strong", id="letters-digit"),
        pytest.param("P@ssw0rd!", "strong", id="with-symbols"),
        pytest.param("password", "medium", id="letters-only"),
        pytest.param("987654321", "medium", id="digits-only"),
        pytest.param("!@#$%^&*", "medium", id="symbols-only"),
        pytest.param("abcd!@#$", "medium", id="letters-symbols"),
        pytest.param("1234!@#$", "medium", id="digits-symbols"),
        pytest.param(" " * 8, "medium", id="spaces-only"),
        pytest.param("a" * 10_000 + "1", "strong", id="very-long"),
    ],
)
def test_password_character_classes(pw, expected):
    assert password_strength(pw) == expected


@pytest.mark.parametrize(
    "pw, expected",
    [
        pytest.param("нууцүгэ1", "strong", id="cyrillic-digit"),
        pytest.param("abcdefg²", "strong", id="superscript-is-digit"),
        pytest.param("abcdefg½", "medium", id="fraction-not-digit"),
        pytest.param("abcdefg٣", "strong", id="arabic-indic-digit"),
        pytest.param("密码密码密码密1", "strong", id="cjk-is-alpha"),
        pytest.param("🙂" * 8, "medium", id="emoji"),
    ],
)
def test_password_unicode(pw, expected):
    assert password_strength(pw) == expected


@pytest.mark.parametrize(
    "value",
    [
        pytest.param(None, id="none"),
        pytest.param(12345678, id="int"),
        pytest.param(3.14, id="float"),
    ],
)
def test_password_invalid_type(value):
    with pytest.raises(TypeError):
        password_strength(value)
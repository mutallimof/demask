import pytest

from demask import find, is_valid_kvnr, mask

VALID = "A123456780"


def test_valid_kvnr_passes_check():
    assert is_valid_kvnr(VALID)


def test_wrong_check_digit_fails():
    assert not is_valid_kvnr("A123456781")


def test_lowercase_letter_fails():
    assert not is_valid_kvnr("a123456780")


def test_finds_kvnr_in_letter():
    text = "Versichertennummer: " + VALID + ", DAK-Gesundheit"
    [f] = find(text)
    assert f.kind == "KVNR"
    assert text[f.start:f.end] == VALID


def test_ignores_kvnr_glued_to_other_text():
    assert find("XA123456780") == []


@pytest.mark.parametrize("number", ["1123456787", "2123456783", "3123456789", "0123456780"])
def test_finds_kvnr_with_misread_letter(number):
    # OCR read I, Z, J or O as a digit
    [f] = find("Versichertennummer: " + number)
    assert f.kind == "KVNR"


def test_ignores_ten_digits_with_wrong_check_digit():
    assert find("Kundennummer: 1123456788") == []


def test_finds_kvnr_in_groups():
    text = "Versicherten-Nr. A 123 456 780, Zeichen A 123 456 780-4122"
    assert mask(text) == "Versicherten-Nr. [KVNR], Zeichen [KVNR]-4122"


def test_ignores_groups_with_wrong_check_digit():
    assert find("Artikel A 123 456 781") == []

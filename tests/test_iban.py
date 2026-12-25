import pytest

from demask import find, is_valid_iban, mask

VALID = "DE89370400440532013000"
VALID_SPACED = "DE89 3704 0044 0532 0130 00"


def test_valid_iban_passes_check():
    assert is_valid_iban(VALID)


def test_one_wrong_digit_fails_check():
    assert not is_valid_iban("DE89370400440532013001")


def test_finds_compact_iban_with_position():
    text = "Bitte zahlen Sie auf " + VALID + " ein."
    [f] = find(text)
    assert f.kind == "IBAN"
    assert text[f.start:f.end] == VALID


def test_finds_iban_with_spaces():
    [f] = find("IBAN: " + VALID_SPACED)
    assert f.text == VALID_SPACED


def test_hides_iban_with_wrong_check_digits():
    # probably one misread digit: still private
    assert mask("IBAN: DE89370400440532013001") == "IBAN: [IBAN]"


def test_ignores_number_that_only_looks_similar():
    assert find("Kundennummer DE12 3456") == []


def test_finds_iban_across_two_lines():
    text = "IBAN: DE89 3704 0044\n0532 0130 00"
    assert mask(text) == "IBAN: [IBAN]"


@pytest.mark.parametrize("misread", ["DES59923308678682809299", "DESA2970851 16716452002"])
def test_hides_misread_iban(misread):
    # real OCR output: an extra S, and letters instead of digits
    assert mask("Konto " + misread + " ab.") == "Konto [IBAN] ab."


@pytest.mark.parametrize("number", ["DE123456789", "DE98ZZZ09999999999"])
def test_company_numbers_stay_visible(number):
    # VAT number (USt-IdNr.) and creditor ID (Gläubiger-ID)
    assert find("Nummer: " + number) == []


def test_text_in_capitals_is_not_an_iban():
    assert find("DER BETRAG IST BIS ZUM MONATSENDE ZU ZAHLEN") == []

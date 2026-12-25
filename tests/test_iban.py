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


def test_ignores_iban_with_wrong_check_digits():
    assert find("IBAN: DE89370400440532013001") == []


def test_ignores_number_that_only_looks_similar():
    assert find("Kundennummer DE12 3456") == []


def test_finds_iban_across_two_lines():
    text = "IBAN: DE89 3704 0044\n0532 0130 00"
    assert mask(text) == "IBAN: [IBAN]"

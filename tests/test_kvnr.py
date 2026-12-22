from demask import find, is_valid_kvnr

# A123456780 is a sample number with a correct check digit, not a real person's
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
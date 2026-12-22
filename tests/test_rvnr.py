from demask import find, is_valid_rvnr

VALID = "15070649C103"
VALID_SPACED = "15 070649 C 103"


def test_valid_rvnr_passes_check():
    assert is_valid_rvnr(VALID)


def test_spaced_rvnr_passes_check():
    assert is_valid_rvnr(VALID_SPACED)


def test_wrong_check_digit_fails():
    assert not is_valid_rvnr("15070649C104")


def test_impossible_birth_month_fails():
    # month 13 does not exist
    assert not is_valid_rvnr("15071349C103")


def test_finds_spaced_rvnr_in_letter():
    text = "Versicherungsnummer " + VALID_SPACED + " (Deutsche Rentenversicherung)"
    [f] = find(text)
    assert f.kind == "RVNR"
    assert text[f.start:f.end] == VALID_SPACED
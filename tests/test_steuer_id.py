from demask import find, is_valid_steuer_id

VALID = "86095742719"
VALID_SPACED = "86 095 742 719"


def test_valid_steuer_id_passes_check():
    assert is_valid_steuer_id(VALID)


def test_wrong_check_digit_fails():
    assert not is_valid_steuer_id("86095742718")


def test_leading_zero_fails():
    assert not is_valid_steuer_id("06095742719")


def test_no_repeated_digit_fails():
    assert not is_valid_steuer_id("12345678903")


def test_finds_spaced_steuer_id_in_letter():
    text = "Ihre Steuer-ID: " + VALID_SPACED + "."
    [f] = find(text)
    assert f.kind == "STEUER_ID"
    assert text[f.start:f.end] == VALID_SPACED


def test_ignores_random_eleven_digits():
    assert find("Bestellnummer 12345678903") == []


def test_finds_iban_and_steuer_id_in_order():
    text = "ID 86095742719, IBAN DE89370400440532013000"
    kinds = [f.kind for f in find(text)]
    assert kinds == ["STEUER_ID", "IBAN"]

def test_digit_three_times_apart_is_allowed():
    # "1" appears 3 times (positions 0, 1, 3), but not 3 in a row
    assert is_valid_steuer_id("11213456783")


def test_digit_three_times_in_a_row_fails():
    # "111" at the start breaks the rule, even though the check digit is correct
    assert not is_valid_steuer_id("11123456786")
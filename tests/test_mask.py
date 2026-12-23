from demask import mask


def test_mask_returns_text_unchanged():
    assert mask("hello") == "hello"


def test_masks_one_iban():
    assert mask("IBAN: DE89370400440532013000.") == "IBAN: [IBAN]."


def test_masks_several_kinds_in_a_letter():
    letter = (
        "Sehr geehrte Frau Becker,\n"
        "bitte überweisen Sie den Betrag auf DE89 3704 0044 0532 0130 00.\n"
        "Rückfragen: 0931/1234567 oder service@beispiel.de"
    )
    assert mask(letter) == (
        "Sehr geehrte Frau [NAME],\n"
        "bitte überweisen Sie den Betrag auf [IBAN].\n"
        "Rückfragen: [PHONE] oder [EMAIL]"
    )


def test_masking_twice_changes_nothing():
    text = "Herr Schneider, Steuer-ID 86095742719, Musterstraße 12, 97070 Würzburg"
    once = mask(text)
    assert mask(once) == once


def test_keep_leaves_named_text_visible():
    text = "Herr Schneider, IBAN DE89370400440532013000"
    assert mask(text, keep=("Schneider",)) == "Herr Schneider, IBAN [IBAN]"
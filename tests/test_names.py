import pytest
from demask import find, mask


def texts(text, kind):
    return [f.text for f in find(text) if f.kind == kind]


def test_name_after_herr():
    assert texts("Sehr geehrter Herr Schneider,", "NAME") == ["Schneider"]


def test_first_and_last_name_after_frau():
    assert texts("Frau Anna Becker wohnt hier.", "NAME") == ["Anna Becker"]


def test_title_is_not_part_of_the_name():
    assert texts("Herrn Dr. Weber", "NAME") == ["Weber"]


def test_double_surname():
    assert texts("Frau Müller-Lüdenscheidt", "NAME") == ["Müller-Lüdenscheidt"]


def test_sie_after_name_is_not_a_surname():
    assert texts("Herr Schmidt Sie haben", "NAME") == ["Schmidt"]


def test_street_with_house_number():
    assert texts("Musterstraße 12a, 97070 Würzburg", "STREET") == ["Musterstraße 12a"]


def test_short_form_str():
    assert texts("Hauptstr. 5", "STREET") == ["Hauptstr. 5"]


def test_two_word_street_is_missed_known_limit():
    # "Am Hof 3" has no street word; this test documents a known gap
    assert texts("Am Hof 3", "STREET") == []


def test_hyphenated_street_name():
    assert texts("Konrad-Adenauer-Straße 3", "STREET") == ["Konrad-Adenauer-Straße 3"]


def test_house_number_range():
    assert texts("Drubinstraße 47-26", "STREET") == ["Drubinstraße 47-26"]


def test_house_number_with_slash():
    assert texts("Oswin-Geisler-Allee 5/4", "STREET") == ["Oswin-Geisler-Allee 5/4"]


def test_company_street_in_one_line_header_is_not_masked():
    header = "Musterversicherung AG · Versicherungsallee 5 · 80331 München"
    assert texts(header, "STREET") == []


def test_name_above_street_in_address_block():
    block = "Anna Becker\nMusterweg 1\n97070 Würzburg"
    assert texts(block, "NAME") == ["Anna Becker"]


def test_double_first_name_in_address_block():
    block = "Hans-Peter Schulz\nHauptstraße 3"
    assert texts(block, "NAME") == ["Hans-Peter Schulz"]


def test_company_name_above_company_street_is_not_a_name():
    block = "Beispiel Krankenkasse\nKassenplatz 1\n90402 Nürnberg"
    assert texts(block, "NAME") == []


def test_name_after_i_a():
    assert texts("Mit freundlichen Grüßen\ni. A. Hakan Ernst\nIhre Beispiel Krankenkasse", "NAME") == ["Hakan Ernst"]


def test_name_line_under_closing():
    assert texts("Mit freundlichen Grüßen\nLena Hoffmann\nIhr Team", "NAME") == ["Lena Hoffmann"]


def test_company_under_closing_is_not_a_name():
    assert texts("Freundliche Grüße\nBeispiel Krankenkasse", "NAME") == []


def test_surname_with_von():
    assert texts("Herr von Berg,", "NAME") == ["von Berg"]


def test_surname_with_van_der():
    assert texts("Frau van der Dussen,", "NAME") == ["van der Dussen"]


def test_empty_line_between_name_and_street():
    # OCR often adds an empty line
    assert texts("Dariusz Lindner\n\nNaserallee 97", "NAME") == ["Dariusz Lindner"]


def test_empty_lines_between_closing_and_name():
    # the gap for the handwritten signature
    assert texts("Mit freundlichen Grüßen\n\n\nLena Hoffmann\nIhr Team", "NAME") == ["Lena Hoffmann"]


def test_company_above_empty_line_is_not_a_name():
    block = "Beispiel Krankenkasse\n\nKassenplatz 1\n90402 Nürnberg"
    assert texts(block, "NAME") == []
    assert texts(block, "STREET") == []


def test_street_without_a_line_above():
    assert texts("\n\nHauptstraße 3", "NAME") == []


@pytest.mark.parametrize("line", ["Name: Becker", "Vorname:   Anna", "Name: BECKER", "Familienname: von Berg"])
def test_name_after_a_label(line):
    assert len(texts(line, "NAME")) == 1


def test_two_labels_in_a_form():
    assert texts("Name: Becker\nVorname: Anna-Lena", "NAME") == ["Becker", "Anna-Lena"]


def test_label_without_a_name():
    # an empty field: the next label is not a name
    assert texts("Geburtsname:\nGeburtsdatum: 01.02.1990", "NAME") == []


def test_company_after_a_label_is_not_a_name():
    assert texts("Name: Beispiel Krankenkasse", "NAME") == []


INFO_BOX = " " * 30 # the wide gap between the address and the info box


def test_address_next_to_an_info_box():
    block = f"Anna Becker{INFO_BOX}Telefon 0931 123456\nMusterweg 1{INFO_BOX}Datum 01.03.2026\n97070 Würzburg"
    assert texts(block, "NAME") == ["Anna Becker"]


def test_name_under_a_salutation_line():
    # "DG" (attic flat) stands between the name and the street
    block = f"Herrn{INFO_BOX}Telefax 0931 123457\nMax Becker{INFO_BOX}Zimmer 12\nDG\nMusterweg 1"
    assert texts(block, "NAME") == ["Max Becker"]


def test_info_box_stays_visible():
    line = f"Frau\nAnna Becker{INFO_BOX}Ihre Beispiel Krankenkasse"
    assert mask(line) == f"Frau\n[NAME]{INFO_BOX}Ihre Beispiel Krankenkasse"


def test_name_from_the_greeting_is_hidden_everywhere():
    text = "Sehr geehrte Frau Becker,\nVerwendungszweck: 4711 Anna Becker\nKonto von BECKER"
    assert mask(text) == "Sehr geehrte Frau [NAME],\nVerwendungszweck: 4711 Anna [NAME]\nKonto von [NAME]"


@pytest.mark.parametrize(
    "surname, sentence",
    [
        ("Bank", "Ihre Bank hat uns informiert."),
        ("Mai", "Bitte zahlen Sie bis zum 15. Mai 2026."),
        ("Klein", "Der Betrag ist klein."),
    ],
)
def test_surname_that_is_also_a_normal_word(surname, sentence):
    assert mask(f"Sehr geehrter Herr {surname},\n{sentence}") == f"Sehr geehrter Herr [NAME],\n{sentence}"


def test_city_office_is_not_a_name():
    assert texts("Stadt Musterhausen\nHauptstraße 1", "NAME") == []
    # but a private address in a town called Neustadt is still hidden
    assert texts("Anna Becker\nHauptstraße 1\n97616 Neustadt", "STREET") == ["Hauptstraße 1"]

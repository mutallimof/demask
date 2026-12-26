import pytest
from demask import find, mask


@pytest.mark.parametrize(
    "text",
    ["Geburtsdatum: 01.02.1990", "Anna, geb. am 1. Februar 1990", "geboren am 01.02.1990", "geb. 01.02.1990"],
)
def test_finds_birth_date(text):
    assert [f.kind for f in find(text)] == ["BIRTH_DATE"]


def test_masks_only_the_date():
    assert mask("Geburtsdatum: 01.02.1990") == "Geburtsdatum: [BIRTH_DATE]"


def test_other_dates_stay_visible():
    assert find("Bitte zahlen Sie bis zum 15.03.2026.") == []

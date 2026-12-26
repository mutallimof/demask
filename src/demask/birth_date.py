import re

from demask.finding import Finding

MONTH = r"(?:Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)"
# a date alone is not private (deadlines are dates too), so there must be a word for "born" in front of it
# e.g. "Geburtsdatum: 01.02.1990", "geb. am 1. Februar 1990", "geboren 01.02.1990"
BIRTH_DATE = re.compile(
    rf"\b(?:Geburtsdatum|Geburtstag|geboren|geb\.):?\s*(?:am\s)?(\d{{1,2}}\.\s?(?:\d{{1,2}}\.|{MONTH})\s?\d{{4}})\b",
    re.IGNORECASE,
)


def find_birth_dates(text: str) -> list[Finding]:
    return [Finding("BIRTH_DATE", m.start(1), m.end(1), m.group(1)) for m in BIRTH_DATE.finditer(text)]

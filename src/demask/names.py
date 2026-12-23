import re

from demask.finding import Finding
from demask.organisation import is_organisation_address

CAP = r"[A-ZÄÖÜ][a-zäöüß]+"

NAME_AFTER_SALUTATION = re.compile(
    rf"\b(?:Herrn?|Frau)\s(?:Prof\.\s)?(?:Dr\.\s)?({CAP}(?:-{CAP})?)(?:\s({CAP}(?:-{CAP})?))?" # a name after a German salutation: Herr / Herrn / Frau, optionally Dr. or Prof. Dr.

)
# capitalised words that often follow a name in a letter but are not names (German nouns and Sie/Ihr are capitalised)
NOT_NAMES = {"Sie", "Ihre", "Ihr", "Ihnen", "Wir", "Uns", "Bitte", "Vielen", "Dank", "Mit", "Und", "Ihren", "Ihrem"}# capitalised words that often follow a name in a letter but are not names (German nouns and Sie/Ihr are capitalised)


# street + house number: a word ending in a German street word, then a number such as 12 or 12a
# the name may be several words joined by hyphens (Konrad-Adenauer-Straße)
# the house number may be a range or have a slash (12-14, 5/4)
STREET = re.compile(
    rf"\b(?:{CAP}-)*(?:{CAP})?(?:straße|strasse|str\.|weg|gasse|platz|allee|ring|damm)"
    rf"\s\d{{1,4}}[a-z]?(?:\s?[-/]\s?\d{{1,4}}[a-z]?)?\b",
    re.IGNORECASE,
)

def find_names(text: str) -> list[Finding]:
    findings = []
    for m in NAME_AFTER_SALUTATION.finditer(text):
        first, second = m.group(1), m.group(2)
        if first in NOT_NAMES:
            continue
        end = m.end(2) if second and second not in NOT_NAMES else m.end(1) # keep the second word only if it looks like a surname, not like "Sie" or "Ihre"
        findings.append(Finding("NAME", m.start(1), end, text[m.start(1):end]))
    return findings


def find_streets(text: str) -> list[Finding]:
    return [
        Finding("STREET", m.start(), m.end(), m.group())
        for m in STREET.finditer(text)
        if not is_organisation_address(text, m.start())
    ]
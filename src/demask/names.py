import re

from demask.finding import Finding
from demask.organisation import ORGANISATION, is_organisation_address
CAP = r"[A-ZÄÖÜ][a-zäöüß]+"
PREFIX = r"(?:(?:van|von|de|der|den|zu)\s)*"
# a name after a German salutation: Herr / Herrn / Frau, optionally Dr. or Prof. Dr.
NAME_AFTER_SALUTATION = re.compile(
    rf"\b(?:Herrn?|Frau)\s(?:Prof\.\s)?(?:Dr\.\s)?({PREFIX}{CAP}(?:-{CAP})?)(?:\s({PREFIX}{CAP}(?:-{CAP})?))?"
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


# a signature: "i. A." (im Auftrag) or "i. V." (in Vertretung) before a name
SIGNED_FOR = re.compile(rf"\bi\.\s?[AV]\.\s({CAP}(?:-{CAP})?(?: {CAP}(?:-{CAP})?){{1,2}})")
# common closings; the line after them is often the signer's name
CLOSING = re.compile(r"^(?:Mit freundlichen Grüßen|Freundliche Grüße|Mit besten Grüßen|Viele Grüße)[ \t]*\n", re.MULTILINE)


def find_signatures(text: str) -> list[Finding]:
    findings = [Finding("NAME", m.start(1), m.end(1), m.group(1)) for m in SIGNED_FOR.finditer(text)]
    for m in CLOSING.finditer(text):
        line_end = text.find("\n", m.end())
        if line_end == -1:
            line_end = len(text)
        line = text[m.end():line_end]
        # a company name under the closing is not a person
        if NAME_LINE.fullmatch(line) and not ORGANISATION.search(line):
            findings.append(Finding("NAME", m.end(), line_end, line))
    return findings


def find_streets(text: str) -> list[Finding]:
    return [
        Finding("STREET", m.start(), m.end(), m.group())
        for m in STREET.finditer(text)
        if not is_organisation_address(text, m.start())
    ]

# a line that looks like a full name: 2 or 3 capitalised words, double names allowed
NAME_LINE = re.compile(rf"(?:{CAP}(?:-{CAP})?)(?: {CAP}(?:-{CAP})?){{1,2}}")


def find_address_block_names(text: str) -> list[Finding]:
    # in a German address block the name stands on the line directly above the street
    findings = []
    for m in STREET.finditer(text):
        if is_organisation_address(text, m.start()):
            continue
        line_start = text.rfind("\n", 0, m.start()) + 1
        previous_end = line_start - 1
        if previous_end <= 0:
            continue
        previous_start = text.rfind("\n", 0, previous_end) + 1
        line = text[previous_start:previous_end]
        if NAME_LINE.fullmatch(line):
            findings.append(Finding("NAME", previous_start, previous_end, line))
    return findings
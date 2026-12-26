import re

from demask.finding import Finding
from demask.lines import left_column, line_above, line_below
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
# common closings; the next line is often the signer's name
CLOSING = re.compile(r"^(?:Mit freundlichen Grüßen|Freundliche Grüße|Mit besten Grüßen|Viele Grüße)[ \t]*\n", re.MULTILINE)


def find_signatures(text: str) -> list[Finding]:
    findings = [Finding("NAME", m.start(1), m.end(1), m.group(1)) for m in SIGNED_FOR.finditer(text)]
    for m in CLOSING.finditer(text):
        start, end = line_below(text, m.end())
        line = text[start:end]
        # a company name under the closing is not a person
        if NAME_LINE.fullmatch(line) and not ORGANISATION.search(line):
            findings.append(Finding("NAME", start, end, line))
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
    # in a German address block the name stands on the line above the street
    findings = []
    for m in STREET.finditer(text):
        if is_organisation_address(text, m.start()):
            continue
        start, end = line_above(text, m.start())
        name = left_column(text[start:end])
        if NAME_LINE.fullmatch(name):
            findings.append(Finding("NAME", start, start + len(name), name))
    return findings


# in many addresses "Herr", "Herrn" or "Frau" stands alone on a line, and the name on the next one
SALUTATION_LINE = re.compile(r"^(?:Herrn?|Frau)(?=\s{5,}|\s*$).*\n", re.MULTILINE)


def find_names_under_salutation(text: str) -> list[Finding]:
    findings = []
    for m in SALUTATION_LINE.finditer(text):
        start, end = line_below(text, m.end())
        name = left_column(text[start:end])
        if NAME_LINE.fullmatch(name):
            findings.append(Finding("NAME", start, start + len(name), name))
    return findings


# forms write a label in front of the name: "Name: Becker", "Vorname: Anna"; often in capitals: "Name: BECKER"
WORD = r"(?:[A-ZÄÖÜ][a-zäöüß]+|[A-ZÄÖÜ]{2,})"
LABELLED_NAME = re.compile(
    rf"\b(?:Name|Vorname|Nachname|Familienname|Geburtsname):[ \t]*({PREFIX}{WORD}(?:[ -]{WORD}){{0,2}})(?=\s{{5,}}|[ \t]*$)",
    re.MULTILINE,
)


def find_labelled_names(text: str) -> list[Finding]:
    return [
        Finding("NAME", m.start(1), m.end(1), m.group(1))
        for m in LABELLED_NAME.finditer(text)
        if not ORGANISATION.search(m.group(1))
    ]


# a greeting ends with a comma: "Sehr geehrte Frau Becker,"; so we know that only the name stands before it
GREETING_NAME = re.compile(rf"\b(?:Herrn?|Frau)\s(?:Prof\. )?(?:Dr\. )?({PREFIX}{CAP}(?:-{CAP})?(?: {PREFIX}{CAP}(?:-{CAP})?)?),")
# surnames that are also months: "Herr Mai" must not hide the deadline "15. Mai 2026"
MONTHS = {"Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"}


def find_known_names(text: str) -> list[Finding]:
    # 1. learn the names of this letter, only from places where they are certain
    certain = [m.group(1) for m in GREETING_NAME.finditer(text)]
    certain += [f.text for f in find_labelled_names(text) + find_names_under_salutation(text)]
    names = {word for name in certain for word in name.split() if len(word) > 2 and word[0].isupper()}
    names = {n for n in names if n.capitalize() not in MONTHS and not ORGANISATION.search(n)}
    # 2. find them everywhere, also in capitals, but not in small letters: "Herr Klein" is not "klein"
    findings = []
    for name in sorted(names):
        for m in re.finditer(rf"\b(?:{re.escape(name)}|{re.escape(name.upper())})\b", text):
            findings.append(Finding("NAME", m.start(), m.end(), m.group()))
    return findings

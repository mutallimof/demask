import re

from demask.finding import Finding

# German phone numbers: +49 or 0, then area code and number, with spaces, / or - between parts
PHONE = re.compile(r"(?<!\w)(?:\+49\s?(?:\(0\)\s?)?|0)\d{2,5}[\s/-]?\d{3,8}(?:[\s-]\d{1,5})?(?!\w)")

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b") # e-mail: name@domain.tld (simplified; the full standard, RFC 5322, allows much more)

CAP = r"[A-ZÄÖÜ][a-zäöüß]+"

# postcode + city: 5 digits, then a capitalised city name of one or two words
# e.g. 97070 Würzburg, 87513 Bad Liebenwerda, 60311 Frankfurt am Main
POSTCODE_CITY = re.compile(
    rf"\b\d{{5}} {CAP}(?:-{CAP})?(?: {CAP})?(?: (?:am|an der|im) {CAP})?"
)

NOT_CITIES = {"Euro", "Stück", "Kilometer", "Punkte"} # words after 5 digits that are not cities: amounts and units


def find_phones(text: str) -> list[Finding]:
    return [Finding("PHONE", m.start(), m.end(), m.group()) for m in PHONE.finditer(text)]


def find_emails(text: str) -> list[Finding]:
    return [Finding("EMAIL", m.start(), m.end(), m.group()) for m in EMAIL.finditer(text)]


# signs that an address belongs to an organisation, not a private person
# (the GDPR protects data about people; a company's address is not personal data)
ORGANISATION = re.compile(
    r"postfach|\b(?:gmbh|ag|e\.\s?v\.)\b|(?:kasse|versicherung|amt|behörde|bank)\b",
    re.IGNORECASE,
)


def is_organisation_address(text: str, position: int) -> bool:
    # look at the line of the finding and the line above it
    line_start = text.rfind("\n", 0, position) + 1
    previous_start = text.rfind("\n", 0, max(line_start - 1, 0)) + 1
    line_end = text.find("\n", position)
    if line_end == -1:
        line_end = len(text)
    return bool(ORGANISATION.search(text[previous_start:line_end]))


def find_postcodes(text: str) -> list[Finding]:
    findings = []
    for m in POSTCODE_CITY.finditer(text):
        city = m.group().split(" ")[1]
        if city in NOT_CITIES or is_organisation_address(text, m.start()):
            continue
        findings.append(Finding("POSTCODE_CITY", m.start(), m.end(), m.group()))
    return findings
import re

from demask.finding import Finding

# German phone numbers: +49 or 0, then area code and number, with spaces, / or - between parts
PHONE = re.compile(r"(?<!\w)(?:\+49\s?(?:\(0\)\s?)?|0)\d{2,5}[\s/-]?\d{3,8}(?:[\s-]\d{1,5})?(?!\w)")

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b") # e-mail: name@domain.tld (simplified; the full standard, RFC 5322, allows much more)


POSTCODE_CITY = re.compile(
    r"\b\d{5} [A-ZÄÖÜ][a-zäöüß]+(?:-[A-ZÄÖÜ][a-zäöüß]+)?(?: (?:am|an der|im) [A-ZÄÖÜ][a-zäöüß]+)?"
) # postcode + city: 5 digits, then a capitalised city name, e.g. 97070 Würzburg, 60311 Frankfurt am Main
NOT_CITIES = {"Euro", "Stück", "Kilometer", "Punkte"} # words after 5 digits that are not cities: amounts and units



def find_phones(text: str) -> list[Finding]:
    return [Finding("PHONE", m.start(), m.end(), m.group()) for m in PHONE.finditer(text)]


def find_emails(text: str) -> list[Finding]:
    return [Finding("EMAIL", m.start(), m.end(), m.group()) for m in EMAIL.finditer(text)]


def find_postcodes(text: str) -> list[Finding]:
    findings = []
    for m in POSTCODE_CITY.finditer(text):
        city = m.group().split(" ")[1]
        if city not in NOT_CITIES:
            findings.append(Finding("POSTCODE_CITY", m.start(), m.end(), m.group()))
    return findings
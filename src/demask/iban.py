import re
from demask.finding import Finding

# \s? = a space or a new line: an IBAN can continue on the next line
IBAN_DE = re.compile(r"\bDE\d{2}(?:\s?\d{4}){4}\s?\d{2}\b")
# an IBAN that OCR misread: DE + 18 to 23 capital letters or digits (a correct one has 20 digits after DE)
IBAN_MISREAD = re.compile(r"\bDE(?:\s?[A-Z\d]){18,23}\b")


def is_valid_iban(iban: str) -> bool: # official IBAN rule, from the ISO 13616 standard!
    compact = "".join(iban.split()).upper() # removes spaces and new lines
    rearranged = compact[4:] + compact[:4]
    digits = "".join(str(int(ch, 36)) for ch in rearranged)
    return int(digits) % 97 == 1


def find_ibans(text: str) -> list[Finding]:
    findings = []
    for m in IBAN_DE.finditer(text):
        if is_valid_iban(m.group()):
            findings.append(Finding(kind="IBAN", start=m.start(), end=m.end(), text=m.group()))
    return findings


def find_misread_ibans(text: str) -> list[Finding]:
    # no check digits here: a misread IBAN is still private, so we hide it anyway
    findings = []
    for m in IBAN_MISREAD.finditer(text):
        digits = sum(ch.isdigit() for ch in m.group())
        if digits >= 15: # mostly digits, so not a normal text in capitals
            findings.append(Finding(kind="IBAN", start=m.start(), end=m.end(), text=m.group()))
    return findings

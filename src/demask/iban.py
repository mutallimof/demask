import re
from demask.finding import Finding

# \s? = a space or a new line: an IBAN can continue on the next line
IBAN_DE = re.compile(r"\bDE\d{2}(?:\s?\d{4}){4}\s?\d{2}\b")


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
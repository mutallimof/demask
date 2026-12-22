import re

from demask.finding import Finding

# KVNR rules: § 290 SGB V and the GKV-Spitzenverband guidelines
# format: 1 capital letter + 8 digits + 1 check digit
KVNR = re.compile(r"\b[A-Z]\d{9}\b")


def is_valid_kvnr(number: str) -> bool:
    if not KVNR.fullmatch(number):
        return False
    letter = f"{ord(number[0]) - ord('A') + 1:02d}" # the letter becomes a two-digit number: A = 01, B = 02, ... Z = 26
    digits = letter + number[1:9] # weights 1, 2, 1, 2, ...; a product above 9 is replaced by its digit sum
    total = 0
    for i, ch in enumerate(digits):
        product = int(ch) * (1 if i % 2 == 0 else 2)
        total += product - 9 if product > 9 else product
    return total % 10 == int(number[9]) # the check digit is the last digit of the sum



def find_kvnrs(text: str) -> list[Finding]:
    findings = []
    for m in KVNR.finditer(text):
        if is_valid_kvnr(m.group()):
            findings.append(Finding(kind="KVNR", start=m.start(), end=m.end(), text=m.group()))
    return findings
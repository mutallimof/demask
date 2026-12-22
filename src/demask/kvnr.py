import re

from demask.finding import Finding

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# KVNR rules: § 290 SGB V and the GKV-Spitzenverband guidelines!
# format: 1 capital letter + 8 digits + 1 check digit!
KVNR = re.compile(r"\b[A-Z]\d{9}\b")


def is_valid_kvnr(number: str) -> bool:
    if not KVNR.fullmatch(number):
        return False
    letter_number = ALPHABET.index(number[0]) + 1 # the letter becomes a number: A = 1, B = 2, ... Z = 26
    digits = str(letter_number).zfill(2) + number[1:9] # always two digits: 1 -> "01", 26 -> "26"; then the 8 digits after the letter
    total = 0
    for position, digit in enumerate(digits):
        value = int(digit)
        
        if position % 2 == 1: # every second digit counts double
            value = value * 2
            if value > 9:
                value = value - 9
        total = total + value # a two-digit result is reduced to one digit: 12 -> 1 + 2 = 3
    return total % 10 == int(number[9]) # the check digit must equal the last digit of the total


def find_kvnrs(text: str) -> list[Finding]:
    findings = []
    for m in KVNR.finditer(text):
        if is_valid_kvnr(m.group()):
            findings.append(Finding(kind="KVNR", start=m.start(), end=m.end(), text=m.group()))
    return findings
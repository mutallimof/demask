import re

from demask.finding import Finding

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# KVNR rules: § 290 SGB V and the GKV-Spitzenverband guidelines!
# format: 1 capital letter + 8 digits + 1 check digit!
# \s? = letters often write it in groups: "A 123 456 780"
KVNR = re.compile(r"\b[A-Z]\s?\d{3}\s?\d{3}\s?\d{3}\b")

# OCR reads some capital letters as digits: "I192541224" becomes "1192541224"
OCR_LETTERS = {"0": "O", "1": "I", "2": "Z", "3": "J"}
KVNR_MISREAD = re.compile(r"\b[0-3]\s?\d{3}\s?\d{3}\s?\d{3}\b")


def is_valid_kvnr(number: str) -> bool:
    if not KVNR.fullmatch(number):
        return False
    number = "".join(number.split()) # removes the spaces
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
    for m in KVNR_MISREAD.finditer(text):
        # put the letter back; the check digit tells us if the guess is right
        number = OCR_LETTERS[m.group()[0]] + m.group()[1:]
        if is_valid_kvnr(number):
            findings.append(Finding(kind="KVNR", start=m.start(), end=m.end(), text=m.group()))
    return findings

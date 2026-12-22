import re

from demask.finding import Finding

# Rentenversicherungsnummer: § 147 SGB VI, rules of the Deutsche Rentenversicherung!
# 2 digits area + 6 digits birth date (DDMMYY) + birth-name letter + 2 digits serial + 1 check digit!
RVNR = re.compile(r"\b\d{2} ?\d{6} ?[A-Z] ?\d{3}\b")

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
WEIGHTS = [2, 1, 2, 5, 7, 1, 2, 1, 2, 1, 2, 1] # fixed weights for the 12 digits, from the official check-digit rule!


def is_valid_rvnr(number: str) -> bool:
    compact = number.replace(" ", "")
    if not RVNR.fullmatch(compact):
        return False
    
    day, month = int(compact[2:4]), int(compact[4:6]) # the birth date must be a possible day and month
    if not (1 <= day <= 31 and 1 <= month <= 12):
        return False
    letter = str(ALPHABET.index(compact[8]) + 1).zfill(2) # the letter becomes two digits: A = 01 ... Z = 26
    digits = compact[:8] + letter + compact[9:11]
    total = 0
    for digit, weight in zip(digits, WEIGHTS):
        product = int(digit) * weight
        total = total + product // 10 + product % 10 # add the digit sum of each product: 14 -> 1 + 4 = 5
    return total % 10 == int(compact[11]) # the check digit is the last digit of the total


def find_rvnrs(text: str) -> list[Finding]:
    findings = []
    for m in RVNR.finditer(text):
        if is_valid_rvnr(m.group()):
            findings.append(Finding(kind="RVNR", start=m.start(), end=m.end(), text=m.group()))
    return findings
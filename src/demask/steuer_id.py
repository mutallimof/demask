import re
from collections import Counter
from demask.finding import Finding

STEUER_ID = re.compile(r"\b[1-9]\d(?: ?\d{3}){3}\b")


def check_digit(first_ten: str) -> int: # a standard method called ISO 7064 MOD 11,10!
    product = 10
    for ch in first_ten:
        total = (int(ch) + product) % 10
        if total == 0:
            total = 10
        product = (total * 2) % 11
    check = 11 - product
    return 0 if check == 10 else check


def is_valid_steuer_id(number: str) -> bool:
    digits = number.replace(" ", "")
    if len(digits) != 11 or not digits.isdigit() or digits[0] == "0": # last digit must match the ISO 7064 MOD 11,10 check digit
        return False
    repeated = [n for n in Counter(digits[:10]).values() if n > 1] # in the first 10 digits exactly one digit repeats, 2 or 3 times; the 11th is the check digit
    if repeated not in ([2], [3]):
        return False
    if any(digits[i] == digits[i + 1] == digits[i + 2] for i in range(8)): # a digit may appear 3 times, but never 3 times in a row
        return False
    return check_digit(digits[:10]) == int(digits[10]) # last digit must match the ISO 7064 MOD 11,10 check digit


def find_steuer_ids(text: str) -> list[Finding]:
    findings = []
    for m in STEUER_ID.finditer(text):
        if is_valid_steuer_id(m.group()):
            findings.append(Finding(kind="STEUER_ID", start=m.start(), end=m.end(), text=m.group()))
    return findings
from demask.finding import Finding
from demask.iban import find_ibans, is_valid_iban
from demask.kvnr import find_kvnrs, is_valid_kvnr
from demask.steuer_id import find_steuer_ids, is_valid_steuer_id
from demask.rvnr import find_rvnrs, is_valid_rvnr

def find(text: str) -> list[Finding]:
    findings = find_ibans(text) + find_steuer_ids(text) + find_kvnrs(text) + find_rvnrs(text)
    return sorted(findings, key=lambda f: f.start)


def mask(text: str) -> str:
    return text
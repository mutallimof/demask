from demask.birth_date import find_birth_dates
from demask.contacts import find_emails, find_phones, find_postcodes
from demask.finding import Finding
from demask.iban import find_ibans, find_misread_ibans, is_valid_iban
from demask.kvnr import find_kvnrs, is_valid_kvnr
from demask.rvnr import find_rvnrs, is_valid_rvnr
from demask.steuer_id import find_steuer_ids, is_valid_steuer_id
from demask.names import (
    find_address_block_names, find_known_names, find_labelled_names, find_names, find_names_under_salutation,
    find_signatures, find_streets,
)
from demask.ner import find_names_ner

# the finders with a check digit come first: when two findings overlap, these win
FINDERS = [
    find_ibans, find_steuer_ids, find_kvnrs, find_rvnrs, find_misread_ibans,
    find_birth_dates, find_emails, find_postcodes, find_streets,
    find_address_block_names, find_names_under_salutation, find_names, find_labelled_names, find_signatures,
    find_known_names, find_phones,
]

def remove_overlaps(findings: list[Finding]) -> list[Finding]:
    kept = []
    for f in findings:
        if all(f.end <= k.start or f.start >= k.end for k in kept):
            kept.append(f)
    return kept


def find(text: str, use_ner: bool = False) -> list[Finding]:
    # NER comes last: where it overlaps with a rule, the rule wins
    finders = FINDERS + [find_names_ner] if use_ner else FINDERS
    findings = []
    for finder in finders:
        findings = findings + finder(text)
    return sorted(remove_overlaps(findings), key=lambda f: f.start)


def mask(text: str, keep: tuple[str, ...] = (), use_ner: bool = False) -> str:
    result = text
    # replace from the end of the text backwards, so the positions of earlier findings stay correct
    for f in reversed(find(text, use_ner)):
        # the caller can name text that must stay visible
        if f.text in keep:
            continue
        result = result[:f.start] + "[" + f.kind + "]" + result[f.end:]
    return result

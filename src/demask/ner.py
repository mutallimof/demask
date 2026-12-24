import re
from functools import lru_cache

from demask.finding import Finding
from demask.organisation import ORGANISATION

MODEL = "de_core_news_md"
# a name has at least one capitalised word and no digits ("i. A." and "C452117850" are not names)
NAME_WORD = re.compile(r"[A-ZÄÖÜ][a-zäöüß]+")


@lru_cache(maxsize=1)
def load_model():
    # imported here, so demask works without spaCy as long as use_ner is off
    try:
        import spacy
        return spacy.load(MODEL)
    except (ImportError, OSError) as error:
        raise RuntimeError(
            f"use_ner=True needs spaCy and its German model: "
            f"pip install spacy, then python -m spacy download {MODEL}"
        ) from error


def looks_like_name(text: str) -> bool:
    has_digit = any(ch.isdigit() for ch in text)
    return bool(NAME_WORD.search(text)) and not has_digit and not ORGANISATION.search(text)


def find_names_ner(text: str) -> list[Finding]:
    # spaCy's German model labels people as "PER"
    return [
        Finding("NAME", e.start_char, e.end_char, e.text)
        for e in load_model()(text).ents
        if e.label_ == "PER" and looks_like_name(e.text)
    ]
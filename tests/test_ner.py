import pytest

from demask import find, mask
from demask.ner import looks_like_name

SENTENCE = "Ihre Tochter Anna Becker ist weiterhin mitversichert."


def test_rules_alone_miss_a_name_in_a_sentence():
    assert find(SENTENCE) == []


def test_ner_finds_a_name_in_a_sentence():
    # skipped when spaCy is not installed
    pytest.importorskip("spacy")
    assert mask(SENTENCE, use_ner=True) == "Ihre Tochter [NAME] ist weiterhin mitversichert."


@pytest.mark.parametrize("text", ["i. A.", "C452117850", "Beispiel Krankenkasse"])
def test_typical_ner_mistakes_are_not_names(text):
    assert not looks_like_name(text)


def test_real_name_looks_like_name():
    assert looks_like_name("Anna Becker")
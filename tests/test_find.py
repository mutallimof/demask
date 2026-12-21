import dataclasses

import pytest

from demask import Finding, find


def test_finding_keeps_its_values():
    f = Finding(kind="IBAN", start=5, end=27, text="DE89370400440532013000")
    assert f.kind == "IBAN"
    assert f.start == 5
    assert f.end == 27
    assert f.text == "DE89370400440532013000"


def test_finding_cannot_be_changed():
    f = Finding(kind="IBAN", start=5, end=27, text="DE89370400440532013000")
    with pytest.raises(dataclasses.FrozenInstanceError):
        f.kind = "PHONE"


def test_find_returns_empty_list_for_clean_text():
    assert find("no personal data here") == []
from demask import find


def kinds(text):
    return [f.kind for f in find(text)]


def test_finds_landline_with_slash():
    [f] = find("Telefon: 0931/1234567")
    assert f.kind == "PHONE" and f.text == "0931/1234567"


def test_finds_mobile_with_country_code():
    [f] = find("Mobil +49 171 2345678 erreichbar")
    assert f.text == "+49 171 2345678"


def test_finds_email():
    [f] = find("Schreiben Sie an service@dak.de bitte.")
    assert f.kind == "EMAIL" and f.text == "service@dak.de"


def test_finds_postcode_with_city():
    found = {f.kind: f.text for f in find("Musterstraße 1, 97070 Würzburg")}
    assert found["POSTCODE_CITY"] == "97070 Würzburg"

def test_finds_city_with_am():
    [f] = find("60311 Frankfurt am Main")
    assert f.text == "60311 Frankfurt am Main"


def test_amount_is_not_a_postcode():
    assert kinds("Betrag: 12000 Euro") == []


def test_spaced_iban_is_not_also_a_phone():
    assert kinds("IBAN DE89 3704 0044 0532 0130 00") == ["IBAN"]


def test_spaced_steuer_id_is_not_also_a_phone():
    assert kinds("Steuer-ID 86 095 742 719") == ["STEUER_ID"]
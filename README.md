# demask

Finds and masks German personal data in text. Pure Python, no dependencies.

```python
from demask import mask

print(mask("""Sehr geehrte Frau Becker,
bitte überweisen Sie 84,50 € auf DE89 3704 0044 0532 0130 00.
Rückfragen: 0931/1234567 oder service@beispiel.de"""))
```

```
Sehr geehrte Frau [NAME],
bitte überweisen Sie 84,50 € auf [IBAN].
Rückfragen: [PHONE] oder [EMAIL]
```

## Install

```
pip install git+https://github.com/mutallimof/demask.git
```

## Usage

`find(text)` returns the findings with their positions, `mask(text)` replaces them with tags.

```python
find("IBAN: DE89370400440532013000")
# [Finding(kind='IBAN', start=6, end=28, text='DE89370400440532013000')]

mask("Herr Schneider, IBAN DE89370400440532013000", keep=("Schneider",))
# 'Herr Schneider, IBAN [IBAN]'
```

For letters, switch on the optional spaCy model. The rules find names only in known positions, spaCy also finds them inside sentences:

```
pip install spacy
python -m spacy download de_core_news_md
```

```python
mask("Ihre Tochter Anna Becker ist mitversichert.", use_ner=True)
# 'Ihre Tochter [NAME] ist mitversichert.'
```


## What it finds

| Kind | Method |
|---|---|
| IBAN (German) | pattern + mod-97 check (ISO 13616); misread ones by length and number of digits |
| STEUER_ID | pattern + check digit (ISO 7064 MOD 11,10) |
| KVNR, health insurance number | pattern + check digit (§ 290 SGB V) |
| RVNR, pension insurance number | pattern + check digit (§ 147 SGB VI) |
| NAME | after Herr/Frau, above a street, in a signature, after a label such as Name: or Vorname:; a name from the greeting is then hidden in the whole text |
| BIRTH_DATE | date after a word such as Geburtsdatum or geb. |
| STREET, POSTCODE_CITY, PHONE, EMAIL | pattern |

Addresses and phone numbers of organisations stay visible, because the GDPR protects data about people.

## Results

Recall / precision, counted in characters, on synthetic German letters.

**50 new letters**, with sentences, layouts and senders that the rules had not seen:

| Kind | demask | demask + NER | Presidio 2.2.366 + German recognizers |
|---|---:|---:|---:|
| IBAN | 100% / 100% | 100% / 100% | 100% / 100% |
| KVNR | 100% / 100% | 100% / 100% | 100% / 100% |
| NAME | 42% / 91% | 87% / 80% | 79% / 76% |
| Address | >99% / 75% | >99% / 75% | 58% / 40% |

**100 development letters**, on which the rules were written:

| Kind | demask | demask + NER | Presidio 2.2.366 + German recognizers |
|---|---:|---:|---:|
| IBAN | 100% / 100% | 100% / 100% | 100% / 100% |
| KVNR | 100% / 100% | 100% / 100% | 100% / 100% |
| NAME | 94% / 100% | >99% / 98% | 83% / 79% |
| Address | 99% / 100% | 99% / 100% | 50% / 41% |

The first table is the fairer one. The numbers with a check digit hold on new letters. The name rules do not: they depend on the layout, so use them together with NER.

The author of the rules also wrote the new letters, and real mail is not tested yet. Presidio also marks company addresses, which are not labelled here; this lowers its address precision.

STEUER_ID, RVNR, BIRTH_DATE, PHONE and EMAIL are covered by unit tests only.

## Limits

- Without `use_ner=True`, names inside sentences and in unusual layouts are missed.
- Addresses of organisations are masked too if their name has no typical word such as Kasse, Versicherung or GmbH.
- Streets without a street word are missed: "Am Hof 3".
- Only German IBANs, in capitals.
- OCR text: a KVNR is found if its letter was read as 0, 1, 2 or 3, but not after other reading errors. In return, about 1 in 10 ten-digit numbers starting with 0–3 is masked by mistake.
- City names in capitals are missed: "97070 WÜRZBURG".
- A company word on the same line or the line above can leave a private address visible.

Do not rely on it as the only protection for real personal data.

## Tests

```
pip install -e ".[dev]"
pytest
```

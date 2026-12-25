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
Names inside sentences need the optional spaCy model:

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
| NAME | after Herr/Frau, above a street, in a signature |
| STREET, POSTCODE_CITY, PHONE, EMAIL | pattern |

Addresses and phone numbers of organisations stay visible, because the GDPR protects data about people.

## Results

Measured on 100 synthetic German letters (7 types, 3 layouts). Recall / precision, counted in characters.

| Kind | demask | Presidio 2.2.366 | Presidio + German recognizers |
|---|---:|---:|---:|
| IBAN | 100% / 100% | 100% / 100% | 100% / 100% |
| KVNR | 100% / 100% | 0% / – | 100% / 100% |
| NAME | 99% / 100% | 82% / 80% | 82% / 80% |
| Address | 99% / 100% | 36% / 39% | 50% / 41% |

The rules were written on these letters, and Presidio had not seen them. The table shows fit to this dataset, not performance on real mail. Presidio also marks company addresses, which are not labelled here; this lowers its address precision.

STEUER_ID, RVNR, PHONE and EMAIL are covered by unit tests only.

## Limits

- Names inside sentences are missed without use_ner=True.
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
import re

from demask.lines import line_above

# signs that an address belongs to an organisation, not a private person
# (the GDPR protects data about people; a company's address is not personal data)
# "stadt" only as a separate word: "Stadt Ochsenfurt" is an office, "97616 Neustadt" is a normal address
ORGANISATION = re.compile(
    r"postfach|\b(?:gmbh|ag|e\.\s?v\.|stadt)\b|(?:kasse|versicherung|amt|behörde|bank)\b",
    re.IGNORECASE,
)


def is_organisation_address(text: str, position: int) -> bool:
    # look at the line of the finding and the line above it
    line_start = text.rfind("\n", 0, position) + 1
    line_end = text.find("\n", position)
    if line_end == -1:
        line_end = len(text)
    above_start, above_end = line_above(text, position)
    return bool(ORGANISATION.search(text[line_start:line_end]) or ORGANISATION.search(text[above_start:above_end]))

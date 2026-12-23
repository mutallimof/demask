import re

# signs that an address belongs to an organisation, not a private person
# (the GDPR protects data about people; a company's address is not personal data)
ORGANISATION = re.compile(
    r"postfach|\b(?:gmbh|ag|e\.\s?v\.)\b|(?:kasse|versicherung|amt|behörde|bank)\b",
    re.IGNORECASE,
)


def is_organisation_address(text: str, position: int) -> bool:
    # look at the line of the finding and the line above it
    line_start = text.rfind("\n", 0, position) + 1
    previous_start = text.rfind("\n", 0, max(line_start - 1, 0)) + 1
    line_end = text.find("\n", position)
    if line_end == -1:
        line_end = len(text)
    return bool(ORGANISATION.search(text[previous_start:line_end]))
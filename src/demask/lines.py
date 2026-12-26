import re

# OCR and letters often leave empty lines, so "the line above" means the nearest line with text
# both functions return the start and end position of that line, or (0, 0) if there is none


def line_above(text: str, position: int) -> tuple[int, int]:
    end = text.rfind("\n", 0, position)
    while end > 0:
        start = text.rfind("\n", 0, end) + 1
        if text[start:end].strip():
            return start, end
        end = start - 1 # this line is empty: go one line up
    return 0, 0


def line_below(text: str, position: int) -> tuple[int, int]:
    # position is the start of the first line to check
    start = position
    while start < len(text):
        end = text.find("\n", start)
        if end == -1:
            end = len(text)
        if text[start:end].strip():
            return start, end
        start = end + 1 # this line is empty: go one line down
    return 0, 0


def left_column(line: str) -> str:
    # letters often have the address on the left and an info box on the right;
    # after OCR both stand on one line, with a wide gap between them
    return re.split(r"\s{5,}", line)[0]

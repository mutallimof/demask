from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    kind: str
    start: int
    end: int
    text: str


def find(text: str) -> list[Finding]:
    return []


def mask(text: str) -> str:
    return text
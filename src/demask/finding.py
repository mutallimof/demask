from dataclasses import dataclass

@dataclass(frozen=True)
class Finding:
    kind: str
    start: int
    end: int
    text: str
"""The two things that travel through the pipeline."""
from dataclasses import dataclass, field


@dataclass
class Document:
    name: str
    text: str
    meta: dict = field(default_factory=dict)


@dataclass
class Chunk:
    text: str
    source: str
    start: int
    end: int
    heading: str = ""

    @property
    def id(self):
        return f"{self.source}:{self.start}-{self.end}"

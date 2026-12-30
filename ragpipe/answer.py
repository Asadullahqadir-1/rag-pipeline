"""Answers. Without a model you get the best sentences of the sources, word for word."""
import json
import re
import urllib.request
from dataclasses import dataclass, field

from .prompt import build
from .rerank import nearness
from .words import sentences, words

UNKNOWN = "I do not know."


@dataclass
class Answer:
    text: str
    sources: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def known(self):
        return self.text != UNKNOWN


def extract(question, chunks, most=2, least=.45):
    """The sentences that fit the question best, each with its source number."""
    all_ = []
    for n, c in enumerate(chunks, 1):
        for a, b in sentences(c.text):
            s = c.text[a:b].strip()
            all_.append((nearness(question, f"{c.heading} {s}"), n, s))
    all_.sort(key=lambda x: (-x[0], x[1]))
    good = [x for x in all_[:most] if x[0] >= max(least, all_[0][0] * .8)]
    return " ".join(f"{s} [{n}]" for _, n, s in good) or UNKNOWN

"""Documents to chunks. Every chunk keeps its exact place in the document."""
import re

from .types import Chunk
from .words import sentences


def by_size(doc, size=600, overlap=100):
    if not 0 <= overlap < size:
        raise ValueError("overlap must be smaller than size")
    out, at = [], 0
    while at < len(doc.text):
        end = min(len(doc.text), at + size)
        out.append(Chunk(doc.text[at:end], doc.name, at, end))
        if end == len(doc.text):
            break
        at = end - overlap
    return out

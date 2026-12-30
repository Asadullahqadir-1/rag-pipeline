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


def pack(doc, spans, size, overlap, heading=""):
    """Join neighbouring spans until a chunk is full. The next chunk starts a few sentences earlier."""
    out, i = [], 0
    while i < len(spans):
        j = i
        while j + 1 < len(spans) and spans[j + 1][1] - spans[i][0] <= size:
            j += 1
        a, b = spans[i][0], spans[j][1]
        out.append(Chunk(doc.text[a:b], doc.name, a, b, heading))
        if j + 1 >= len(spans):
            break
        k = j + 1
        while k - 1 > i and spans[j][1] - spans[k - 1][0] <= overlap:
            k -= 1
        i = k
    return out


def by_sentence(doc, size=600, overlap=100):
    return pack(doc, sentences(doc.text), size, overlap)

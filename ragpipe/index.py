"""Everything that is needed to find the right chunks."""
import hashlib
import json
from pathlib import Path

from .bm25 import BM25
from .chunk import by_heading
from .embed import LSA, Letters
from .fuse import fuse
from .rerank import rerank, variety
from .types import Chunk
from .vectors import Vectors


class Index:
    def __init__(self, chunks, embed=None):
        self.chunks = chunks
        texts = self.texts = [f"{c.heading}\n{c.text}" if c.heading else c.text for c in chunks]
        self.keyword = BM25(texts)
        self.meaning = Vectors((embed or LSA()).fit(texts), texts) if texts else None
        self.letters = Vectors(Letters(), texts) if texts else None

    @classmethod
    def of(cls, docs, cut=by_heading, embed=None, **how):
        return cls([c for d in docs for c in cut(d, **how)], embed)

    def search(self, question, k=5, wide=30, how="all"):
        if not self.chunks:
            return []
        ways = {"keyword": self.keyword, "meaning": self.meaning, "letters": self.letters}
        if how in ways:
            found = ways[how].search(question, k)
        else:
            found = fuse([w.search(question, wide) for w in ways.values()], [1, 1, .5])[:wide]
            found = variety(rerank(question, found, self.texts), self.texts, k, .85)
        return [(self.chunks[i], s) for i, s in found]

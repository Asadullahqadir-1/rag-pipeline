"""Everything that is needed to find the right chunks."""
import hashlib
import json
from pathlib import Path

from .bm25 import BM25
from .chunk import by_heading
from .embed import LSA, Letters
from .fuse import fuse
from .question import variants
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
            asked = variants(question)
            lists = [w.search(q, wide) for q in asked for w in ways.values()]
            found = fuse(lists, [x / (1 if q == question else 2 * len(asked)) for q in asked for x in (1, 1, .5)])[:wide]
            found = variety(rerank(question, found, self.texts), self.texts, k, .85)
        return [(self.chunks[i], s) for i, s in found]

    def save(self, path):
        body = [[c.text, c.source, c.start, c.end, c.heading] for c in self.chunks]
        Path(path).write_text(json.dumps({"version": 1, "chunks": body}, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def open(cls, path, embed=None):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("version") != 1:
            raise ValueError("This index was made by another version. Build it again.")
        return cls([Chunk(*c) for c in data["chunks"]], embed)


class Library:
    """Remembers a mark of every file, so that an update only touches what is new, changed or gone."""

    def __init__(self, cut=by_heading, embed=None):
        self.cut, self.embed, self.marks, self.parts, self.index = cut, embed, {}, {}, Index([])

    def update(self, docs):
        now = {d.name: hashlib.sha256(d.text.encode()).hexdigest() for d in docs}
        new = [d for d in docs if self.marks.get(d.name) != now[d.name]]
        gone = [n for n in self.marks if n not in now]
        for d in new:
            self.parts[d.name] = self.cut(d)
        for n in gone:
            del self.parts[n]
        self.marks = now
        if new or gone:
            self.index = Index([c for n in sorted(self.parts) for c in self.parts[n]], self.embed)
        return {"changed": [d.name for d in new], "gone": gone, "same": len(docs) - len(new)}

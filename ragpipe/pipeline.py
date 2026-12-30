"""Question in, answer with sources out."""
import time

from .answer import UNKNOWN, Answer, check, extract
from .context import pack
from .index import Library
from .load import load_folder
from .prompt import build
from .question import whole


class Pipeline:
    def __init__(self, model=None, embed=None, k=6, room=1500):
        self.library, self.model, self.k, self.room = Library(embed=embed), model, k, room
        self.history, self.times = [], {}

    def add_folder(self, folder):
        docs, bad = load_folder(folder)
        return {**self.library.update(docs), "bad": bad}

    def ask(self, question):
        t0 = time.perf_counter()
        full = whole(question, self.history)
        chunks = pack(self.library.index.search(full, self.k), self.room)
        t1 = time.perf_counter()
        text = self.model(build(full, chunks)) if self.model and chunks else extract(full, chunks)
        self.times = {"search": t1 - t0, "answer": time.perf_counter() - t1}
        self.history.append(question)
        if not chunks or text.strip().rstrip(".") == UNKNOWN.rstrip("."):
            return Answer(UNKNOWN)
        used = [c for i, c in enumerate(chunks, 1) if f"[{i}]" in text] or chunks[:1]
        return Answer(text, used, check(text, chunks))

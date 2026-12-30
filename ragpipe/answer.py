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


class LocalModel:
    """ollama pull qwen2.5:3b, then answers cost nothing and nothing leaves the computer."""

    def __init__(self, model="qwen2.5:3b", url="http://localhost:11434", opener=urllib.request.urlopen):
        self.model, self.url, self.opener = model, url, opener

    def stream(self, prompt):
        body = {"model": self.model, "prompt": prompt, "stream": True, "options": {"temperature": 0}}
        q = urllib.request.Request(self.url + "/api/generate", json.dumps(body).encode(), {"Content-Type": "application/json"})
        with self.opener(q, timeout=300) as r:
            for line in r:
                if line.strip():
                    yield json.loads(line).get("response", "")

    def __call__(self, prompt):
        return "".join(self.stream(prompt)).strip()


def check(text, chunks):
    """Problems of an answer: wrong source numbers, sentences without a source, numbers that no source has."""
    out = []
    if text.strip() == UNKNOWN:
        return out
    parts = [p.strip() for p in re.findall(r"[^\[\]]+(?:\[\d+\]\s*)*", text) if words(p)]
    for p in parts:
        marks, plain = [int(n) for n in re.findall(r"\[(\d+)\]", p)], re.sub(r"\[\d+\]", "", p).strip()
        wrong = [n for n in marks if not 1 <= n <= len(chunks)]
        if wrong:
            out.append(f"source {wrong[0]} does not exist: {plain}")
            continue
        if not marks:
            out.append(f"no source: {plain}")
            continue
        read = " ".join(f"{chunks[n - 1].heading} {chunks[n - 1].text}" for n in marks)
        for num in re.findall(r"\d[\d,.]*\d|\d", plain):
            if num.replace(",", "") not in read.replace(",", ""):
                out.append(f"the number {num} is not in source {marks[0]}")
        own, have = set(words(plain)), set(words(read))
        if own and len(own & have) / len(own) < .5:
            out.append(f"source {marks[0]} does not say this: {plain}")
    return out

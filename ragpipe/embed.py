"""Text to vectors. Two free ways: one learned from your own files, one from a local model."""
import json
import math
import urllib.request
import zlib
from collections import Counter

import numpy as np

from .words import words


def unit(m):
    return m / np.maximum(np.linalg.norm(m, axis=-1, keepdims=True), 1e-9)


class LSA:
    """Learns from the files which words belong together (a truncated SVD of the word table)."""

    def __init__(self, dims=128):
        self.dims = dims

    def fit(self, texts):
        counts = [Counter(words(t)) for t in texts]
        seen = Counter(w for c in counts for w in c)
        self.words = {w: i for i, w in enumerate(sorted(seen))}
        self.idf = np.array([math.log((1 + len(texts)) / (1 + seen[w])) + 1 for w in self.words])
        table = self.table(texts)
        _, s, v = np.linalg.svd(table, full_matrices=False)
        keep = min(self.dims, int((s > 1e-6).sum()))
        self.basis = v[:keep].T
        return self

    def table(self, texts):
        m = np.zeros((len(texts), len(self.words)))
        for i, t in enumerate(texts):
            for w, n in Counter(words(t)).items():
                if w in self.words:
                    m[i, self.words[w]] = (1 + math.log(n))
        return unit(m * self.idf)

    def __call__(self, texts):
        return unit(self.table(texts) @ self.basis)


class Letters:
    """Every group of three to five letters gets a place in the vector. 'recieve' and 'receive' stay close."""

    def __init__(self, dims=1024):
        self.dims = dims

    def fit(self, texts):
        return self

    def __call__(self, texts):
        m = np.zeros((len(texts), self.dims))
        for i, t in enumerate(texts):
            for w in words(t):
                w = f"<{w}>"
                for n in (3, 4, 5):
                    for j in range(len(w) - n + 1):
                        h = zlib.crc32(w[j:j + n].encode())
                        m[i, h % self.dims] += 1 if h >> 31 else -1
        return unit(m)


class Ollama:
    """A real embedding model on your own computer: ollama pull nomic-embed-text"""

    def __init__(self, model="nomic-embed-text", url="http://localhost:11434", batch=32, send=None):
        self.model, self.url, self.batch, self.send = model, url, batch, send or self.post

    def post(self, body):
        q = urllib.request.Request(self.url + "/api/embed", json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(q, timeout=120) as r:
            return json.load(r)

    def fit(self, texts):
        return self

    def __call__(self, texts):
        out = []
        for i in range(0, len(texts), self.batch):
            out += self.send({"model": self.model, "input": list(texts[i:i + self.batch])})["embeddings"]
        return unit(np.array(out, dtype=float))

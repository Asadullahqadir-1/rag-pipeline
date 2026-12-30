"""Find the nearest vectors. A plain product is fast enough for a hundred thousand chunks."""
import numpy as np


class Vectors:
    def __init__(self, embed, texts):
        self.embed = embed
        self.m = embed(texts) if len(texts) else np.zeros((0, 1))

    def search(self, question, k=10):
        if not len(self.m):
            return []
        score = self.m @ self.embed([question])[0]
        k = min(k, len(score))
        best = np.argpartition(-score, k - 1)[:k]
        return sorted(((int(i), float(score[i])) for i in best if score[i] > 0), key=lambda x: (-x[1], x[0]))

"""Search by words. Rare words count more, long texts count less."""
import math
from collections import Counter, defaultdict

from .words import words


class BM25:
    def __init__(self, texts, k1=1.4, b=.7):
        self.k1, self.b = k1, b
        self.where, self.size = defaultdict(list), []
        for i, text in enumerate(texts):
            count = Counter(words(text))
            self.size.append(sum(count.values()))
            for w, n in count.items():
                self.where[w].append((i, n))
        self.mean = sum(self.size) / max(1, len(self.size)) or 1

    def weight(self, w):
        n = len(self.where.get(w, ()))
        return math.log(1 + (len(self.size) - n + .5) / (n + .5))

    def search(self, question, k=10):
        score = defaultdict(float)
        for w in set(words(question)):
            for i, n in self.where.get(w, ()):
                score[i] += self.weight(w) * n * (self.k1 + 1) / (n + self.k1 * (1 - self.b + self.b * self.size[i] / self.mean))
        return sorted(score.items(), key=lambda x: (-x[1], x[0]))[:k]

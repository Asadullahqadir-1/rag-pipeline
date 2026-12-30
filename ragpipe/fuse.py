"""One list out of many. Scores of different searches cannot be compared, places in the list can."""
from collections import defaultdict


def fuse(lists, weights=None, k=60):
    """Reciprocal rank fusion."""
    score = defaultdict(float)
    for found, w in zip(lists, weights or [1] * len(lists)):
        for place, (i, _) in enumerate(found):
            score[i] += w / (k + place + 1)
    return sorted(score.items(), key=lambda x: (-x[1], x[0]))

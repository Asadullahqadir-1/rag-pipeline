"""The first search is fast and rough. This one looks at a few texts closely."""
from .words import words


def nearness(question, text):
    """How well the words of the question are covered, how close together they stand, and whether their order fits."""
    want, have = list(dict.fromkeys(words(question))), words(text)
    if not want or not have:
        return 0.
    spots = {w: [i for i, h in enumerate(have) if h == w] for w in want}
    found = [w for w in want if spots[w]]
    if not found:
        return 0.
    cover = len(found) / len(want)
    best = len(have)
    for start in spots[found[0]]:
        best = min(best, max(min(abs(i - start) for i in spots[w]) for w in found))
    pairs = sum(any(j == i + 1 for i in spots[a] for j in spots[b]) for a, b in zip(want, want[1:]))
    return .7 * cover + .2 / (1 + best / 5) + .1 * pairs / max(1, len(want) - 1)


def rerank(question, found, texts, keep=.5):
    """found: (index, score). The old place still counts a little."""
    top = max((s for _, s in found), default=1) or 1
    scored = [(i, (1 - keep) * nearness(question, texts[i]) + keep * s / top) for i, s in found]
    return sorted(scored, key=lambda x: (-x[1], x[0]))


def variety(found, texts, k=5, balance=.7):
    """Maximal marginal relevance: take the next best text that does not repeat what we already have."""
    sets = {i: set(words(texts[i])) for i, _ in found}
    same = lambda a, b: len(sets[a] & sets[b]) / max(1, len(sets[a] | sets[b]))
    left, out = dict(found), []
    while left and len(out) < k:
        i = max(left, key=lambda i: (balance * left[i] - (1 - balance) * max((same(i, j) for j, _ in out), default=0), -i))
        out.append((i, left.pop(i)))
    return out

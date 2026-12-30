"""How good is it? Numbers instead of a feeling."""
import json
from pathlib import Path


def recall(places, k):
    """Share of questions whose source is among the first k chunks. places: place of the right source, or None."""
    return sum(p is not None and p < k for p in places) / max(1, len(places))


def mrr(places):
    """1 when the right source is always first, 1/2 when it is always second."""
    return sum(1 / (p + 1) for p in places if p is not None) / max(1, len(places))

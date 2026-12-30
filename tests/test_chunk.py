import pytest

from ragpipe import chunk
from ragpipe.types import Document


def test_same_size():
    got = chunk.by_size(Document("a", "x" * 1000), 400, 100)
    assert [(c.start, c.end) for c in got] == [(0, 400), (300, 700), (600, 1000)]


def test_bad_overlap():
    with pytest.raises(ValueError):
        chunk.by_size(Document("a", "x"), 10, 10)

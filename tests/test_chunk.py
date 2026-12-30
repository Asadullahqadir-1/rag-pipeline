import pytest

from ragpipe import chunk
from ragpipe.types import Document


def test_same_size():
    got = chunk.by_size(Document("a", "x" * 1000), 400, 100)
    assert [(c.start, c.end) for c in got] == [(0, 400), (300, 700), (600, 1000)]


def test_bad_overlap():
    with pytest.raises(ValueError):
        chunk.by_size(Document("a", "x"), 10, 10)


def test_whole_sentences():
    doc = Document("a", "One is here. Two is here. Three is here. Four is here.")
    got = chunk.by_sentence(doc, 30, 14)
    assert [c.text for c in got] == ["One is here. Two is here.", "Two is here. Three is here.", "Three is here. Four is here."]
    assert all(doc.text[c.start:c.end] == c.text for c in got)


def test_a_very_long_sentence_stays_whole():
    assert len(chunk.by_sentence(Document("a", "word " * 300), 100, 0)) == 1


def test_headings():
    doc = Document("a.md", "Hello.\n# Fees\nPay 500.\n## Late\nPay 50 more.\n# Books\nTwo weeks.")
    assert [(c.heading, c.text) for c in chunk.by_heading(doc)] == [
        ("", "Hello."), ("Fees", "Pay 500."), ("Fees > Late", "Pay 50 more."), ("Books", "Two weeks.")]


def test_a_comment_in_code_is_no_heading():
    doc = Document("a.md", "# Run\n```\n# not a heading\nls\n```\nDone.")
    assert {c.heading for c in chunk.by_heading(doc)} == {"Run"}

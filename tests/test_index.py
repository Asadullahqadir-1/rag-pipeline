import pytest

from ragpipe.index import Index
from ragpipe.types import Document

DOCS = [Document("library.md", "# Library\n## Hours\nThe library opens at nine. It closes at five.\n## Fines\nA late book costs ten rupees a day."),
        Document("sports.md", "# Sports\nThe gym is open until ten at night. Members pay a monthly fee of 2000 rupees.")]


@pytest.mark.parametrize("question,name,word", [
    ("When does the library open?", "library.md", "nine"),
    ("What do I pay for a late book?", "library.md", "ten rupees"),
    ("How much is the gym memebrship?", "sports.md", "2000")])
def test_finds_the_right_chunk(question, name, word):
    best = Index.of(DOCS).search(question)[0][0]
    assert best.source == name and word in best.text


def test_empty_index():
    assert Index([]).search("x") == []


def test_one_way_of_searching():
    assert Index.of(DOCS).search("gym", how="keyword")[0][0].source == "sports.md"

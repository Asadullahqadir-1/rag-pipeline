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


def test_save_and_open(tmp_path):
    a = Index.of(DOCS)
    a.save(tmp_path / "x.json")
    b = Index.open(tmp_path / "x.json")
    assert [c.id for c, _ in a.search("late book")] == [c.id for c, _ in b.search("late book")]


def test_another_version(tmp_path):
    (tmp_path / "x.json").write_text('{"version": 9}')
    with pytest.raises(ValueError, match="again"):
        Index.open(tmp_path / "x.json")


def test_only_changes_are_read():
    from ragpipe.index import Library
    lib = Library()
    assert lib.update(DOCS)["changed"] == ["library.md", "sports.md"]
    before = lib.index
    assert lib.update(DOCS) == {"changed": [], "gone": [], "same": 2} and lib.index is before
    assert lib.update([Document("sports.md", "The gym is closed.")]) == {"changed": ["sports.md"], "gone": ["library.md"], "same": 0}
    assert lib.index.search("library") == []


def test_other_words_help():
    docs = [Document("a.md", "The annual charge is 900."), Document("b.md", "Our office is on the second floor."), Document("c.md", "The price of tea went up.")]
    assert "a.md" in [c.source for c, _ in Index.of(docs).search("What is the annual cost?", 2)]

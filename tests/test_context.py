from ragpipe.context import join, pack, tokens
from ragpipe.types import Chunk


def test_overlapping_chunks_become_one():
    text = "abcdefghij"
    got = join([Chunk(text[4:10], "a", 4, 10), Chunk(text[0:6], "a", 0, 6)])
    assert [(c.text, c.start, c.end) for c in got] == [(text, 0, 10)]


def test_other_files_stay_apart():
    assert len(join([Chunk("x", "a", 0, 5), Chunk("y", "b", 3, 8)])) == 2


def test_room_is_respected():
    found = [(Chunk("w" * 400, f"{i}", 0, 400), 1) for i in range(9)]
    assert len(pack(found, 350)) == 3


def test_a_big_chunk_does_not_block_a_small_one():
    found = [(Chunk("w" * 4000, "big", 0, 4000), 2), (Chunk("small", "small", 0, 5), 1)]
    assert [c.source for c in pack(found, 200)] == ["small"]


def test_urdu_needs_more_tokens():
    assert tokens("کتاب" * 10) > tokens("book" * 10)

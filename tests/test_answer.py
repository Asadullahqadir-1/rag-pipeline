from ragpipe.answer import UNKNOWN, extract
from ragpipe.types import Chunk

CHUNKS = [Chunk("The library opens at nine. Tea is free.", "a.md", 0, 39, "Library"), Chunk("The gym opens at six.", "b.md", 0, 21, "Gym")]


def test_best_sentence_with_its_number():
    assert extract("When does the library open?", CHUNKS).startswith("The library opens at nine. [1]")


def test_no_answer_is_said_openly():
    assert extract("Who won the world cup?", CHUNKS) == UNKNOWN and extract("x", []) == UNKNOWN

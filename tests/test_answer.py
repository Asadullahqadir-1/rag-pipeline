from ragpipe.answer import UNKNOWN, extract
from ragpipe.types import Chunk

CHUNKS = [Chunk("The library opens at nine. Tea is free.", "a.md", 0, 39, "Library"), Chunk("The gym opens at six.", "b.md", 0, 21, "Gym")]


def test_best_sentence_with_its_number():
    assert extract("When does the library open?", CHUNKS).startswith("The library opens at nine. [1]")


def test_no_answer_is_said_openly():
    assert extract("Who won the world cup?", CHUNKS) == UNKNOWN and extract("x", []) == UNKNOWN


def test_local_model_is_read_line_by_line():
    import io
    from ragpipe.answer import LocalModel
    asked = []

    def opener(q, timeout):
        asked.append(q)
        return io.BytesIO(b'{"response": "It is "}\n\n{"response": "nine. [1]", "done": true}\n')
    assert LocalModel(opener=opener)("hi") == "It is nine. [1]" and b'"temperature": 0' in asked[0].data

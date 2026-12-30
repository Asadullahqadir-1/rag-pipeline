from ragpipe.types import Chunk


def test_a_chunk_knows_where_it_came_from():
    assert Chunk("hello", "a.md", 10, 15).id == "a.md:10-15"

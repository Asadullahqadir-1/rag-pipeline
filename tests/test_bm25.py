from ragpipe.bm25 import BM25

TEXTS = ["The library is open from nine to five.", "Parking is free on Sundays.", "The library has a parking place for bikes, and the library is warm."]


def test_finds_the_right_text():
    assert BM25(TEXTS).search("when does the library open")[0][0] == 0


def test_rare_words_count_more():
    b = BM25(TEXTS)
    assert b.weight("sunday") > b.weight("library")


def test_unknown_words_find_nothing():
    assert BM25(TEXTS).search("elephant") == []


def test_no_texts():
    assert BM25([]).search("x") == []

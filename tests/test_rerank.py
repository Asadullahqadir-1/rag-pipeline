from ragpipe.rerank import nearness, rerank


def test_close_words_are_better():
    q = "late fee"
    assert nearness(q, "The late fee is 50.") > nearness(q, "He was late. After a long time in the queue at the desk somebody asked about a fee.")


def test_nothing_in_common():
    assert nearness("late fee", "sunny weather") == 0 and nearness("", "x") == 0


def test_order_changes():
    texts = ["fee", "the late fee is 50"]
    assert rerank("late fee", [(0, 1.), (1, .9)], texts)[0][0] == 1


def test_copies_wait():
    from ragpipe.rerank import variety
    texts = ["the fee is fifty rupees", "the fee is fifty rupees", "pay the fee at the bank"]
    assert [i for i, _ in variety([(0, 1.), (1, 1.), (2, .8)], texts, 2)] == [0, 2]

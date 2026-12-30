from ragpipe.evaluate import mrr, recall


def test_numbers():
    places = [0, 1, None, 0]
    assert recall(places, 1) == .5 and recall(places, 2) == .75 and mrr(places) == 2.5 / 4
    assert recall([], 3) == 0

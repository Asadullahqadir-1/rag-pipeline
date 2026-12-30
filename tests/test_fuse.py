from ragpipe.fuse import fuse


def test_found_by_both_wins():
    assert fuse([[(1, 9), (2, 8)], [(2, .3), (3, .2)]])[0][0] == 2


def test_weights():
    assert fuse([[(1, 9)], [(2, 9)]], [1, 2])[0][0] == 2


def test_nothing():
    assert fuse([[], []]) == []

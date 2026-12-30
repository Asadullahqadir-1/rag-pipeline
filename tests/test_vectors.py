from ragpipe.embed import LSA
from ragpipe.vectors import Vectors

from test_embed import TEXTS


def test_nearest_first():
    v = Vectors(LSA(3).fit(TEXTS), TEXTS)
    got = v.search("hospital", 3)
    assert {i for i, _ in got} == {0, 1, 2} and got[0][1] >= got[-1][1]


def test_more_wanted_than_there_is():
    assert len(Vectors(LSA(3).fit(TEXTS), TEXTS).search("fuel", 99)) <= len(TEXTS)

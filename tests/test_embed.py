import numpy as np

from ragpipe.embed import LSA

TEXTS = ["the doctor works in the hospital", "the nurse helps the doctor", "the nurse works in the hospital at night", "the pilot flies the plane", "the plane needs fuel", "the pilot checks the fuel"]


def test_words_that_appear_together_are_close():
    e = LSA(2).fit(TEXTS)
    a, b, c = e(["hospital", "nurse", "plane"])
    assert a @ b > .8 and a @ c < .3


def test_vectors_have_length_one():
    e = LSA(3).fit(TEXTS)
    assert np.allclose(np.linalg.norm(e(TEXTS), axis=1), 1)


def test_unknown_words_give_zero_not_an_error():
    assert not LSA(2).fit(TEXTS)(["zebra"]).any()


def test_spelling_mistakes():
    from ragpipe.embed import Letters
    a, b, c = Letters()(["registration", "registraton", "library"])
    assert a @ b > .6 and a @ c < .3


def test_ollama_is_asked_in_groups():
    from ragpipe.embed import Ollama
    asked = []

    def send(body):
        asked.append(len(body["input"]))
        return {"embeddings": [[3, 4]] * len(body["input"])}
    got = Ollama(batch=2, send=send)(["a", "b", "c"])
    assert asked == [2, 1] and np.allclose(got[0], [.6, .8])

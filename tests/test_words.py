from ragpipe.words import sentences

cut = lambda t: [t[a:b] for a, b in sentences(t)]


def test_sentences():
    assert cut("Dr. Khan came. He paid Rs. 500! Why?") == ["Dr. Khan came.", "He paid Rs. 500!", "Why?"]


def test_numbers_are_not_cut():
    assert cut("It costs 2.5 dollars. Fine.") == ["It costs 2.5 dollars.", "Fine."]


def test_urdu():
    assert cut("یہ کتاب ہے۔ وہ کہاں ہے؟") == ["یہ کتاب ہے۔", "وہ کہاں ہے؟"]

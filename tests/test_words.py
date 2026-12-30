from ragpipe.words import sentences

cut = lambda t: [t[a:b] for a, b in sentences(t)]


def test_sentences():
    assert cut("Dr. Khan came. He paid Rs. 500! Why?") == ["Dr. Khan came.", "He paid Rs. 500!", "Why?"]


def test_numbers_are_not_cut():
    assert cut("It costs 2.5 dollars. Fine.") == ["It costs 2.5 dollars.", "Fine."]


def test_urdu():
    assert cut("یہ کتاب ہے۔ وہ کہاں ہے؟") == ["یہ کتاب ہے۔", "وہ کہاں ہے؟"]


def test_word_forms_meet():
    from ragpipe.words import words
    assert words("The payments") == words("a payment")
    assert words("running") == words("runs") == ["run"]
    assert words("Café") == words("cafe")


def test_common_words_are_left_out():
    from ragpipe.words import words
    assert words("what is the fee") == ["fee"] and len(words("what is the fee", stop=False)) == 4

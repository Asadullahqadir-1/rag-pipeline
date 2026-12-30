from ragpipe.question import variants


def test_other_words():
    got = variants("What is the price?")
    assert got[0] == "What is the price?" and "What is the fee?" in got


def test_plural_is_found_too():
    assert "library timing" in variants("library hours")


def test_no_other_words():
    assert variants("Who is Ali?") == ["Who is Ali?"]


def test_follow_up():
    from ragpipe.question import whole
    assert whole("And on Sunday?", ["When does the library open?"]) == "And on Sunday (library open)"
    assert whole("How much does the gym cost?", ["When does the library open?"]) == "How much does the gym cost?"
    assert whole("Who is Ali?") == "Who is Ali?"

from ragpipe.question import variants


def test_other_words():
    got = variants("What is the price?")
    assert got[0] == "What is the price?" and "What is the fee?" in got


def test_plural_is_found_too():
    assert "library timing" in variants("library hours")


def test_no_other_words():
    assert variants("Who is Ali?") == ["Who is Ali?"]

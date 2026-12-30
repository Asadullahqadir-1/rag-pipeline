from ragpipe.__main__ import main


def test_ask(capsys):
    assert main(["ask", "examples/handbook", "How", "much", "is", "a", "late", "book?"]) == 0
    out = capsys.readouterr().out
    assert "10 rupees" in out and "library.md > Library > Fines" in out


def test_chat(capsys, monkeypatch):
    lines = iter(["What is the rent of a room?", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(lines))
    main(["chat", "examples/handbook"])
    assert "9,000" in capsys.readouterr().out


def test_measure(capsys):
    main(["measure", "examples/handbook", "examples/questions.json"])
    out = capsys.readouterr().out
    assert "recall@3" in out and "answers: right" in out

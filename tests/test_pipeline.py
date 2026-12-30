import pytest

from ragpipe.pipeline import Pipeline


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "library.md").write_text("# Library\nThe library opens at nine. On Sunday the library is closed.")
    (tmp_path / "gym.md").write_text("# Gym\nThe gym costs 2000 rupees a month.")
    return tmp_path


def test_answer_with_source(folder):
    p = Pipeline()
    assert p.add_folder(folder)["changed"] == ["gym.md", "library.md"]
    a = p.ask("How much does the gym cost?")
    assert "2000" in a.text and a.sources[0].source == "gym.md" and a.warnings == [] and a.known


def test_follow_up(folder):
    p = Pipeline()
    p.add_folder(folder)
    p.ask("When does the library open?")
    assert "closed" in p.ask("And on Sunday?").text


def test_unknown(folder):
    p = Pipeline()
    p.add_folder(folder)
    a = p.ask("Who is the president of France?")
    assert not a.known and a.sources == []


def test_a_model_that_invents_is_caught(folder):
    p = Pipeline(model=lambda prompt: "The gym costs 9999 rupees. [1]")
    p.add_folder(folder)
    assert "9999" in p.ask("How much does the gym cost?").warnings[0]

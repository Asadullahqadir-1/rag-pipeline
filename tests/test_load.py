import pytest

from ragpipe.load import load


def test_text_with_windows_line_ends(tmp_path):
    (tmp_path / "a.txt").write_bytes(b"one\r\ntwo")
    assert load(tmp_path / "a.txt").text == "one\ntwo"


def test_old_windows_letters(tmp_path):
    (tmp_path / "a.txt").write_bytes("café".encode("cp1252"))
    assert load(tmp_path / "a.txt").text == "café"


def test_unknown_files_are_refused(tmp_path):
    (tmp_path / "a.exe").write_bytes(b"")
    with pytest.raises(ValueError, match=".exe"):
        load(tmp_path / "a.exe")

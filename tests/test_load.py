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


def test_web_page(tmp_path):
    (tmp_path / "a.html").write_text("<nav>Home</nav><h2>Fees</h2><p>The fee is <b>500</b>.</p><script>x=1</script>")
    assert load(tmp_path / "a.html").text == "## Fees\n\nThe fee is 500."


def test_table(tmp_path):
    (tmp_path / "a.csv").write_text("city;people\nLahore;13000000\nGilgit;\n")
    assert load(tmp_path / "a.csv").text == "city: Lahore; people: 13000000\ncity: Gilgit"


def test_json(tmp_path):
    (tmp_path / "a.json").write_text('{"shop": {"name": "Ali", "open": [9, 17], "x": null}}')
    assert load(tmp_path / "a.json").text == "shop.name: Ali\nshop.open[0]: 9\nshop.open[1]: 17"


def test_folder(tmp_path):
    from ragpipe.load import load_folder
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.md").write_text("# B")
    (tmp_path / "a.json").write_text("{broken")
    (tmp_path / "c.txt").write_text("  ")
    docs, bad = load_folder(tmp_path)
    assert [d.name for d in docs] == ["sub/b.md"] and [n for n, _ in bad] == ["a.json", "c.txt"]

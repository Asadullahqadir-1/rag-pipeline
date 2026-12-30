from ragpipe.evaluate import mrr, recall


def test_numbers():
    places = [0, 1, None, 0]
    assert recall(places, 1) == .5 and recall(places, 2) == .75 and mrr(places) == 2.5 / 4
    assert recall([], 3) == 0


def test_search_quality_does_not_fall():
    import json
    from ragpipe.evaluate import compare
    from ragpipe.index import Index
    from ragpipe.load import load_folder
    rows = {r["how"]: r for r in compare(Index.of(load_folder("examples/handbook")[0]), json.load(open("examples/questions.json")))}
    assert rows["all"]["recall@3"] >= .85 and rows["all"]["mrr"] >= .85 and len(rows) == 4


def test_never_invents_on_the_example():
    from ragpipe.evaluate import report
    _, a = report("examples/handbook", "examples/questions.json")
    assert a["invented"] == 0 and a["honest"] == 2 and a["right"] >= 9

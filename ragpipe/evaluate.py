"""How good is it? Numbers instead of a feeling."""
import json
from pathlib import Path


def recall(places, k):
    """Share of questions whose source is among the first k chunks. places: place of the right source, or None."""
    return sum(p is not None and p < k for p in places) / max(1, len(places))


def mrr(places):
    """1 when the right source is always first, 1/2 when it is always second."""
    return sum(1 / (p + 1) for p in places if p is not None) / max(1, len(places))


def places(index, questions, how="all", k=10):
    out = []
    for q in questions:
        if q["source"]:
            found = [c for c, _ in index.search(q["q"], k, how=how)]
            out.append(next((i for i, c in enumerate(found) if c.source == q["source"] and q["answer"].lower() in f"{c.heading} {c.text}".lower()), None))
    return out


def compare(index, questions):
    rows = []
    for how in ("keyword", "meaning", "letters", "all"):
        p = places(index, questions, how)
        rows.append({"how": how, "recall@1": recall(p, 1), "recall@3": recall(p, 3), "mrr": mrr(p)})
    return rows


def answers(pipe, questions):
    """right: the answer is in the text. silent: it said 'I do not know' although it could know. invented: it answered a question that has no answer."""
    out = {"right": 0, "wrong": 0, "silent": 0, "invented": 0, "honest": 0, "misses": []}
    for q in questions:
        pipe.history.clear()
        a = pipe.ask(q["q"])
        kind = ("invented" if a.known else "honest") if not q["answer"] else "silent" if not a.known else "right" if q["answer"].lower() in a.text.lower() else "wrong"
        out[kind] += 1
        if kind in ("wrong", "silent", "invented"):
            out["misses"].append((kind, q["q"], a.text))
    return out


def report(folder, file, model=None, embed=None):
    from .pipeline import Pipeline
    questions = json.loads(Path(file).read_text(encoding="utf-8"))
    pipe = Pipeline(model, embed)
    pipe.add_folder(folder)
    return compare(pipe.library.index, questions), answers(pipe, questions)

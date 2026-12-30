"""python -m ragpipe ask FOLDER "question"   or   python -m ragpipe chat FOLDER"""
import argparse
import sys

from .answer import LocalModel
from .embed import Ollama
from .evaluate import report
from .pipeline import Pipeline


def show(a):
    print(a.text)
    for i, c in enumerate(a.sources, 1):
        print(f"  {c.source}{' > ' + c.heading if c.heading else ''} (letters {c.start} to {c.end})")
    for w in a.warnings:
        print(f"  careful: {w}")


def main(args=None):
    p = argparse.ArgumentParser(prog="ragpipe")
    p.add_argument("what", choices=["ask", "chat", "measure"])
    p.add_argument("folder")
    p.add_argument("question", nargs="*")
    p.add_argument("--model", help="a local Ollama model, for example qwen2.5:3b")
    p.add_argument("--embed", help="a local embedding model, for example nomic-embed-text")
    o = p.parse_args(args)
    model, embed = LocalModel(o.model) if o.model else None, Ollama(o.embed) if o.embed else None
    if o.what == "measure":
        rows, a = report(o.folder, " ".join(o.question), model, embed)
        print(f"{'search':10}{'recall@1':>10}{'recall@3':>10}{'mrr':>8}")
        for r in rows:
            print(f"{r['how']:10}{r['recall@1']:>10.2f}{r['recall@3']:>10.2f}{r['mrr']:>8.2f}")
        print("answers:", ", ".join(f"{k} {v}" for k, v in a.items() if k != "misses"))
        for kind, q, text in a["misses"]:
            print(f"  {kind}: {q}\n     {text}")
        return 0
    pipe = Pipeline(model, embed)
    got = pipe.add_folder(o.folder)
    for name, why in got["bad"]:
        print(f"could not read {name}: {why}", file=sys.stderr)
    if o.what == "ask":
        show(pipe.ask(" ".join(o.question)))
        return 0
    print(f"{len(got['changed'])} files. Ask something. An empty line ends the talk.")
    while q := input("> ").strip():
        show(pipe.ask(q))
    return 0


if __name__ == "__main__":
    sys.exit(main())

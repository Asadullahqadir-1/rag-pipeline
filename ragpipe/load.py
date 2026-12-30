"""Files to documents."""
import csv
import io
import json
import re
from html.parser import HTMLParser
from pathlib import Path

from .types import Document

READERS = {}


def reader(*endings):
    def keep(f):
        for e in endings:
            READERS[e] = f
        return f
    return keep


def decode(raw):
    for how in ("utf-8-sig", "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "cp1252", "latin-1"):
        try:
            return raw.decode(how)
        except UnicodeDecodeError:
            continue


@reader(".txt", ".md", ".rst")
def read_text(raw):
    return decode(raw).replace("\r\n", "\n")


def load(path):
    path = Path(path)
    if path.suffix.lower() not in READERS:
        raise ValueError(f"I cannot read {path.suffix or 'files without an ending'}. I know: {', '.join(sorted(READERS))}")
    return Document(path.name, READERS[path.suffix.lower()](path.read_bytes()))


class Page(HTMLParser):
    SKIP, BLOCK = {"script", "style", "nav", "footer", "aside", "noscript", "svg"}, {"p", "div", "li", "br", "tr", "section", "article", "table", "ul", "ol"}

    def __init__(self):
        super().__init__()
        self.out, self.quiet = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.quiet += 1
        elif re.fullmatch("h[1-6]", tag):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.quiet = max(0, self.quiet - 1)
        elif re.fullmatch("h[1-6]", tag) or tag == "p":
            self.out.append("\n\n")

    def handle_data(self, data):
        if not self.quiet:
            self.out.append(re.sub(r"\s+", " ", data))


@reader(".html", ".htm")
def read_html(raw):
    page = Page()
    page.feed(decode(raw))
    lines = [x.strip() for x in "".join(page.out).split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


@reader(".csv")
def read_csv(raw):
    text = decode(raw)
    try:
        how = csv.Sniffer().sniff(text[:2000], ",;\t|")
    except csv.Error:
        how = csv.excel
    rows = list(csv.DictReader(io.StringIO(text), dialect=how))
    return "\n".join("; ".join(f"{k}: {v}" for k, v in row.items() if k and v) for row in rows)


def flat(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from flat(v, f"{path}.{k}" if path else str(k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from flat(v, f"{path}[{i}]")
    elif value is not None:
        yield f"{path}: {value}"


@reader(".json")
def read_json(raw):
    return "\n".join(flat(json.loads(decode(raw))))


def load_folder(folder, skip=(".git", "node_modules", "__pycache__")):
    """All readable files below a folder, and a list of (name, reason) for the others."""
    folder, docs, bad = Path(folder), [], []
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or any(p in skip for p in path.parts) or path.suffix.lower() not in READERS:
            continue
        name = path.relative_to(folder).as_posix()
        try:
            doc = load(path)
        except (ValueError, OSError) as e:
            bad.append((name, str(e)))
            continue
        if doc.text.strip():
            docs.append(Document(name, doc.text))
        else:
            bad.append((name, "empty"))
    return docs, bad

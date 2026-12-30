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

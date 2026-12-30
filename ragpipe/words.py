"""Letters, words and sentences."""
import re
import unicodedata

SHORT = {"mr", "mrs", "dr", "prof", "e.g", "i.e", "etc", "vs", "no", "fig", "st", "rs", "approx"}


def sentences(text):
    """(start, end) of every sentence."""
    out, start = [], 0
    for m in re.finditer(r"[.!?۔؟]+[\"')\]]*(?=\s|$)|\n\s*\n", text):
        before = re.search(r"([\w.]+)\.?$", text[start:m.start()])
        if m.group().startswith(".") and before and before.group(1).lower() in SHORT:
            continue
        a, b = start, m.end()
        if text[a:b].strip():
            out.append((a + len(text[a:b]) - len(text[a:b].lstrip()), a + len(text[a:b].rstrip())))
        start = m.end()
    if text[start:].strip():
        rest = text[start:]
        out.append((start + len(rest) - len(rest.lstrip()), start + len(rest.rstrip())))
    return out

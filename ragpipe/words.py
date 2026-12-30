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


STOP = set("a an the of to in on at by for and or is are was were be been it its this that these those as with from what which who when where how why do does did can i you he she we they my your his her our their there".split())


def stem(w):
    """Take off the most common English endings. Rough, but the same on both sides."""
    if len(w) > 3:
        for end, new in (("ies", "y"), ("sses", "ss"), ("ing", ""), ("edly", ""), ("ed", ""), ("es", ""), ("ly", ""), ("s", "")):
            if w.endswith(end) and len(w) - len(end) >= 3 and not (end == "s" and w.endswith("ss")):
                w = w[: -len(end)] + new
                break
        if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "lsz":
            w = w[:-1]
        if len(w) > 4 and w.endswith("e"):
            w = w[:-1]
    return w


def words(text, stop=True):
    text = "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c))
    return [stem(w) for w in re.findall(r"[^\W_]+", text) if not (stop and w in STOP)]

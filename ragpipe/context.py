"""What the model gets to read."""


def tokens(text):
    """A good guess: four letters are one token in English, two in Urdu, Arabic or Chinese."""
    wide = sum(ord(c) > 0x2FF for c in text)
    return (len(text) - wide) // 4 + wide // 2 + 1


def join(chunks):
    """Chunks that touch or overlap in the same file become one."""
    out = []
    for c in sorted(chunks, key=lambda c: (c.source, c.start)):
        last = out[-1] if out else None
        if last and last.source == c.source and last.heading == c.heading and c.start <= last.end:
            if c.end > last.end:
                last = out[-1] = type(c)(last.text + c.text[last.end - c.start:], c.source, last.start, c.end, c.heading)
        else:
            out.append(c)
    return out


def pack(found, room=1500):
    """Take chunks from the best down while there is room. Returns numbered blocks."""
    take, used = [], 0
    for c, _ in found:
        n = tokens(c.text) + 12
        if used + n <= room:
            take.append(c)
            used += n
    rank = {c.id: i for i, (c, _) in enumerate(found)}
    first = lambda c: min(i for i, (x, _) in enumerate(found) if x.source == c.source and x.start < c.end and x.end > c.start)
    return sorted(join(take), key=first) if rank else []

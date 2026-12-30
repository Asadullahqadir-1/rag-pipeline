"""Make the question easier to answer before the search starts."""
import re

from .words import words

SAME = [{"price", "cost", "fee", "charge", "pay"}, {"open", "hours", "timing", "schedule"}, {"phone", "telephone", "mobile", "contact"}, {"fine", "penalty"},
        {"begin", "start"}, {"end", "finish", "close"}, {"buy", "purchase"}, {"teacher", "professor", "lecturer", "instructor"}, {"return", "refund"}]


def variants(question, groups=SAME):
    """The question and the same question with words that mean the same."""
    out = [question]
    for w in re.findall(r"\w+", question.lower()):
        for g in groups:
            hit = next((x for x in g if words(x) == words(w)), None)
            if hit:
                out += [re.sub(rf"\b{re.escape(w)}\b", x, question, flags=re.I) for x in sorted(g) if x != hit]
    return list(dict.fromkeys(out))


POINTS = re.compile(r"\b(it|its|they|them|their|he|she|his|her|that|those|this|these|there)\b", re.I)


def whole(question, history=()):
    """Add the subject of the last question when this one cannot stand alone."""
    if not history:
        return question
    own = words(question)
    if len(own) >= 3 and not POINTS.search(question):
        return question
    extra = [w for w in re.findall(r"\w+", history[-1]) if words(w) and words(w)[0] not in own]
    return question.rstrip("?. ") + " (" + " ".join(extra) + ")" if extra else question

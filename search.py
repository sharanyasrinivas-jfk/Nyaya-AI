"""Tiny BM25 search, no dependencies."""
import math
import re
from collections import Counter


STOP = set("a an the is are was be to of in on for and or it this that does do can how what when within after".split())


def tokens(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]


def search(question, passages, k=3):
    if not passages:
        return []
    docs = [Counter(tokens(p["text"])) for p in passages]
    avg = sum(sum(d.values()) for d in docs) / len(docs) or 1
    scored = []
    for p, d in zip(passages, docs):
        score = 0.0
        for t in set(tokens(question)):
            n = sum(t in x for x in docs)
            if d[t]:
                idf = math.log(1 + (len(docs) - n + 0.5) / (n + 0.5))
                score += idf * d[t] * 2.5 / (d[t] + 1.5 * (0.25 + 0.75 * sum(d.values()) / avg))
        if score > 0:
            scored.append((score, p))
    return [p for _, p in sorted(scored, key=lambda s: -s[0])[:k]]

import json
import os

from engine import ROOT, claude, load_passages, verify
from search import search


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def retrieval(passages, k):
    qs = read("questions.json")
    return sum(x["id"] in [p["id"] for p in search(x["q"], passages, k)] for x in qs) / len(qs)


if __name__ == "__main__":
    passages = load_passages()
    for k in (1, 3, 6):
        print(f"Retrieval hit@{k}: {retrieval(passages, k):.0%}")
    if os.environ.get("ANTHROPIC_API_KEY"):
        text = {p["id"]: p["text"] for p in passages}
        traps = read("traps.json")
        got = [(t["label"], verify(text[t["id"]], t["claim"], claude)) for t in traps]
        bad = [g for want, g in got if want == "unsupported"]
        good = [g for want, g in got if want == "supported"]
        print(f"False claims caught: {sum(g != 'supported' for g in bad)}/{len(bad)}")
        print(f"True claims wrongly flagged: {sum(g != 'supported' for g in good)}/{len(good)}")
    else:
        print("Set ANTHROPIC_API_KEY to test the verifier.")

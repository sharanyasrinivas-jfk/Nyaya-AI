import json
from datetime import date
from pathlib import Path

from deadlines import timeline
from search import search


def ask(label, optional=False):
    while True:
        s = input(f"{label} (YYYY-MM-DD{', Enter to skip' if optional else ''}): ").strip()
        if optional and not s:
            return None
        try:
            return date.fromisoformat(s)
        except ValueError:
            print("Invalid date.")


def main():
    args = [ask("Cheque date"), ask("Presented to bank"), ask("Told it bounced"),
            ask("Notice sent", True), ask("Notice received", True)]
    try:
        dates, warnings = timeline(*args)
    except ValueError as e:
        return print(e)
    for k, v in dates.items():
        print(f"{k.replace('_', ' ')}: {v}")
    for w in warnings:
        print("WARNING:", w)
    passages = json.loads((Path(__file__).parent / "passages.json").read_text())
    while q := input("\nQuestion (Enter to quit): ").strip():
        hits = search(q, passages)
        for p in hits:
            print(f"[{p['id']}] {p['text']}")
        if not hits:
            print("No supporting passage found.")


if __name__ == "__main__":
    main()

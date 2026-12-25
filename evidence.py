"""Compare cheque details across documents. Run: python evidence.py FOLDER
Pattern matching only: it can miss values, and a mismatch is not proof of an error."""
import re
import sys
from decimal import Decimal
from pathlib import Path

from engine import read_pdf

PATTERNS = {
    "cheque number": r"(?i)cheque\s*(?:no\.?|number)\s*[:\-]?\s*(\d{6})(?!\d)",
    "cheque date": r"(?i)cheque\b[^\n]{0,40}?\bdated\s*[:\-]?\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4})",
    "amount": r"(?:Rs\.?|INR|₹)\s*(\d[\d,]*(?:\.\d{1,2})?)",
}


def normalise(field, value):
    if field == "amount":
        return str(Decimal(value.replace(",", "")).quantize(Decimal("0.01")))
    if field == "cheque date":  # Indian day-month-year order
        d, m, y = re.split(r"[./-]", value)
        return f"{y}-{int(m):02}-{int(d):02}"
    return value


def extract(name, text):
    return [(field, normalise(field, m.group(1)), f"{name}, line {n}", line.strip())
            for n, line in enumerate(text.splitlines(), 1)
            for field, pattern in PATTERNS.items()
            for m in re.finditer(pattern, line)]


def compare(documents):
    found = [item for name, text in documents.items() for item in extract(name, text)]
    report = {}
    for field in PATTERNS:
        items = [i for i in found if i[0] == field]
        values = {i[1] for i in items}
        missing = [n for n in documents if not any(i[2].startswith(n + ", line") for i in items)]
        report[field] = {"status": "not found" if not values else "CHECK: differs" if len(values) > 1
                         else "consistent where found", "sources": items, "not_found_in": missing}
    return report


def main(folder):
    documents = {f.name: read_pdf(f) if f.suffix.lower() == ".pdf" else f.read_text(encoding="utf-8")
                 for f in sorted(Path(folder).iterdir()) if f.suffix.lower() in (".pdf", ".txt")}
    for field, r in compare(documents).items():
        print(f"\n{field.upper()}: {r['status']}")
        for _, value, where, line in r["sources"]:
            print(f"  {value}  [{where}] {line}")
        if r["not_found_in"]:
            print("  Not found in:", ", ".join(r["not_found_in"]))


if __name__ == "__main__":
    main(sys.argv[1])

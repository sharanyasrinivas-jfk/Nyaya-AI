"""Find Indian case citations and treatment words. Flags are for human review only."""
import re

CITATION = re.compile(
    r"\(\d{4}\)\s*\d+\s*SCC\s*\d+|AIR\s*\d{4}\s*(?:SC|[A-Z][a-z]{2,3})\s*\d+|"
    r"\b\d{4}\s*INSC\s*\d+|\b\d{4}:[A-Z]{2,6}(?:-[A-Z]{2})?:\d+(?:-DB|-FB)?")
TREATMENT = re.compile(r"\b(overrul\w+|distinguish\w+|per incuriam|not (?:a )?good law|"
                       r"referred to (?:a )?larger bench)", re.I)


def analyse(text):
    return {"citations": CITATION.findall(text),
            "review_flags": sorted({m.lower() for m in TREATMENT.findall(text)})}


def graph(passages):
    """Map each citation to the paragraphs mentioning it, with treatment words found there."""
    out = {}
    for p in passages:
        found = analyse(p["text"])
        for c in found["citations"]:
            out.setdefault(c, []).append({"paragraph": p["id"], "review_flags": found["review_flags"]})
    return out

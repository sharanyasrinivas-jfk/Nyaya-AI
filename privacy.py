"""Pattern-based masking. It does NOT catch names or addresses."""
import re

RULES = [("EMAIL", r"[\w.+-]+@[\w-]+\.[\w.]+"), ("PAN", r"\b[A-Z]{5}\d{4}[A-Z]\b"),
         ("AADHAAR", r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b"),
         ("PHONE", r"(?<!\d)(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)"),
         ("ACCOUNT", r"(?i)(?<=account no\. )\d{9,18}")]


def mask(text):
    for label, pattern in RULES:
        text = re.sub(pattern, f"[{label}]", text)
    return text

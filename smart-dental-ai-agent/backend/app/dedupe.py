"""Duplicate candidates are flagged for review, never merged automatically."""
import re
from urllib.parse import urlparse


def text(v):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", (v or "").lower()).split())


def phone(v):
    digits = re.sub(r"\D", "", v or "")
    return digits[-10:] if len(digits) >= 10 else ""


def domain(v):
    if not v:
        return ""
    host = urlparse(v if "//" in v else "//" + v).hostname or ""
    return host.removeprefix("www.")


def matches(a: dict, b: dict) -> list:
    checks = {"name": text, "website": domain, "phone": phone, "address": text}
    return [k for k, f in checks.items() if f(a.get(k)) and f(a.get(k)) == f(b.get(k))]

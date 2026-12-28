"""Transparent 0-100 lead score. A signal is True (problem seen), False, or None (unknown)."""
WEIGHTS = {"no_website": 25, "outdated_website": 15, "no_online_booking": 12,
           "broken_booking": 15, "no_chatbot": 5, "no_inquiry_form": 5,
           "poor_mobile": 7, "slow_website": 5, "weak_local_seo": 8, "no_whatsapp": 3,
           "poor_social": 3, "competitor_advantage": 5, "security_issue": 5}
NEEDS_SITE = {"outdated_website", "broken_booking", "no_chatbot", "no_inquiry_form",
              "poor_mobile", "slow_website", "weak_local_seo", "security_issue"}


def score(signals: dict) -> dict:
    unknown_keys = set(signals) - set(WEIGHTS)
    if unknown_keys:
        raise ValueError(f"Unknown signals: {sorted(unknown_keys)}")
    if signals.get("no_website") is True:
        applicable = set(WEIGHTS) - NEEDS_SITE
    else:
        # broken booking and no booking overlap: count only one
        drop = "broken_booking" if signals.get("no_online_booking") is True else "no_online_booking"
        applicable = set(WEIGHTS) - {"no_website", drop}
    hits = {k: WEIGHTS[k] for k in WEIGHTS if k in applicable and signals.get(k) is True}
    value = round(100 * sum(hits.values()) / sum(WEIGHTS[k] for k in applicable))
    category = ("Very High" if value >= 80 else "High" if value >= 60
                else "Medium" if value >= 40 else "Low")
    return {"score": value, "category": category, "qualified": value >= 60, "reasons": hits}

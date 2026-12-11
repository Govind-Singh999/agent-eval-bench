"""Bounded model-choice validation. No tool execution or arbitrary output parsing."""
import math

LABELS = ("A", "B", "C", "D")


def select(scores, margin=0.0):
    """Select a valid label only, or abstain on ambiguity/nonfinite scores."""
    if not isinstance(scores, dict) or not 2 <= len(scores) <= 4:
        raise ValueError("two to four labels required")
    if set(scores) != set(LABELS[:len(scores)]):
        raise ValueError("labels must be consecutive A-D")
    if type(margin) not in (int, float) or not math.isfinite(margin) or margin < 0:
        raise ValueError("invalid margin")
    if any(type(x) not in (int, float) or not math.isfinite(x) for x in scores.values()):
        raise ValueError("nonfinite or invalid score")
    ranked = sorted(scores.items(), key=lambda pair: pair[1], reverse=True)
    gap = ranked[0][1] - ranked[1][1]
    if not math.isfinite(gap):
        raise ValueError("invalid score gap")
    return {"label": ranked[0][0] if gap > margin else None, "margin": gap}


def validate_label(raw, options):
    """No substring matching or correction from expected answer."""
    if not isinstance(raw, str) or raw.strip() not in options:
        return None
    return raw.strip()


def evaluate(rows):
    n = len(rows)
    if not n:
        raise ValueError("empty evaluation")
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate task IDs")
    accepted = sum(row["selected"] is not None for row in rows)
    correct = sum(row["selected"] == row["expected"] for row in rows)
    raw_correct = sum(row["raw"].strip() == row["expected"] for row in rows)
    raw_valid = sum(row["raw_valid"] is not None for row in rows)
    return {"n": n, "raw_exact": raw_correct / n, "raw_valid": raw_valid / n,
            "constrained_exact": correct / n, "coverage": accepted / n,
            "selective_accuracy": correct / accepted if accepted else None,
            "abstentions": n - accepted}

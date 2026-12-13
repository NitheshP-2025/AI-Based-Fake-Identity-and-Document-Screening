"""Combine module suspicion scores into a final risk score and verdict."""
from typing import Dict

import config
from src.models import ModuleResult


def compute_risk(results: Dict[str, ModuleResult]) -> dict:
    available = {k: v for k, v in results.items() if k in config.WEIGHTS}
    if not available:
        return {"risk_score": 0.0, "verdict": "REVIEW", "reason": "no module produced a result"}

    total_weight = sum(config.WEIGHTS[k] for k in available)
    score = sum(config.WEIGHTS[k] * available[k].suspicion for k in available) / total_weight * 100

    # Hard-failure floor: one very suspicious module must not be averaged away
    worst = max(r.suspicion for r in available.values())
    score = max(score, worst * 70)

    if score >= config.REJECT_THRESHOLD:
        verdict = "REJECT"
    elif score >= config.REVIEW_THRESHOLD:
        verdict = "REVIEW"
    else:
        verdict = "ACCEPT"
    return {
        "risk_score": round(score, 2),
        "verdict": verdict,
        "module_scores": {k: round(v.suspicion * 100, 2) for k, v in available.items()},
    }

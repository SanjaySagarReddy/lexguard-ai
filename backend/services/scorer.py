"""Risk scoring engine — weighted scoring system for contract clauses."""


CATEGORY_WEIGHTS = {
    "intellectual_property": 1.4,
    "non_compete": 1.3,
    "arbitration": 1.2,
    "liability": 1.2,
    "termination": 1.1,
    "indemnification": 1.1,
    "privacy_data": 1.0,
    "payment": 0.9,
    "confidentiality": 0.8,
    "renewal_auto": 0.7,
    "governing_law": 0.6,
    "other": 0.5,
}

RISK_LEVEL_SCORES = {
    "critical": 90,
    "high": 70,
    "medium": 45,
    "low": 20,
    "neutral": 0,
}


def compute_risk_score(clauses: list) -> dict:
    """
    Weighted risk scoring system.
    Different clause categories carry different weight multipliers.
    """
    if not clauses:
        return {"overall_score": 0, "overall_level": "neutral", "category_breakdown": {}}

    weighted_scores = []
    category_breakdown = {}

    for clause in clauses:
        weight = CATEGORY_WEIGHTS.get(clause.get("category", "other"), 0.5)
        score = clause.get(
            "risk_score", RISK_LEVEL_SCORES.get(clause.get("risk_level", "neutral"), 0)
        )
        weighted_scores.append(score * weight)

        cat = clause.get("category", "other")
        if cat not in category_breakdown:
            category_breakdown[cat] = []
        category_breakdown[cat].append(score)

    overall = min(100, sum(weighted_scores) / len(weighted_scores))

    return {
        "overall_score": round(overall),
        "overall_level": score_to_level(overall),
        "category_breakdown": {
            cat: round(sum(scores) / len(scores))
            for cat, scores in category_breakdown.items()
        },
        "total_clauses": len(clauses),
        "risk_distribution": _get_risk_distribution(clauses),
    }


def score_to_level(score: float) -> str:
    """Convert numeric score to risk level string."""
    if score >= 75:
        return "critical"
    if score >= 55:
        return "high"
    if score >= 35:
        return "medium"
    if score >= 15:
        return "low"
    return "neutral"


def _get_risk_distribution(clauses: list) -> dict:
    """Count clauses by risk level."""
    distribution = {"critical": 0, "high": 0, "medium": 0, "low": 0, "neutral": 0}
    for clause in clauses:
        level = clause.get("risk_level", "neutral")
        if level in distribution:
            distribution[level] += 1
    return distribution

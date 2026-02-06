"""Section 2: Management Assessment analysis."""

from utils.formatting import fmt_currency, fmt_percent


def analyze_management(data: dict) -> dict:
    """Produce structured management assessment."""
    result = {
        "officers": data.get("officers", []),
        "insider_ownership": data.get("insider_pct"),
        "governance_scores": {
            "overall_risk": data.get("governance_score"),
            "audit_risk": data.get("audit_risk"),
            "board_risk": data.get("board_risk"),
            "compensation_risk": data.get("compensation_risk"),
            "shareholder_rights_risk": data.get("shareholder_rights_risk"),
        },
        "guidance_track_record": _analyze_guidance(data.get("guidance_history", {})),
        "incentive_alignment": _assess_incentive_alignment(data),
        "succession_assessment": _assess_succession(data),
    }
    return result


def _analyze_guidance(guidance_history: dict) -> dict:
    """Analyze management's track record vs guidance."""
    earnings = guidance_history.get("earnings_history", [])
    result = {
        "total_quarters": len(earnings),
        "beats": 0,
        "misses": 0,
        "in_line": 0,
        "avg_surprise_pct": None,
        "consistency_rating": "Insufficient Data",
        "detail": [],
    }

    surprises = []
    for e in earnings:
        surprise = e.get("surprise")
        if surprise is not None:
            try:
                s = float(surprise)
                surprises.append(s)
                if s > 1.0:
                    result["beats"] += 1
                elif s < -1.0:
                    result["misses"] += 1
                else:
                    result["in_line"] += 1
                result["detail"].append({
                    "date": e.get("date", ""),
                    "estimate": e.get("estimate"),
                    "actual": e.get("actual"),
                    "surprise_pct": s,
                })
            except (TypeError, ValueError):
                pass

    if surprises:
        result["avg_surprise_pct"] = sum(surprises) / len(surprises)
        beat_rate = result["beats"] / len(surprises) if surprises else 0
        if beat_rate >= 0.75:
            result["consistency_rating"] = "Strong (consistently beats)"
        elif beat_rate >= 0.5:
            result["consistency_rating"] = "Good (mostly beats)"
        elif result["misses"] > result["beats"]:
            result["consistency_rating"] = "Weak (frequent misses)"
        else:
            result["consistency_rating"] = "Mixed"

    return result


def _assess_incentive_alignment(data: dict) -> dict:
    """Assess management incentive alignment with shareholders."""
    officers = data.get("officers", [])
    insider_pct = data.get("insider_pct")

    result = {
        "skin_in_game": "Unknown",
        "compensation_flags": [],
        "alignment_score": None,  # 1-5 scale
    }

    # Insider ownership assessment
    if insider_pct is not None:
        if insider_pct > 0.10:
            result["skin_in_game"] = "High (>10% insider ownership)"
            score = 5
        elif insider_pct > 0.05:
            result["skin_in_game"] = "Moderate (5-10% insider ownership)"
            score = 4
        elif insider_pct > 0.01:
            result["skin_in_game"] = "Low (1-5% insider ownership)"
            score = 3
        else:
            result["skin_in_game"] = "Minimal (<1% insider ownership)"
            score = 2
    else:
        score = None

    # Compensation analysis
    for o in officers:
        total_pay = o.get("total_pay")
        exercised = o.get("exercised_value")
        if total_pay and exercised and exercised > total_pay * 3:
            result["compensation_flags"].append(
                f"{o['name']}: High option exercise vs base ({fmt_currency(exercised)} exercised)"
            )

    # Governance risk check
    comp_risk = data.get("compensation_risk")
    if comp_risk is not None and comp_risk >= 8:
        result["compensation_flags"].append(
            f"Elevated compensation risk score: {comp_risk}/10"
        )
        if score:
            score = max(1, score - 1)

    result["alignment_score"] = score
    return result


def _assess_succession(data: dict) -> dict:
    """Assess succession planning and bench strength."""
    officers = data.get("officers", [])
    result = {
        "team_size": len(officers),
        "age_profile": [],
        "depth_assessment": "Unknown",
        "key_person_risk": "Unknown",
    }

    ages = []
    ceo_age = None
    for o in officers:
        age = o.get("age")
        if age:
            ages.append(age)
            result["age_profile"].append({
                "name": o["name"],
                "title": o["title"],
                "age": age,
            })
            if "ceo" in o.get("title", "").lower() or "chief executive" in o.get("title", "").lower():
                ceo_age = age

    if ages:
        avg_age = sum(ages) / len(ages)
        if ceo_age and ceo_age > 65:
            result["key_person_risk"] = "Elevated (CEO age > 65)"
        elif ceo_age and ceo_age > 58:
            result["key_person_risk"] = "Moderate (CEO approaching retirement)"
        elif ceo_age:
            result["key_person_risk"] = "Low"

        if len(officers) >= 6:
            result["depth_assessment"] = "Strong bench (6+ disclosed officers)"
        elif len(officers) >= 3:
            result["depth_assessment"] = "Adequate bench (3-5 disclosed officers)"
        else:
            result["depth_assessment"] = "Thin bench (<3 disclosed officers)"
    else:
        result["depth_assessment"] = "Limited disclosure"

    return result

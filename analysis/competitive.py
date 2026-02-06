"""Section 4: Competitive Positioning analysis."""

import pandas as pd
from utils.formatting import fmt_percent, fmt_currency, fmt_ratio, safe_div


def analyze_competitive_positioning(company_data: dict, peer_data: list,
                                     financials: dict, porters: dict) -> dict:
    """Produce competitive positioning analysis."""
    result = {
        "moats": _identify_moats(company_data, financials),
        "peer_benchmarking": _benchmark_peers(company_data, peer_data),
        "market_share_analysis": _analyze_market_share(company_data, financials),
        "swot": _build_swot(company_data, financials, porters),
    }
    return result


def _identify_moats(data: dict, financials: dict) -> dict:
    """Identify competitive moats and differentiators."""
    moats = {
        "identified_moats": [],
        "moat_strength": "Narrow",
        "moat_score": 0,
    }

    # Margin-based moat detection
    gross_margins = data.get("gross_margins") or (
        financials.get("gross_margin", [None])[0])
    op_margins = data.get("operating_margins") or (
        financials.get("operating_margin", [None])[0])
    roe_vals = financials.get("roe", [])
    roic_vals = financials.get("roic", [])

    score = 0

    # High margins suggest pricing power / brand / IP
    if gross_margins and gross_margins > 0.60:
        moats["identified_moats"].append({
            "type": "Pricing Power / Brand / IP",
            "evidence": f"Gross margin of {fmt_percent(gross_margins)} suggests strong pricing power",
            "strength": "Strong",
        })
        score += 2
    elif gross_margins and gross_margins > 0.40:
        moats["identified_moats"].append({
            "type": "Moderate Pricing Power",
            "evidence": f"Gross margin of {fmt_percent(gross_margins)} suggests some competitive advantage",
            "strength": "Moderate",
        })
        score += 1

    # High operating margins suggest operational efficiency / scale
    if op_margins and op_margins > 0.25:
        moats["identified_moats"].append({
            "type": "Operational Efficiency / Scale",
            "evidence": f"Operating margin of {fmt_percent(op_margins)} indicates scale advantages",
            "strength": "Strong",
        })
        score += 2
    elif op_margins and op_margins > 0.15:
        score += 1

    # Consistently high ROIC suggests durable competitive advantage
    if roic_vals:
        valid_roic = [r for r in roic_vals if r is not None]
        if valid_roic:
            avg_roic = sum(valid_roic) / len(valid_roic)
            if avg_roic > 0.20:
                moats["identified_moats"].append({
                    "type": "Capital Efficiency Moat",
                    "evidence": f"Average ROIC of {fmt_percent(avg_roic)} well above cost of capital",
                    "strength": "Strong",
                })
                score += 2
            elif avg_roic > 0.12:
                moats["identified_moats"].append({
                    "type": "Above-Average Returns",
                    "evidence": f"Average ROIC of {fmt_percent(avg_roic)} above typical cost of capital",
                    "strength": "Moderate",
                })
                score += 1

    # Market cap as proxy for network effects / brand
    market_cap = data.get("market_cap", 0) or 0
    if market_cap >= 500e9:
        moats["identified_moats"].append({
            "type": "Scale / Network Effects",
            "evidence": "Mega-cap status suggests significant network effects or scale advantages",
            "strength": "Strong",
        })
        score += 2

    # Assess overall moat
    if score >= 6:
        moats["moat_strength"] = "Wide"
    elif score >= 3:
        moats["moat_strength"] = "Narrow"
    else:
        moats["moat_strength"] = "None/Minimal"
    moats["moat_score"] = score

    if not moats["identified_moats"]:
        moats["identified_moats"].append({
            "type": "No Clear Moat Identified",
            "evidence": "Financial metrics do not indicate strong competitive advantages",
            "strength": "Weak",
        })

    return moats


def _benchmark_peers(company_data: dict, peer_data: list) -> dict:
    """Create peer benchmarking table."""
    if not peer_data:
        return {"table": None, "summary": "No peer data available for comparison."}

    # Add the subject company to comparison
    company_row = {
        "Ticker": company_data.get("ticker", "N/A"),
        "Name": company_data.get("name", "Subject"),
        "Market Cap": company_data.get("market_cap"),
        "Revenue Growth": company_data.get("revenue_growth"),
        "Gross Margin": company_data.get("gross_margins"),
        "Operating Margin": company_data.get("operating_margins"),
        "Net Margin": company_data.get("profit_margins"),
        "ROE": company_data.get("roe"),
        "Debt/Equity": company_data.get("debt_to_equity"),
        "Forward PE": company_data.get("forward_pe"),
        "PEG": company_data.get("peg_ratio"),
    }

    all_peers = [company_row] + peer_data
    df = pd.DataFrame(all_peers)

    # Determine relative positioning
    summary_points = []
    ticker = company_data.get("ticker", "Company")

    for metric in ["Revenue Growth", "Operating Margin", "ROE", "Forward PE"]:
        if metric in df.columns:
            valid = df[metric].dropna()
            if len(valid) > 1:
                company_val = company_row.get(metric)
                if company_val is not None:
                    rank = (valid >= company_val).sum()
                    total = len(valid)
                    pct = f"top {rank}/{total}"
                    if metric == "Forward PE":
                        # Lower PE = cheaper
                        rank = (valid <= company_val).sum()
                        pct = f"{rank}/{total} cheapest"
                    summary_points.append(f"{ticker} ranks {pct} on {metric}")

    return {
        "table": df.to_dict("records"),
        "summary": " | ".join(summary_points) if summary_points else "Limited peer comparison data.",
    }


def _analyze_market_share(data: dict, financials: dict) -> dict:
    """Analyze market share trends."""
    revenue = financials.get("revenue", [])
    years = financials.get("years", [])

    result = {
        "trend": "Insufficient data",
        "revenue_trajectory": [],
        "growth_assessment": "",
    }

    if len(revenue) >= 2:
        valid_pairs = [
            (years[i], revenue[i], revenue[i + 1])
            for i in range(len(revenue) - 1)
            if revenue[i] is not None and revenue[i + 1] is not None and revenue[i + 1] != 0
        ]

        growth_rates = []
        for year, curr, prev in valid_pairs:
            gr = (curr - prev) / abs(prev)
            growth_rates.append(gr)
            result["revenue_trajectory"].append({
                "year": year,
                "revenue": curr,
                "yoy_growth": gr,
            })

        if growth_rates:
            avg_growth = sum(growth_rates) / len(growth_rates)
            recent_growth = growth_rates[0] if growth_rates else 0

            if recent_growth > avg_growth and recent_growth > 0:
                result["trend"] = "Accelerating growth - likely gaining share"
                result["growth_assessment"] = "Positive momentum"
            elif recent_growth > 0:
                result["trend"] = "Positive but decelerating - maintaining share"
                result["growth_assessment"] = "Stable"
            elif recent_growth > -0.05:
                result["trend"] = "Flat to slightly declining - potential share loss"
                result["growth_assessment"] = "Cautionary"
            else:
                result["trend"] = "Declining revenue - losing market share"
                result["growth_assessment"] = "Negative"

    return result


def _build_swot(data: dict, financials: dict, porters: dict) -> dict:
    """Build SWOT analysis cross-referenced with Porter's Five Forces."""
    swot = {
        "strengths": [],
        "weaknesses": [],
        "opportunities": [],
        "threats": [],
        "porter_cross_reference": [],
    }

    # Strengths
    gross_margins = data.get("gross_margins")
    if gross_margins and gross_margins > 0.40:
        swot["strengths"].append(f"Strong gross margins ({fmt_percent(gross_margins)})")

    market_cap = data.get("market_cap", 0) or 0
    if market_cap >= 50e9:
        swot["strengths"].append("Large scale providing competitive advantages")

    rev_growth = data.get("revenue_growth")
    if rev_growth and rev_growth > 0.10:
        swot["strengths"].append(f"Strong revenue growth ({fmt_percent(rev_growth)})")

    roic_vals = financials.get("roic", [])
    valid_roic = [r for r in roic_vals if r is not None]
    if valid_roic and sum(valid_roic) / len(valid_roic) > 0.15:
        swot["strengths"].append("High return on invested capital")

    # Weaknesses
    debt_equity = financials.get("debt_to_equity", [])
    valid_de = [d for d in debt_equity if d is not None]
    if valid_de and valid_de[0] and valid_de[0] > 2.0:
        swot["weaknesses"].append(f"High leverage (D/E: {fmt_ratio(valid_de[0])})")

    op_margins = data.get("operating_margins")
    if op_margins and op_margins < 0.10:
        swot["weaknesses"].append(f"Low operating margins ({fmt_percent(op_margins)})")

    if rev_growth and rev_growth < 0:
        swot["weaknesses"].append("Declining revenue")

    # Opportunities
    if rev_growth and rev_growth > 0:
        swot["opportunities"].append("TAM expansion through organic growth")

    peg = data.get("peg_ratio")
    if peg and 0 < peg < 1.0:
        swot["opportunities"].append(f"Undervalued on PEG basis ({fmt_ratio(peg)})")

    swot["opportunities"].append("Potential for market share gains through innovation")
    swot["opportunities"].append("M&A opportunities for inorganic growth")

    # Threats
    beta = data.get("beta")
    if beta and beta > 1.3:
        swot["threats"].append(f"High market sensitivity (beta: {beta:.2f})")

    swot["threats"].append("Macroeconomic slowdown risk")
    swot["threats"].append("Competitive intensity in the sector")

    # Cross-reference with Porter's
    if porters:
        rivalry = porters.get("competitive_rivalry", {})
        if rivalry.get("score", 0) >= 4:
            swot["threats"].append(
                f"Porter's: High competitive rivalry ({rivalry.get('rationale', '')})"
            )
            swot["porter_cross_reference"].append(
                "High competitive rivalry (Porter's) EXACERBATES threat of market share loss"
            )

        new_entrants = porters.get("threat_of_new_entrants", {})
        if new_entrants.get("score", 0) <= 2:
            swot["strengths"].append("Protected by high barriers to entry (Porter's)")
            swot["porter_cross_reference"].append(
                "Low threat of new entrants (Porter's) REINFORCES competitive strengths"
            )
        elif new_entrants.get("score", 0) >= 4:
            swot["threats"].append("Low barriers to entry invite new competitors")
            swot["porter_cross_reference"].append(
                "High threat of new entrants (Porter's) EXACERBATES competitive threats"
            )

        substitutes = porters.get("threat_of_substitutes", {})
        if substitutes.get("score", 0) >= 4:
            swot["threats"].append(
                f"High substitution risk ({substitutes.get('rationale', '')})"
            )
            swot["porter_cross_reference"].append(
                "High substitution threat (Porter's) EXACERBATES market position weaknesses"
            )

        buyer_power = porters.get("bargaining_power_buyers", {})
        if buyer_power.get("score", 0) >= 4:
            swot["weaknesses"].append("Buyers have significant bargaining power")
            swot["porter_cross_reference"].append(
                "High buyer power (Porter's) may COUNTERACT pricing strength"
            )

    # Ensure at least one item in each category
    for cat in ["strengths", "weaknesses", "opportunities", "threats"]:
        if not swot[cat]:
            swot[cat].append(f"Further analysis required for {cat}")

    return swot

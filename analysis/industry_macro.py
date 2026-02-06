"""Section 3: Industry & Macro Context analysis."""

from utils.formatting import fmt_percent, fmt_number, fmt_currency


def analyze_industry_macro(data: dict, financials: dict) -> dict:
    """Produce structured industry and macro analysis."""
    result = {
        "sector": data.get("sector", "N/A"),
        "industry": data.get("industry", "N/A"),
        "market_position": _assess_market_position(data),
        "growth_comparison": _compare_growth(data, financials),
        "porters_five_forces": _build_porters_framework(data),
        "regulatory_environment": _assess_regulatory(data),
        "macro_sensitivities": _assess_macro_sensitivities(data),
        "analyst_consensus": {
            "recommendation": data.get("recommendation", "N/A"),
            "analyst_count": data.get("analyst_count"),
            "target_mean": data.get("target_mean"),
            "target_high": data.get("target_high"),
            "target_low": data.get("target_low"),
            "current_price": data.get("current_price"),
            "upside_pct": (
                (data["target_mean"] / data["current_price"] - 1)
                if data.get("target_mean") and data.get("current_price")
                else None
            ),
        },
    }
    return result


def _assess_market_position(data: dict) -> dict:
    """Assess company's market position within industry."""
    market_cap = data.get("market_cap", 0) or 0

    if market_cap >= 200e9:
        tier = "Mega Cap (>$200B)"
        position = "Industry leader / dominant market position"
    elif market_cap >= 50e9:
        tier = "Large Cap ($50-200B)"
        position = "Major industry player"
    elif market_cap >= 10e9:
        tier = "Mid Cap ($10-50B)"
        position = "Significant competitor"
    elif market_cap >= 2e9:
        tier = "Small Cap ($2-10B)"
        position = "Niche/emerging player"
    else:
        tier = "Micro Cap (<$2B)"
        position = "Early stage/speculative"

    return {
        "market_cap_tier": tier,
        "inferred_position": position,
        "market_cap": market_cap,
    }


def _compare_growth(data: dict, financials: dict) -> dict:
    """Compare company growth vs industry/market."""
    rev_growth = data.get("revenue_growth")
    earn_growth = data.get("earnings_growth")

    result = {
        "company_revenue_growth": rev_growth,
        "company_earnings_growth": earn_growth,
        "peg_ratio": data.get("peg_ratio"),
        "assessment": "",
    }

    if rev_growth is not None:
        if rev_growth > 0.20:
            result["assessment"] = "Hyper-growth (>20% revenue growth)"
        elif rev_growth > 0.10:
            result["assessment"] = "Strong growth (10-20% revenue growth)"
        elif rev_growth > 0.05:
            result["assessment"] = "Moderate growth (5-10% revenue growth)"
        elif rev_growth > 0:
            result["assessment"] = "Slow growth (0-5% revenue growth)"
        else:
            result["assessment"] = "Revenue declining"
    else:
        result["assessment"] = "Growth data unavailable"

    return result


def _build_porters_framework(data: dict) -> dict:
    """Build Porter's Five Forces framework based on sector/industry characteristics.

    Scoring is derived from sector/industry heuristics since granular competitive
    data is not available from market data APIs. Scores use 1-5 scale:
    1=Very Low, 2=Low, 3=Moderate, 4=High, 5=Very High
    """
    sector = (data.get("sector") or "").lower()
    industry = (data.get("industry") or "").lower()
    market_cap = data.get("market_cap", 0) or 0

    # Default moderate scores
    forces = {
        "threat_of_new_entrants": {"score": 3, "rationale": ""},
        "bargaining_power_suppliers": {"score": 3, "rationale": ""},
        "bargaining_power_buyers": {"score": 3, "rationale": ""},
        "threat_of_substitutes": {"score": 3, "rationale": ""},
        "competitive_rivalry": {"score": 3, "rationale": ""},
    }

    # Adjust based on sector characteristics
    if "technology" in sector:
        forces["threat_of_new_entrants"]["score"] = 3
        forces["threat_of_new_entrants"]["rationale"] = (
            "Moderate barriers; low capital needs but high talent/IP requirements"
        )
        forces["competitive_rivalry"]["score"] = 4
        forces["competitive_rivalry"]["rationale"] = (
            "Intense competition with rapid innovation cycles"
        )
        forces["threat_of_substitutes"]["score"] = 4
        forces["threat_of_substitutes"]["rationale"] = (
            "High substitution risk from technological disruption"
        )
        forces["bargaining_power_buyers"]["score"] = 3
        forces["bargaining_power_buyers"]["rationale"] = (
            "Switching costs vary; enterprise sticky, consumer less so"
        )
        forces["bargaining_power_suppliers"]["score"] = 2
        forces["bargaining_power_suppliers"]["rationale"] = (
            "Mostly talent-driven; broad supplier base for hardware"
        )

    elif "health" in sector:
        forces["threat_of_new_entrants"]["score"] = 2
        forces["threat_of_new_entrants"]["rationale"] = (
            "High regulatory barriers (FDA approvals, patents, R&D costs)"
        )
        forces["competitive_rivalry"]["score"] = 4
        forces["competitive_rivalry"]["rationale"] = (
            "Intense competition within therapeutic areas; patent cliffs"
        )
        forces["bargaining_power_buyers"]["score"] = 4
        forces["bargaining_power_buyers"]["rationale"] = (
            "Large hospital systems and PBMs have significant negotiating power"
        )
        forces["bargaining_power_suppliers"]["score"] = 2
        forces["bargaining_power_suppliers"]["rationale"] = (
            "Specialized but generally manageable supply chains"
        )
        forces["threat_of_substitutes"]["score"] = 3
        forces["threat_of_substitutes"]["rationale"] = (
            "Generics and biosimilars pose ongoing substitution threat"
        )

    elif "financial" in sector:
        forces["threat_of_new_entrants"]["score"] = 2
        forces["threat_of_new_entrants"]["rationale"] = (
            "Heavy regulatory requirements and capital requirements"
        )
        forces["competitive_rivalry"]["score"] = 4
        forces["competitive_rivalry"]["rationale"] = (
            "Highly competitive, especially in commoditized products"
        )
        forces["bargaining_power_buyers"]["score"] = 3
        forces["bargaining_power_buyers"]["rationale"] = (
            "Institutional clients have leverage; retail less so"
        )
        forces["bargaining_power_suppliers"]["score"] = 2
        forces["bargaining_power_suppliers"]["rationale"] = (
            "Capital markets are deep; technology vendors are substitutable"
        )
        forces["threat_of_substitutes"]["score"] = 4
        forces["threat_of_substitutes"]["rationale"] = (
            "Fintech disruption and alternative financial products"
        )

    elif "consumer" in sector:
        forces["threat_of_new_entrants"]["score"] = 3
        forces["threat_of_new_entrants"]["rationale"] = (
            "Brand and distribution barriers but low capital requirements for some niches"
        )
        forces["competitive_rivalry"]["score"] = 5
        forces["competitive_rivalry"]["rationale"] = (
            "Highly fragmented and competitive consumer markets"
        )
        forces["bargaining_power_buyers"]["score"] = 4
        forces["bargaining_power_buyers"]["rationale"] = (
            "Low switching costs for consumers; price sensitivity"
        )
        forces["bargaining_power_suppliers"]["score"] = 3
        forces["bargaining_power_suppliers"]["rationale"] = (
            "Depends on product category; some raw material concentration"
        )
        forces["threat_of_substitutes"]["score"] = 4
        forces["threat_of_substitutes"]["rationale"] = (
            "Many alternative products and brands available"
        )

    elif "energy" in sector:
        forces["threat_of_new_entrants"]["score"] = 2
        forces["threat_of_new_entrants"]["rationale"] = (
            "Very high capital requirements and regulatory barriers"
        )
        forces["competitive_rivalry"]["score"] = 4
        forces["competitive_rivalry"]["rationale"] = (
            "Commodity-driven pricing; competition on cost efficiency"
        )
        forces["bargaining_power_buyers"]["score"] = 3
        forces["bargaining_power_buyers"]["rationale"] = (
            "Large industrial buyers have leverage; retail pricing regulated"
        )
        forces["bargaining_power_suppliers"]["score"] = 4
        forces["bargaining_power_suppliers"]["rationale"] = (
            "Resource scarcity and geopolitical supply constraints"
        )
        forces["threat_of_substitutes"]["score"] = 3
        forces["threat_of_substitutes"]["rationale"] = (
            "Renewables growing but fossil fuels still dominant"
        )

    elif "industrial" in sector:
        forces["threat_of_new_entrants"]["score"] = 2
        forces["threat_of_new_entrants"]["rationale"] = (
            "High capital and technical expertise barriers"
        )
        forces["competitive_rivalry"]["score"] = 3
        forces["competitive_rivalry"]["rationale"] = (
            "Established players with long customer relationships"
        )
        forces["bargaining_power_buyers"]["score"] = 3
        forces["bargaining_power_buyers"]["rationale"] = (
            "B2B relationships; contracts provide some stability"
        )
        forces["bargaining_power_suppliers"]["score"] = 3
        forces["bargaining_power_suppliers"]["rationale"] = (
            "Raw material dependencies but diversified supply base"
        )
        forces["threat_of_substitutes"]["score"] = 2
        forces["threat_of_substitutes"]["rationale"] = (
            "Specialized products with limited direct substitutes"
        )

    else:
        # Generic assessment
        for force in forces:
            forces[force]["rationale"] = (
                f"Assessment based on general {data.get('sector', 'sector')} characteristics; "
                "detailed industry-specific analysis recommended"
            )

    # Size-based adjustments
    if market_cap >= 100e9:
        forces["threat_of_new_entrants"]["score"] = max(1, forces["threat_of_new_entrants"]["score"] - 1)
        forces["competitive_rivalry"]["rationale"] += " (scale advantage as mega-cap)"

    # Overall competitive intensity
    avg_score = sum(f["score"] for f in forces.values()) / 5
    forces["overall_competitive_intensity"] = {
        "score": round(avg_score, 1),
        "assessment": (
            "Highly competitive" if avg_score >= 4 else
            "Competitive" if avg_score >= 3 else
            "Moderately competitive" if avg_score >= 2 else
            "Low competition"
        ),
    }

    return forces


def _assess_regulatory(data: dict) -> dict:
    """Assess regulatory environment based on sector."""
    sector = (data.get("sector") or "").lower()
    industry = (data.get("industry") or "").lower()

    result = {"risk_level": "Moderate", "key_factors": []}

    if "health" in sector or "pharma" in industry or "biotech" in industry:
        result["risk_level"] = "High"
        result["key_factors"] = [
            "FDA/EMA approval processes",
            "Drug pricing regulation risk",
            "Patent protection and Hatch-Waxman Act",
            "Clinical trial requirements",
            "Healthcare reform legislation",
        ]
    elif "financial" in sector or "bank" in industry:
        result["risk_level"] = "High"
        result["key_factors"] = [
            "Basel III/IV capital requirements",
            "Dodd-Frank compliance",
            "Consumer protection regulations (CFPB)",
            "Anti-money laundering (AML) requirements",
            "Interest rate policy (Federal Reserve)",
        ]
    elif "energy" in sector:
        result["risk_level"] = "High"
        result["key_factors"] = [
            "Environmental regulations (EPA, emissions)",
            "Drilling permits and land access",
            "Pipeline and infrastructure approvals",
            "Carbon pricing and ESG mandates",
            "OPEC+ production decisions",
        ]
    elif "technology" in sector:
        result["risk_level"] = "Moderate-High"
        result["key_factors"] = [
            "Data privacy regulations (GDPR, CCPA)",
            "Antitrust and competition enforcement",
            "Content moderation requirements",
            "Export controls and trade restrictions",
            "AI regulation and ethics frameworks",
        ]
    elif "consumer" in sector:
        result["risk_level"] = "Moderate"
        result["key_factors"] = [
            "Consumer protection laws",
            "Trade tariffs and import duties",
            "Advertising and labeling regulations",
            "Employment and labor regulations",
            "Environmental and sustainability mandates",
        ]
    elif "utilities" in sector:
        result["risk_level"] = "High"
        result["key_factors"] = [
            "Rate-setting by public utility commissions",
            "Environmental compliance (Clean Air/Water Act)",
            "Renewable energy mandates",
            "Grid reliability standards (NERC)",
            "Nuclear regulatory commission (if applicable)",
        ]
    elif "real estate" in sector:
        result["risk_level"] = "Moderate"
        result["key_factors"] = [
            "Zoning and building codes",
            "REIT tax requirements",
            "Interest rate sensitivity",
            "Environmental regulations",
            "Tenant protection laws",
        ]
    else:
        result["key_factors"] = [
            f"Sector-specific regulatory analysis needed for {data.get('industry', 'this industry')}",
            "General corporate governance requirements",
            "Tax and trade policy exposure",
        ]

    return result


def _assess_macro_sensitivities(data: dict) -> dict:
    """Assess macro factor sensitivities."""
    sector = (data.get("sector") or "").lower()
    beta = data.get("beta", 1.0)

    sensitivities = {
        "beta": beta,
        "market_sensitivity": (
            "High" if beta and beta > 1.3 else
            "Above average" if beta and beta > 1.1 else
            "Average" if beta and beta > 0.9 else
            "Below average" if beta and beta > 0.6 else
            "Low/defensive"
        ),
        "factors": [],
    }

    # Universal factors
    sensitivities["factors"].append({
        "factor": "Interest Rates",
        "sensitivity": (
            "High" if "financial" in sector or "real estate" in sector or "utilities" in sector
            else "Moderate" if "technology" in sector else "Low-Moderate"
        ),
        "direction": "Higher rates generally negative for equity valuations",
    })
    sensitivities["factors"].append({
        "factor": "USD Strength",
        "sensitivity": "Moderate",
        "direction": "Strong USD typically negative for companies with international revenue",
    })

    # Sector-specific
    if "consumer" in sector:
        sensitivities["factors"].append({
            "factor": "Consumer Confidence",
            "sensitivity": "High",
            "direction": "Directly correlated with consumer spending",
        })
    if "energy" in sector or "material" in sector:
        sensitivities["factors"].append({
            "factor": "Commodity Prices",
            "sensitivity": "Very High",
            "direction": "Revenue directly tied to commodity pricing",
        })
    if "technology" in sector:
        sensitivities["factors"].append({
            "factor": "Enterprise IT Spending",
            "sensitivity": "High",
            "direction": "Growth dependent on corporate IT budgets",
        })

    sensitivities["factors"].append({
        "factor": "Inflation (CPI)",
        "sensitivity": "Moderate",
        "direction": "Input cost pressure vs. pricing power trade-off",
    })

    return sensitivities

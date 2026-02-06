"""Section 5: Operating Model Deep Dive analysis."""

from utils.formatting import fmt_currency, fmt_percent, fmt_number, safe_div


def analyze_operating_model(data: dict) -> dict:
    """Produce structured operating model analysis."""
    financials = data.get("financials", {})

    result = {
        "revenue_drivers": _analyze_revenue_drivers(data, financials),
        "cost_structure": _analyze_cost_structure(financials),
        "unit_economics": _analyze_unit_economics(data, financials),
        "key_kpis": _identify_key_kpis(data, financials),
    }
    return result


def _analyze_revenue_drivers(data: dict, financials: dict) -> dict:
    """Analyze key revenue drivers."""
    revenue = financials.get("revenue", [])
    years = financials.get("years", [])

    result = {
        "total_revenue_latest": revenue[0] if revenue else None,
        "revenue_growth_rate": data.get("revenue_growth"),
        "quarterly_growth": data.get("quarterly_revenue_growth"),
        "growth_trajectory": [],
        "growth_stability": "Unknown",
    }

    # Calculate YoY growth rates
    growth_rates = []
    for i in range(len(revenue) - 1):
        if revenue[i] is not None and revenue[i + 1] is not None and revenue[i + 1] != 0:
            gr = (revenue[i] - revenue[i + 1]) / abs(revenue[i + 1])
            growth_rates.append(gr)
            result["growth_trajectory"].append({
                "year": years[i] if i < len(years) else f"Year {i}",
                "growth": gr,
            })

    if growth_rates:
        avg = sum(growth_rates) / len(growth_rates)
        std = (sum((g - avg) ** 2 for g in growth_rates) / len(growth_rates)) ** 0.5
        cv = abs(std / avg) if avg != 0 else float("inf")

        if cv < 0.3:
            result["growth_stability"] = "Highly stable"
        elif cv < 0.6:
            result["growth_stability"] = "Moderately stable"
        elif cv < 1.0:
            result["growth_stability"] = "Volatile"
        else:
            result["growth_stability"] = "Highly volatile"

        result["avg_growth"] = avg
        result["growth_std"] = std

    return result


def _analyze_cost_structure(financials: dict) -> dict:
    """Analyze cost structure breakdown."""
    result = {
        "cost_breakdown": [],
        "cost_trend": "Unknown",
        "operating_leverage": "Unknown",
    }

    revenue = financials.get("revenue", [])
    gross_profit = financials.get("gross_profit", [])
    operating_income = financials.get("operating_income", [])
    net_income = financials.get("net_income", [])
    years = financials.get("years", [])

    if revenue and revenue[0] and revenue[0] != 0:
        latest_rev = revenue[0]
        latest_gp = gross_profit[0] if gross_profit else None
        latest_oi = operating_income[0] if operating_income else None
        latest_ni = net_income[0] if net_income else None

        cogs = latest_rev - latest_gp if latest_gp is not None else None
        opex = latest_gp - latest_oi if latest_gp is not None and latest_oi is not None else None
        below_line = latest_oi - latest_ni if latest_oi is not None and latest_ni is not None else None

        if cogs is not None:
            result["cost_breakdown"].append({
                "category": "Cost of Revenue (COGS)",
                "amount": cogs,
                "pct_of_revenue": safe_div(cogs, latest_rev),
            })
        if opex is not None:
            result["cost_breakdown"].append({
                "category": "Operating Expenses (SG&A, R&D)",
                "amount": opex,
                "pct_of_revenue": safe_div(opex, latest_rev),
            })
        if below_line is not None:
            result["cost_breakdown"].append({
                "category": "Below-the-Line (Interest, Tax, Other)",
                "amount": below_line,
                "pct_of_revenue": safe_div(below_line, latest_rev),
            })

    # Operating leverage - compare revenue growth to operating income growth
    if len(revenue) >= 2 and len(operating_income) >= 2:
        rev_0, rev_1 = revenue[0], revenue[1]
        oi_0, oi_1 = operating_income[0], operating_income[1]
        if all(v is not None and v != 0 for v in [rev_0, rev_1, oi_0, oi_1]):
            rev_growth = (rev_0 - rev_1) / abs(rev_1)
            oi_growth = (oi_0 - oi_1) / abs(oi_1)
            leverage_ratio = safe_div(oi_growth, rev_growth)
            if leverage_ratio is not None:
                if leverage_ratio > 1.5:
                    result["operating_leverage"] = f"High ({leverage_ratio:.1f}x) - profit growing faster than revenue"
                elif leverage_ratio > 1.0:
                    result["operating_leverage"] = f"Positive ({leverage_ratio:.1f}x) - some operating leverage"
                elif leverage_ratio > 0:
                    result["operating_leverage"] = f"Low ({leverage_ratio:.1f}x) - limited operating leverage"
                else:
                    result["operating_leverage"] = f"Negative ({leverage_ratio:.1f}x) - margin compression"

    # Cost trend over time
    gross_margins = financials.get("gross_margin", [])
    valid_gm = [m for m in gross_margins if m is not None]
    if len(valid_gm) >= 2:
        if valid_gm[0] > valid_gm[-1]:
            result["cost_trend"] = "Improving (margins expanding)"
        elif valid_gm[0] < valid_gm[-1]:
            result["cost_trend"] = "Deteriorating (margins compressing)"
        else:
            result["cost_trend"] = "Stable"

    return result


def _analyze_unit_economics(data: dict, financials: dict) -> dict:
    """Analyze unit economics where applicable."""
    result = {
        "revenue_per_employee": data.get("revenue_per_employee"),
        "employees": data.get("employees"),
        "efficiency_metrics": [],
    }

    rev_per_emp = data.get("revenue_per_employee")
    if rev_per_emp:
        if rev_per_emp > 1_000_000:
            result["efficiency_metrics"].append({
                "metric": "Revenue per Employee",
                "value": rev_per_emp,
                "assessment": "High efficiency (>$1M per employee)",
            })
        elif rev_per_emp > 500_000:
            result["efficiency_metrics"].append({
                "metric": "Revenue per Employee",
                "value": rev_per_emp,
                "assessment": "Moderate efficiency ($500K-$1M per employee)",
            })
        else:
            result["efficiency_metrics"].append({
                "metric": "Revenue per Employee",
                "value": rev_per_emp,
                "assessment": "Lower efficiency (<$500K per employee) - labor intensive",
            })

    # FCF conversion
    ocf = financials.get("ocf", [])
    revenue = financials.get("revenue", [])
    if ocf and revenue and ocf[0] and revenue[0]:
        fcf_conversion = safe_div(ocf[0], revenue[0])
        if fcf_conversion:
            result["efficiency_metrics"].append({
                "metric": "Cash Conversion (OCF/Revenue)",
                "value": fcf_conversion,
                "assessment": (
                    "Strong cash generation" if fcf_conversion > 0.20
                    else "Adequate cash generation" if fcf_conversion > 0.10
                    else "Weak cash conversion"
                ),
            })

    return result


def _identify_key_kpis(data: dict, financials: dict) -> list:
    """Identify the KPIs the market cares about for this company."""
    kpis = []

    # Universal KPIs
    kpis.append({
        "kpi": "Revenue Growth",
        "value": data.get("revenue_growth"),
        "importance": "Primary growth metric",
    })
    kpis.append({
        "kpi": "Operating Margin",
        "value": data.get("operating_margins"),
        "importance": "Core profitability metric",
    })
    kpis.append({
        "kpi": "EPS Growth",
        "value": data.get("earnings_growth"),
        "importance": "Earnings momentum",
    })

    # FCF yield
    fcf = financials.get("fcf", [])
    market_cap = data.get("financials", {}).get("market_cap") or 0
    if fcf and fcf[0] and market_cap:
        kpis.append({
            "kpi": "FCF Yield",
            "value": safe_div(fcf[0], market_cap),
            "importance": "Cash generation relative to valuation",
        })

    kpis.append({
        "kpi": "Quarterly Revenue Growth",
        "value": data.get("quarterly_revenue_growth"),
        "importance": "Near-term momentum indicator",
    })
    kpis.append({
        "kpi": "Gross Margin",
        "value": data.get("gross_margins"),
        "importance": "Pricing power and cost efficiency",
    })

    return kpis

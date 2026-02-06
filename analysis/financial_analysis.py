"""Section 6: Historical Financial Analysis."""

from utils.formatting import fmt_currency, fmt_percent, fmt_ratio, safe_div


def analyze_financials(financials: dict) -> dict:
    """Produce structured historical financial analysis."""
    result = {
        "income_statement_summary": _summarize_income_statement(financials),
        "balance_sheet_summary": _summarize_balance_sheet(financials),
        "cash_flow_summary": _summarize_cash_flow(financials),
        "quality_of_earnings": _assess_earnings_quality(financials),
        "leverage_liquidity": _assess_leverage_liquidity(financials),
        "return_metrics": _summarize_returns(financials),
    }
    return result


def _summarize_income_statement(f: dict) -> dict:
    """Five-year P&L summary."""
    return {
        "years": f.get("years", []),
        "revenue": f.get("revenue", []),
        "gross_profit": f.get("gross_profit", []),
        "operating_income": f.get("operating_income", []),
        "net_income": f.get("net_income", []),
        "ebitda": f.get("ebitda", []),
        "eps": f.get("eps", []),
        "gross_margin": f.get("gross_margin", []),
        "operating_margin": f.get("operating_margin", []),
        "net_margin": f.get("net_margin", []),
        "revenue_cagr": _compute_cagr(f.get("revenue", [])),
        "net_income_cagr": _compute_cagr(f.get("net_income", [])),
    }


def _summarize_balance_sheet(f: dict) -> dict:
    """Balance sheet summary."""
    return {
        "years": f.get("years", []),
        "total_assets": f.get("total_assets", []),
        "total_debt": f.get("total_debt", []),
        "total_equity": f.get("total_equity", []),
        "cash": f.get("cash", []),
        "net_debt": [
            (d or 0) - (c or 0)
            for d, c in zip(f.get("total_debt", []), f.get("cash", []))
        ] if f.get("total_debt") else [],
    }


def _summarize_cash_flow(f: dict) -> dict:
    """Cash flow summary."""
    return {
        "years": f.get("years", []),
        "operating_cash_flow": f.get("ocf", []),
        "capex": f.get("capex", []),
        "free_cash_flow": f.get("fcf", []),
        "fcf_margin": [
            safe_div(fcf, rev)
            for fcf, rev in zip(f.get("fcf", []), f.get("revenue", []))
        ] if f.get("fcf") else [],
    }


def _assess_earnings_quality(f: dict) -> dict:
    """Assess quality of earnings."""
    result = {
        "assessment": "Unknown",
        "factors": [],
        "score": None,  # 1-5
    }

    score = 3  # default moderate

    # Cash conversion: OCF vs Net Income
    ocf_list = f.get("ocf", [])
    ni_list = f.get("net_income", [])

    if ocf_list and ni_list:
        ratios = []
        for ocf, ni in zip(ocf_list, ni_list):
            if ocf is not None and ni is not None and ni != 0:
                ratios.append(ocf / ni)

        if ratios:
            avg_ratio = sum(ratios) / len(ratios)
            if avg_ratio > 1.2:
                result["factors"].append(
                    f"Strong cash conversion (OCF/NI avg: {avg_ratio:.2f}x) - earnings well-supported by cash"
                )
                score += 1
            elif avg_ratio > 0.8:
                result["factors"].append(
                    f"Adequate cash conversion (OCF/NI avg: {avg_ratio:.2f}x)"
                )
            else:
                result["factors"].append(
                    f"Weak cash conversion (OCF/NI avg: {avg_ratio:.2f}x) - accrual-heavy earnings"
                )
                score -= 1

    # Margin stability
    gm = [m for m in f.get("gross_margin", []) if m is not None]
    if len(gm) >= 3:
        gm_std = (sum((g - sum(gm) / len(gm)) ** 2 for g in gm) / len(gm)) ** 0.5
        if gm_std < 0.02:
            result["factors"].append("Highly stable gross margins - predictable earnings base")
            score += 1
        elif gm_std < 0.05:
            result["factors"].append("Moderately stable gross margins")
        else:
            result["factors"].append("Volatile gross margins - earnings quality concern")
            score -= 1

    # Revenue growth consistency
    revenue = f.get("revenue", [])
    if len(revenue) >= 3:
        growing_years = 0
        for i in range(len(revenue) - 1):
            if revenue[i] is not None and revenue[i + 1] is not None:
                if revenue[i] >= revenue[i + 1]:
                    growing_years += 1
        if growing_years == len(revenue) - 1:
            result["factors"].append("Consistent revenue growth across all periods")
            score += 1
        elif growing_years >= len(revenue) - 2:
            result["factors"].append("Mostly consistent revenue growth")

    score = max(1, min(5, score))
    result["score"] = score

    if score >= 4:
        result["assessment"] = "High quality"
    elif score >= 3:
        result["assessment"] = "Moderate quality"
    else:
        result["assessment"] = "Low quality - further investigation warranted"

    if not result["factors"]:
        result["factors"].append("Insufficient data for comprehensive earnings quality assessment")

    return result


def _assess_leverage_liquidity(f: dict) -> dict:
    """Assess leverage and liquidity."""
    result = {
        "current_leverage": {},
        "leverage_trend": "Unknown",
        "liquidity_assessment": "Unknown",
        "flags": [],
    }

    de = f.get("debt_to_equity", [])
    nd_ebitda = f.get("net_debt_to_ebitda", [])
    cr = f.get("current_ratio", [])

    # Current leverage
    if de and de[0] is not None:
        result["current_leverage"]["debt_to_equity"] = de[0]
        if de[0] > 3.0:
            result["flags"].append(f"High leverage: D/E = {de[0]:.2f}x")
        elif de[0] < 0:
            result["flags"].append("Negative equity - investigate further")

    if nd_ebitda and nd_ebitda[0] is not None:
        result["current_leverage"]["net_debt_to_ebitda"] = nd_ebitda[0]
        if nd_ebitda[0] > 4.0:
            result["flags"].append(f"High net debt: ND/EBITDA = {nd_ebitda[0]:.1f}x")
        elif nd_ebitda[0] < 0:
            result["current_leverage"]["note"] = "Net cash position"

    if cr and cr[0] is not None:
        result["current_leverage"]["current_ratio"] = cr[0]
        if cr[0] < 1.0:
            result["flags"].append(f"Current ratio below 1.0 ({cr[0]:.2f}x) - liquidity risk")
            result["liquidity_assessment"] = "Tight"
        elif cr[0] < 1.5:
            result["liquidity_assessment"] = "Adequate"
        else:
            result["liquidity_assessment"] = "Comfortable"

    # Leverage trend
    valid_de = [d for d in de if d is not None]
    if len(valid_de) >= 2:
        if valid_de[0] < valid_de[-1]:
            result["leverage_trend"] = "Deleveraging"
        elif valid_de[0] > valid_de[-1]:
            result["leverage_trend"] = "Increasing leverage"
        else:
            result["leverage_trend"] = "Stable"

    return result


def _summarize_returns(f: dict) -> dict:
    """Summarize return metrics."""
    result = {
        "years": f.get("years", []),
        "roe": f.get("roe", []),
        "roa": f.get("roa", []),
        "roic": f.get("roic", []),
        "assessment": "",
    }

    roic = [r for r in f.get("roic", []) if r is not None]
    if roic:
        avg_roic = sum(roic) / len(roic)
        if avg_roic > 0.20:
            result["assessment"] = f"Excellent returns (avg ROIC: {avg_roic * 100:.1f}%) - strong value creation"
        elif avg_roic > 0.12:
            result["assessment"] = f"Good returns (avg ROIC: {avg_roic * 100:.1f}%) - above cost of capital"
        elif avg_roic > 0.06:
            result["assessment"] = f"Moderate returns (avg ROIC: {avg_roic * 100:.1f}%) - near cost of capital"
        else:
            result["assessment"] = f"Weak returns (avg ROIC: {avg_roic * 100:.1f}%) - value destruction risk"
    else:
        result["assessment"] = "Insufficient data for return analysis"

    return result


def _compute_cagr(values: list) -> float:
    """Compute compound annual growth rate from a time series (newest first)."""
    valid = [v for v in values if v is not None and v > 0]
    if len(valid) < 2:
        return None
    end_val = valid[0]
    start_val = valid[-1]
    n_years = len(valid) - 1
    if start_val <= 0 or n_years <= 0:
        return None
    return (end_val / start_val) ** (1 / n_years) - 1

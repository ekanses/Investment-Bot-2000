"""Section 7: Forecasts & Scenario Building."""

import numpy as np
from utils.formatting import safe_div
from config.settings import RISK_FREE_RATE, FORECAST_YEARS, SCENARIO_WEIGHTS


def build_forecasts(data: dict) -> dict:
    """Build bull/base/bear scenarios and valuation range."""
    current_price = data.get("current_price", 0) or 0
    shares = data.get("shares_outstanding", 1) or 1
    latest_rev = data.get("latest_revenue", 0) or 0
    latest_eps = data.get("latest_eps", 0) or 0
    latest_fcf = data.get("latest_fcf", 0) or 0
    rev_growth = data.get("revenue_growth", 0.05) or 0.05
    earn_growth = data.get("earnings_growth", 0.05) or 0.05
    forward_pe = data.get("forward_pe")
    trailing_pe = data.get("trailing_pe")
    target_mean = data.get("target_mean")
    target_high = data.get("target_high")
    target_low = data.get("target_low")
    beta = data.get("beta", 1.0) or 1.0
    financials = data.get("financials", {})

    # Build three scenarios
    scenarios = {
        "Bull": _build_scenario(
            label="Bull",
            rev_growth_adj=1.3,
            margin_adj=1.05,
            pe_adj=1.15,
            data=data,
            financials=financials,
        ),
        "Base": _build_scenario(
            label="Base",
            rev_growth_adj=1.0,
            margin_adj=1.0,
            pe_adj=1.0,
            data=data,
            financials=financials,
        ),
        "Bear": _build_scenario(
            label="Bear",
            rev_growth_adj=0.6,
            margin_adj=0.90,
            pe_adj=0.80,
            data=data,
            financials=financials,
        ),
    }

    # Probability-weighted target
    weighted_target = sum(
        scenarios[k]["target_price"] * SCENARIO_WEIGHTS.get(k.lower(), 0.33)
        for k in scenarios
    )

    # Upside/downside from current price
    for k in scenarios:
        tp = scenarios[k]["target_price"]
        scenarios[k]["upside_pct"] = safe_div(tp - current_price, current_price)

    # Bridge chart data (historical to forecast)
    bridge = _build_bridge(data, financials, scenarios)

    # Relative value context
    relative_value = _relative_value_analysis(data)

    result = {
        "current_price": current_price,
        "scenarios": scenarios,
        "weighted_target": weighted_target,
        "weighted_upside": safe_div(weighted_target - current_price, current_price),
        "analyst_targets": {
            "mean": target_mean,
            "high": target_high,
            "low": target_low,
        },
        "bridge": bridge,
        "relative_value": relative_value,
        "scenario_probabilities": {k: SCENARIO_WEIGHTS.get(k.lower(), 0.33) for k in scenarios},
    }
    return result


def _build_scenario(label: str, rev_growth_adj: float, margin_adj: float,
                    pe_adj: float, data: dict, financials: dict) -> dict:
    """Build a single scenario projection."""
    rev_growth = (data.get("revenue_growth") or 0.05)
    earn_growth = (data.get("earnings_growth") or 0.05)
    latest_rev = data.get("latest_revenue", 0) or 0
    latest_eps = data.get("latest_eps", 0) or 0
    latest_fcf = data.get("latest_fcf", 0) or 0
    shares = data.get("shares_outstanding", 1) or 1
    forward_pe = data.get("forward_pe") or data.get("trailing_pe") or 15
    net_margin = None

    margins = financials.get("net_margin", [])
    valid_margins = [m for m in margins if m is not None]
    if valid_margins:
        net_margin = valid_margins[0]

    # Adjusted growth rates
    adj_rev_growth = rev_growth * rev_growth_adj
    adj_earn_growth = earn_growth * rev_growth_adj
    adj_pe = forward_pe * pe_adj

    # Project forward
    projected_years = []
    projected_revenue = []
    projected_eps = []
    projected_fcf = []

    base_year = int(financials.get("years", ["2024"])[0]) if financials.get("years") else 2024
    current_rev = latest_rev
    current_eps = latest_eps
    current_fcf = latest_fcf

    for i in range(1, FORECAST_YEARS + 1):
        yr = base_year + i
        current_rev = current_rev * (1 + adj_rev_growth)
        current_eps = current_eps * (1 + adj_earn_growth) if current_eps else 0
        # Adjust margin for FCF
        if net_margin and current_rev:
            projected_ni = current_rev * net_margin * margin_adj
            current_fcf = projected_ni * 0.85  # Assume ~85% FCF conversion
        else:
            current_fcf = current_fcf * (1 + adj_earn_growth) if current_fcf else 0

        projected_years.append(str(yr))
        projected_revenue.append(current_rev)
        projected_eps.append(current_eps)
        projected_fcf.append(current_fcf)

    # Target price via PE multiple
    terminal_eps = projected_eps[-1] if projected_eps else latest_eps
    target_price = terminal_eps * adj_pe if terminal_eps else 0

    # DCF sanity check (simplified)
    if projected_fcf:
        wacc = RISK_FREE_RATE + (data.get("beta", 1.0) or 1.0) * 0.05
        terminal_growth = 0.025
        dcf_value = 0
        for i, fcf in enumerate(projected_fcf):
            dcf_value += fcf / (1 + wacc) ** (i + 1)
        # Terminal value
        if wacc > terminal_growth and projected_fcf[-1]:
            terminal_val = projected_fcf[-1] * (1 + terminal_growth) / (wacc - terminal_growth)
            dcf_value += terminal_val / (1 + wacc) ** len(projected_fcf)
        dcf_per_share = dcf_value / shares if shares else 0
    else:
        dcf_per_share = 0

    return {
        "label": label,
        "assumptions": {
            "revenue_growth": adj_rev_growth,
            "earnings_growth": adj_earn_growth,
            "pe_multiple": adj_pe,
            "margin_adjustment": margin_adj,
        },
        "projections": {
            "years": projected_years,
            "revenue": projected_revenue,
            "eps": projected_eps,
            "fcf": projected_fcf,
        },
        "target_price": max(0, target_price),
        "dcf_value": max(0, dcf_per_share),
        "implied_return": safe_div(
            target_price - (data.get("current_price") or 0),
            data.get("current_price") or 1,
        ),
    }


def _build_bridge(data: dict, financials: dict, scenarios: dict) -> dict:
    """Build bridge chart data connecting historicals to forecasts."""
    base = scenarios.get("Base", {})
    projections = base.get("projections", {})

    historical_rev = financials.get("revenue", [])
    historical_years = financials.get("years", [])
    forecast_rev = projections.get("revenue", [])
    forecast_years = projections.get("years", [])

    # Combine for bridge
    all_years = list(reversed(historical_years)) + forecast_years
    all_revenue = list(reversed(historical_rev)) + forecast_rev

    historical_eps = financials.get("eps", [])
    forecast_eps = projections.get("eps", [])
    all_eps = list(reversed(historical_eps)) + forecast_eps

    return {
        "years": all_years,
        "revenue": all_revenue,
        "eps": all_eps,
        "divider_index": len(historical_years),  # Where forecast starts
    }


def _relative_value_analysis(data: dict) -> dict:
    """Compute relative value metrics."""
    forward_pe = data.get("forward_pe")
    trailing_pe = data.get("trailing_pe")
    peg = data.get("peg_ratio")
    rev_growth = data.get("revenue_growth")

    result = {
        "forward_pe": forward_pe,
        "trailing_pe": trailing_pe,
        "peg_ratio": peg,
        "assessment": "",
    }

    assessments = []
    if peg is not None:
        if 0 < peg < 1.0:
            assessments.append("PEG < 1.0 suggests undervaluation relative to growth")
        elif peg > 2.0:
            assessments.append("PEG > 2.0 suggests premium valuation relative to growth")
        else:
            assessments.append("PEG between 1-2 suggests fair value relative to growth")

    if forward_pe is not None and trailing_pe is not None:
        if forward_pe < trailing_pe:
            assessments.append("Forward PE below trailing PE suggests expected earnings growth")
        else:
            assessments.append("Forward PE above trailing PE suggests expected earnings deceleration")

    result["assessment"] = " | ".join(assessments) if assessments else "Insufficient data for relative value assessment"
    return result

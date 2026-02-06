"""Section 8: Catalysts analysis."""

from datetime import datetime, timedelta


def analyze_catalysts(data: dict, industry_data: dict) -> dict:
    """Produce structured catalysts analysis."""
    result = {
        "quantifiable_events": _identify_events(data),
        "macro_dates": _get_macro_dates(),
        "hard_milestones": _identify_milestones(data, industry_data),
        "catalyst_summary": "",
    }

    # Summarize
    total = (len(result["quantifiable_events"]) +
             len(result["macro_dates"]) +
             len(result["hard_milestones"]))
    result["catalyst_summary"] = (
        f"Identified {total} potential catalysts: "
        f"{len(result['quantifiable_events'])} company-specific, "
        f"{len(result['macro_dates'])} macro events, "
        f"{len(result['hard_milestones'])} milestones"
    )
    return result


def _identify_events(data: dict) -> list:
    """Identify quantifiable company-specific events."""
    events = []

    # Earnings dates
    earnings_dates = data.get("earnings_dates", [])
    for ed in earnings_dates:
        events.append({
            "event": "Earnings Release",
            "date": ed,
            "type": "Recurring",
            "impact": "High - direct impact on stock price and estimates revision",
            "category": "earnings",
        })

    # Dividend dates
    ex_div = data.get("ex_dividend_date")
    if ex_div:
        events.append({
            "event": "Ex-Dividend Date",
            "date": str(ex_div),
            "type": "Recurring",
            "impact": "Low-Moderate - income-focused investors",
            "category": "dividend",
        })

    div_dates = data.get("dividend_dates", [])
    for dd in div_dates:
        events.append({
            "event": "Dividend Payment",
            "date": dd,
            "type": "Recurring",
            "impact": "Low",
            "category": "dividend",
        })

    # Analyst consensus as potential catalyst
    rec = data.get("recommendation")
    analyst_count = data.get("analyst_count")
    if rec and analyst_count:
        events.append({
            "event": f"Analyst Consensus: {rec} ({analyst_count} analysts)",
            "date": "Ongoing",
            "type": "Continuous",
            "impact": "Moderate - consensus shifts drive institutional flows",
            "category": "analyst",
        })

    if not events:
        events.append({
            "event": "No specific upcoming events identified",
            "date": "N/A",
            "type": "N/A",
            "impact": "Monitor company IR calendar for updates",
            "category": "none",
        })

    return events


def _get_macro_dates() -> list:
    """Get upcoming macro event dates."""
    now = datetime.now()
    year = now.year

    # Standard macro calendar
    macro_events = [
        {"event": "FOMC Meeting / Rate Decision", "frequency": "8x per year",
         "impact": "High - interest rate policy affects all equities",
         "next_approx": "Check Federal Reserve calendar"},
        {"event": "Non-Farm Payrolls (NFP)", "frequency": "Monthly (1st Friday)",
         "impact": "High - labor market health indicator",
         "next_approx": "First Friday of each month"},
        {"event": "CPI Release", "frequency": "Monthly",
         "impact": "High - inflation data drives Fed expectations",
         "next_approx": "~10th-15th of each month"},
        {"event": "GDP Release (Advance)", "frequency": "Quarterly",
         "impact": "High - economic growth indicator",
         "next_approx": "End of Jan, Apr, Jul, Oct"},
        {"event": "ISM Manufacturing PMI", "frequency": "Monthly",
         "impact": "Moderate - leading economic indicator",
         "next_approx": "1st business day of each month"},
        {"event": "Consumer Confidence (Conference Board)", "frequency": "Monthly",
         "impact": "Moderate - consumer sentiment indicator",
         "next_approx": "Last Tuesday of each month"},
        {"event": "Jackson Hole Symposium", "frequency": "Annual (August)",
         "impact": "High - Fed policy signals",
         "next_approx": f"August {year}"},
    ]
    return macro_events


def _identify_milestones(data: dict, industry_data: dict) -> list:
    """Identify hard milestones based on industry context."""
    milestones = []
    sector = (industry_data.get("sector") or "").lower()
    industry = (industry_data.get("industry") or "").lower()

    # Industry-specific milestones
    if "health" in sector or "pharma" in industry or "biotech" in industry:
        milestones.extend([
            {"milestone": "FDA PDUFA dates for pipeline drugs",
             "type": "Regulatory", "impact": "Very High - binary outcome events"},
            {"milestone": "Clinical trial data readouts",
             "type": "Pipeline", "impact": "Very High - pivotal data catalysts"},
            {"milestone": "Patent expiration dates",
             "type": "IP", "impact": "High - revenue cliff risk"},
        ])
    elif "technology" in sector:
        milestones.extend([
            {"milestone": "Major product launches / updates",
             "type": "Product", "impact": "High - revenue growth catalyst"},
            {"milestone": "Developer conferences / keynotes",
             "type": "Event", "impact": "Moderate - product roadmap visibility"},
            {"milestone": "Regulatory decisions (antitrust, data privacy)",
             "type": "Regulatory", "impact": "Moderate-High"},
        ])
    elif "energy" in sector:
        milestones.extend([
            {"milestone": "OPEC+ production meetings",
             "type": "Macro", "impact": "High - commodity price impact"},
            {"milestone": "Environmental regulatory deadlines",
             "type": "Regulatory", "impact": "Moderate-High"},
            {"milestone": "Major project completions / FIDs",
             "type": "Operational", "impact": "High - production growth"},
        ])
    elif "financial" in sector:
        milestones.extend([
            {"milestone": "Stress test results (CCAR/DFAST)",
             "type": "Regulatory", "impact": "High - capital return capacity"},
            {"milestone": "Capital plan announcements (buyback/dividend)",
             "type": "Corporate", "impact": "Moderate-High"},
            {"milestone": "Basel regulation implementation dates",
             "type": "Regulatory", "impact": "Moderate"},
        ])
    elif "consumer" in sector:
        milestones.extend([
            {"milestone": "Holiday season sales (Q4)",
             "type": "Seasonal", "impact": "High - make-or-break quarter"},
            {"milestone": "New store openings / market entries",
             "type": "Growth", "impact": "Moderate"},
            {"milestone": "Trade policy / tariff decisions",
             "type": "Regulatory", "impact": "Moderate-High"},
        ])

    # Universal milestones
    milestones.extend([
        {"milestone": "Annual shareholder meeting",
         "type": "Corporate", "impact": "Low-Moderate - governance changes"},
        {"milestone": "Index rebalancing (S&P 500, Russell, etc.)",
         "type": "Technical", "impact": "Moderate - passive fund flows"},
        {"milestone": "Debt maturity dates / refinancing windows",
         "type": "Financial", "impact": "Moderate - balance sheet management"},
    ])

    return milestones

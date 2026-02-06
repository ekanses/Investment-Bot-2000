"""Section 1: Company Overview analysis."""

from utils.formatting import fmt_currency, fmt_number, fmt_percent


def analyze_company_overview(data: dict) -> dict:
    """Produce structured company overview analysis."""
    overview = {
        "company_name": data.get("name", "N/A"),
        "ticker": data.get("ticker", "N/A"),
        "sector": data.get("sector", "N/A"),
        "industry": data.get("industry", "N/A"),
        "country": data.get("country", "N/A"),
        "exchange": data.get("exchange", "N/A"),
        "website": data.get("website", "N/A"),
        "employees": data.get("employees"),
        "description": data.get("description", ""),
        "market_cap": data.get("market_cap"),
        "enterprise_value": data.get("enterprise_value"),
    }

    # Revenue mix analysis
    rev_mix = data.get("revenue_mix", {})
    overview["total_revenue"] = rev_mix.get("total_revenue")
    overview["gross_margin"] = rev_mix.get("gross_margin")
    overview["cost_ratio"] = rev_mix.get("cost_ratio")

    # Capital allocation analysis
    cap_alloc = data.get("capital_allocation", {})
    overview["capital_allocation"] = _analyze_capital_allocation(cap_alloc)

    # Shareholder structure
    sh = data.get("shareholder_structure", {})
    overview["shareholder_structure"] = {
        "insider_pct": sh.get("insider_pct"),
        "institutional_pct": sh.get("institutional_pct"),
        "float_shares": sh.get("float_shares"),
        "shares_outstanding": sh.get("shares_outstanding"),
        "free_float_pct": (
            sh.get("float_shares") / sh.get("shares_outstanding")
            if sh.get("float_shares") and sh.get("shares_outstanding")
            else None
        ),
        "top_holders": sh.get("top_holders", []),
    }

    # Supply chain commentary
    overview["supply_chain_notes"] = _infer_supply_chain(data)

    return overview


def _analyze_capital_allocation(cap_alloc: dict) -> dict:
    """Analyze capital allocation trends."""
    years = cap_alloc.get("years", [])
    capex = cap_alloc.get("capex", [])
    dividends = cap_alloc.get("dividends", [])
    buybacks = cap_alloc.get("buybacks", [])

    total_capex = sum(capex) if capex else 0
    total_div = sum(dividends) if dividends else 0
    total_bb = sum(buybacks) if buybacks else 0
    total_all = total_capex + total_div + total_bb

    result = {
        "years": years,
        "capex": capex,
        "dividends": dividends,
        "buybacks": buybacks,
        "total_capex": total_capex,
        "total_dividends": total_div,
        "total_buybacks": total_bb,
        "capex_pct": total_capex / total_all if total_all else None,
        "dividend_pct": total_div / total_all if total_all else None,
        "buyback_pct": total_bb / total_all if total_all else None,
    }

    # Capital allocation style
    if total_all > 0:
        if result["capex_pct"] and result["capex_pct"] > 0.6:
            result["style"] = "Growth-Oriented (CapEx heavy)"
        elif result["dividend_pct"] and result["dividend_pct"] > 0.4:
            result["style"] = "Shareholder Return (Dividend focus)"
        elif result["buyback_pct"] and result["buyback_pct"] > 0.4:
            result["style"] = "Shareholder Return (Buyback focus)"
        else:
            result["style"] = "Balanced"
    else:
        result["style"] = "Insufficient data"

    return result


def _infer_supply_chain(data: dict) -> str:
    """Infer supply chain dependencies from sector/industry."""
    sector = data.get("sector", "").lower()
    industry = data.get("industry", "").lower()

    notes = []
    if "technology" in sector:
        notes.append("Semiconductor and hardware supply chain exposure")
        notes.append("Cloud infrastructure dependencies")
    if "consumer" in sector:
        notes.append("Retail distribution and logistics dependencies")
        notes.append("Raw material and manufacturing supply chain exposure")
    if "health" in sector:
        notes.append("Pharmaceutical manufacturing and distribution chain")
        notes.append("Regulatory approval pipeline dependencies")
    if "energy" in sector:
        notes.append("Commodity price and extraction supply chain")
        notes.append("Infrastructure and transportation dependencies")
    if "financial" in sector:
        notes.append("Counterparty and credit supply chain risks")
        notes.append("Regulatory and compliance infrastructure")
    if "industrial" in sector:
        notes.append("Raw material and component supply chain dependencies")
        notes.append("Global manufacturing and logistics exposure")
    if "communication" in sector or "telecom" in industry:
        notes.append("Network infrastructure and spectrum dependencies")
        notes.append("Content licensing and distribution chain")
    if "real estate" in sector:
        notes.append("Construction and materials supply chain")
        notes.append("Tenant and occupancy dependencies")
    if "material" in sector:
        notes.append("Mining, extraction, and raw material dependencies")
        notes.append("Global commodity and shipping supply chain")
    if "utilities" in sector:
        notes.append("Energy generation and distribution infrastructure")
        notes.append("Regulatory and fuel supply dependencies")

    if not notes:
        notes.append(f"Industry-specific supply chain analysis required for {data.get('industry', 'this sector')}")

    return " | ".join(notes)

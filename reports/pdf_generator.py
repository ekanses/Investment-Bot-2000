"""PDF Report Generator using fpdf2."""

import os
import io
from datetime import datetime
from fpdf import FPDF
from config.settings import (
    PDF_MARGIN, PDF_FONT_FAMILY, PDF_TITLE_SIZE, PDF_HEADING_SIZE,
    PDF_SUBHEADING_SIZE, PDF_BODY_SIZE, PORTER_SCALE,
)
from utils.formatting import fmt_currency, fmt_percent, fmt_number, fmt_ratio


class ReportPDF(FPDF):
    """Custom PDF class for Investment Bot reports."""

    def __init__(self, company_name: str, ticker: str):
        super().__init__()
        self.company_name = company_name
        self.ticker = ticker
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        self.set_font(PDF_FONT_FAMILY, "B", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 6, f"Investment Bot 2000 | {self.ticker} Initiation Report", align="L")
        self.cell(0, 6, datetime.now().strftime("%B %d, %Y"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.line(PDF_MARGIN, self.get_y(), self.w - PDF_MARGIN, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font(PDF_FONT_FAMILY, "I", 7)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, num: int, title: str):
        self.set_font(PDF_FONT_FAMILY, "B", PDF_HEADING_SIZE)
        self.set_text_color(25, 60, 120)
        self.ln(4)
        self.cell(0, 8, f"{num}. {title}", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(25, 60, 120)
        self.line(PDF_MARGIN, self.get_y(), self.w - PDF_MARGIN, self.get_y())
        self.ln(3)
        self.set_text_color(0, 0, 0)

    def sub_heading(self, text: str):
        self.set_font(PDF_FONT_FAMILY, "B", PDF_SUBHEADING_SIZE)
        self.set_text_color(60, 60, 60)
        self.cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)
        self.set_text_color(0, 0, 0)

    def body_text(self, text: str):
        self.set_font(PDF_FONT_FAMILY, "", PDF_BODY_SIZE)
        self.set_x(PDF_MARGIN)
        # Sanitize non-latin1 characters
        safe_text = text.encode("latin-1", errors="replace").decode("latin-1")
        self.multi_cell(self.w - 2 * PDF_MARGIN, 4.5, safe_text)
        self.ln(1)

    def bullet(self, text: str):
        self.set_font(PDF_FONT_FAMILY, "", PDF_BODY_SIZE)
        self.set_x(PDF_MARGIN)
        safe_text = text.encode("latin-1", errors="replace").decode("latin-1")
        self.multi_cell(self.w - 2 * PDF_MARGIN, 4.5, f"  - {safe_text}")

    def key_value(self, key: str, value: str):
        self.set_font(PDF_FONT_FAMILY, "B", PDF_BODY_SIZE)
        self.set_x(PDF_MARGIN)
        safe_val = str(value).encode("latin-1", errors="replace").decode("latin-1")
        self.cell(55, 4.5, f"{key}:")
        self.set_font(PDF_FONT_FAMILY, "", PDF_BODY_SIZE)
        self.cell(0, 4.5, safe_val, new_x="LMARGIN", new_y="NEXT")

    def simple_table(self, headers: list, rows: list, col_widths: list = None):
        """Draw a simple table."""
        if not col_widths:
            col_widths = [(self.w - 2 * PDF_MARGIN) / len(headers)] * len(headers)

        # Header
        self.set_font(PDF_FONT_FAMILY, "B", 8)
        self.set_fill_color(25, 60, 120)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 6, str(h), border=1, fill=True, align="C")
        self.ln()

        # Rows
        self.set_font(PDF_FONT_FAMILY, "", 7.5)
        self.set_text_color(0, 0, 0)
        fill = False
        for row in rows:
            if self.get_y() > self.h - 30:
                self.add_page()
                # Repeat header
                self.set_font(PDF_FONT_FAMILY, "B", 8)
                self.set_fill_color(25, 60, 120)
                self.set_text_color(255, 255, 255)
                for i, h in enumerate(headers):
                    self.cell(col_widths[i], 6, str(h), border=1, fill=True, align="C")
                self.ln()
                self.set_font(PDF_FONT_FAMILY, "", 7.5)
                self.set_text_color(0, 0, 0)
                fill = False

            if fill:
                self.set_fill_color(240, 240, 245)
            for i, val in enumerate(row):
                self.cell(col_widths[i], 5, str(val)[:30], border=1,
                          fill=fill, align="C" if i > 0 else "L")
            self.ln()
            fill = not fill
        self.ln(2)


def generate_report(
    overview: dict, management: dict, industry: dict,
    competitive: dict, operating: dict, financials_analysis: dict,
    forecasts: dict, catalysts: dict, raw_financials: dict
) -> bytes:
    """Generate the complete PDF report and return as bytes."""

    company_name = overview.get("company_name", "Company")
    ticker = overview.get("ticker", "XXX")

    pdf = ReportPDF(company_name, ticker)
    pdf.alias_nb_pages()
    pdf.set_margins(PDF_MARGIN, 20, PDF_MARGIN)
    pdf.add_page()

    # Cover title
    pdf.set_font(PDF_FONT_FAMILY, "B", PDF_TITLE_SIZE)
    pdf.set_text_color(25, 60, 120)
    pdf.ln(15)
    pdf.cell(0, 12, f"{company_name} ({ticker})", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(PDF_FONT_FAMILY, "", 12)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, "Initiation of Coverage Report", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, datetime.now().strftime("%B %d, %Y"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # Key stats box
    pdf.set_draw_color(25, 60, 120)
    pdf.set_line_width(0.5)
    box_y = pdf.get_y()
    pdf.rect(PDF_MARGIN, box_y, pdf.w - 2 * PDF_MARGIN, 30)
    pdf.set_line_width(0.2)
    pdf.ln(3)
    pdf.key_value("Sector / Industry", f"{overview.get('sector', 'N/A')} / {overview.get('industry', 'N/A')}")
    pdf.key_value("Market Cap", fmt_currency(overview.get('market_cap')))
    pdf.key_value("Enterprise Value", fmt_currency(overview.get('enterprise_value')))
    pdf.key_value("Employees", fmt_number(overview.get('employees'), decimals=0))
    pdf.key_value("Exchange", overview.get('exchange', 'N/A'))
    pdf.ln(5)

    # Forecast summary if available
    if forecasts.get("weighted_target"):
        pdf.set_font(PDF_FONT_FAMILY, "B", 10)
        pdf.set_text_color(25, 60, 120)
        wt = forecasts["weighted_target"]
        wu = forecasts.get("weighted_upside")
        price = forecasts.get("current_price", 0)
        pdf.cell(0, 7,
                 f"Weighted Target: ${wt:,.0f}  |  Current: ${price:,.0f}  |  "
                 f"Upside: {fmt_percent(wu)}",
                 align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
    pdf.ln(3)

    # ---- SECTION 1: Company Overview ----
    pdf.section_title(1, "Company Overview")

    pdf.sub_heading("Business Description")
    desc = overview.get("description", "N/A")
    # Truncate long descriptions
    if len(desc) > 1500:
        desc = desc[:1500] + "..."
    pdf.body_text(desc)

    pdf.sub_heading("Key Facts")
    pdf.key_value("Country", overview.get("country", "N/A"))
    pdf.key_value("Website", overview.get("website", "N/A"))
    pdf.key_value("Total Revenue", fmt_currency(overview.get("total_revenue")))
    pdf.key_value("Gross Margin", fmt_percent(overview.get("gross_margin")))
    pdf.ln(2)

    pdf.sub_heading("Supply Chain Dependencies")
    pdf.body_text(overview.get("supply_chain_notes", "N/A"))

    # Capital Allocation
    cap = overview.get("capital_allocation", {})
    pdf.sub_heading("Capital Allocation Track Record")
    pdf.key_value("Style", cap.get("style", "N/A"))
    pdf.key_value("Total CapEx (cumulative)", fmt_currency(cap.get("total_capex")))
    pdf.key_value("Total Dividends (cumulative)", fmt_currency(cap.get("total_dividends")))
    pdf.key_value("Total Buybacks (cumulative)", fmt_currency(cap.get("total_buybacks")))
    if cap.get("capex_pct"):
        pdf.key_value("CapEx %", fmt_percent(cap["capex_pct"]))
    if cap.get("dividend_pct"):
        pdf.key_value("Dividend %", fmt_percent(cap["dividend_pct"]))
    if cap.get("buyback_pct"):
        pdf.key_value("Buyback %", fmt_percent(cap["buyback_pct"]))
    pdf.ln(2)

    # Shareholder Structure
    sh = overview.get("shareholder_structure", {})
    pdf.sub_heading("Shareholder Structure & Free Float")
    pdf.key_value("Insider Ownership", fmt_percent(sh.get("insider_pct")))
    pdf.key_value("Institutional Ownership", fmt_percent(sh.get("institutional_pct")))
    pdf.key_value("Free Float", fmt_number(sh.get("float_shares"), decimals=0))
    pdf.key_value("Shares Outstanding", fmt_number(sh.get("shares_outstanding"), decimals=0))

    holders = sh.get("top_holders", [])
    if holders:
        pdf.ln(2)
        pdf.sub_heading("Top Institutional Holders")
        headers = ["Holder", "Shares", "% Held"]
        rows = []
        for h in holders[:8]:
            rows.append([
                str(h.get("holder", ""))[:30],
                fmt_number(h.get("shares"), decimals=0),
                fmt_percent(h.get("pct")) if h.get("pct") else "N/A",
            ])
        pdf.simple_table(headers, rows, [80, 45, 45])

    # ---- SECTION 2: Management Assessment ----
    pdf.add_page()
    pdf.section_title(2, "Management Assessment")

    # Officers
    officers = management.get("officers", [])
    if officers:
        pdf.sub_heading("Key Officers")
        headers = ["Name", "Title", "Age", "Total Pay"]
        rows = []
        for o in officers[:8]:
            rows.append([
                str(o.get("name", "N/A"))[:25],
                str(o.get("title", "N/A"))[:30],
                str(o.get("age", "N/A")),
                fmt_currency(o.get("total_pay")),
            ])
        pdf.simple_table(headers, rows, [40, 55, 20, 55])

    # Governance scores
    gov = management.get("governance_scores", {})
    pdf.sub_heading("Governance Risk Scores (1-10, lower is better)")
    for k, label in [
        ("overall_risk", "Overall Risk"),
        ("audit_risk", "Audit Risk"),
        ("board_risk", "Board Risk"),
        ("compensation_risk", "Compensation Risk"),
        ("shareholder_rights_risk", "Shareholder Rights Risk"),
    ]:
        val = gov.get(k)
        pdf.key_value(label, f"{val}/10" if val is not None else "N/A")
    pdf.ln(2)

    # Track record
    track = management.get("guidance_track_record", {})
    pdf.sub_heading("Track Record vs Guidance")
    pdf.key_value("Consistency Rating", track.get("consistency_rating", "N/A"))
    pdf.key_value("Quarters Tracked", str(track.get("total_quarters", 0)))
    pdf.key_value("Beats / Misses / In-Line",
                  f"{track.get('beats', 0)} / {track.get('misses', 0)} / {track.get('in_line', 0)}")
    avg_surprise = track.get("avg_surprise_pct")
    pdf.key_value("Avg Surprise %", f"{avg_surprise:.1f}%" if avg_surprise is not None else "N/A")
    pdf.ln(2)

    # Incentive alignment
    incentive = management.get("incentive_alignment", {})
    pdf.sub_heading("Incentive Alignment with Minority Shareholders")
    pdf.key_value("Skin in the Game", incentive.get("skin_in_game", "Unknown"))
    pdf.key_value("Alignment Score", f"{incentive.get('alignment_score', 'N/A')}/5")
    for flag in incentive.get("compensation_flags", []):
        pdf.bullet(flag)
    pdf.ln(2)

    # Succession
    succession = management.get("succession_assessment", {})
    pdf.sub_heading("Succession Planning & Bench Strength")
    pdf.key_value("Team Depth", succession.get("depth_assessment", "Unknown"))
    pdf.key_value("Key Person Risk", succession.get("key_person_risk", "Unknown"))
    pdf.ln(2)

    # ---- SECTION 3: Industry & Macro Context ----
    pdf.add_page()
    pdf.section_title(3, "Industry & Macro Context")

    # Market position
    mkt_pos = industry.get("market_position", {})
    pdf.sub_heading("Market Position")
    pdf.key_value("Market Cap Tier", mkt_pos.get("market_cap_tier", "N/A"))
    pdf.key_value("Inferred Position", mkt_pos.get("inferred_position", "N/A"))
    pdf.ln(2)

    # Growth comparison
    growth = industry.get("growth_comparison", {})
    pdf.sub_heading("Growth Profile vs TAM")
    pdf.key_value("Revenue Growth", fmt_percent(growth.get("company_revenue_growth")))
    pdf.key_value("Earnings Growth", fmt_percent(growth.get("company_earnings_growth")))
    pdf.key_value("PEG Ratio", fmt_ratio(growth.get("peg_ratio")))
    pdf.key_value("Assessment", growth.get("assessment", "N/A"))
    pdf.ln(2)

    # Porter's Five Forces
    porters = industry.get("porters_five_forces", {})
    pdf.sub_heading("Competitive Landscape (Porter's Five Forces)")
    force_names = {
        "threat_of_new_entrants": "Threat of New Entrants",
        "bargaining_power_suppliers": "Supplier Bargaining Power",
        "bargaining_power_buyers": "Buyer Bargaining Power",
        "threat_of_substitutes": "Threat of Substitutes",
        "competitive_rivalry": "Competitive Rivalry",
    }
    headers = ["Force", "Score", "Assessment"]
    rows = []
    for key, label in force_names.items():
        force = porters.get(key, {})
        score = force.get("score", "N/A")
        rating = PORTER_SCALE.get(score, "N/A") if isinstance(score, int) else "N/A"
        rows.append([label, f"{score}/5 ({rating})", force.get("rationale", "")[:50]])
    overall = porters.get("overall_competitive_intensity", {})
    rows.append(["OVERALL", f"{overall.get('score', 'N/A')}/5",
                 overall.get("assessment", "")])
    pdf.simple_table(headers, rows, [50, 35, 85])

    # Analyst consensus
    consensus = industry.get("analyst_consensus", {})
    pdf.sub_heading("Analyst Consensus")
    pdf.key_value("Recommendation", str(consensus.get("recommendation", "N/A")).upper())
    pdf.key_value("# Analysts", str(consensus.get("analyst_count", "N/A")))
    pdf.key_value("Target Mean", fmt_currency(consensus.get("target_mean"), decimals=0))
    pdf.key_value("Target Range",
                  f"{fmt_currency(consensus.get('target_low'), decimals=0)} - "
                  f"{fmt_currency(consensus.get('target_high'), decimals=0)}")
    pdf.key_value("Implied Upside", fmt_percent(consensus.get("upside_pct")))
    pdf.ln(2)

    # Regulatory
    reg = industry.get("regulatory_environment", {})
    pdf.sub_heading("Regulatory Environment")
    pdf.key_value("Risk Level", reg.get("risk_level", "N/A"))
    for factor in reg.get("key_factors", []):
        pdf.bullet(factor)
    pdf.ln(2)

    # Macro sensitivities
    macro = industry.get("macro_sensitivities", {})
    pdf.sub_heading("Macro Sensitivities")
    pdf.key_value("Beta", f"{macro.get('beta', 'N/A')}")
    pdf.key_value("Market Sensitivity", macro.get("market_sensitivity", "N/A"))
    factors = macro.get("factors", [])
    if factors:
        headers = ["Factor", "Sensitivity", "Direction"]
        rows = [[f.get("factor", ""), f.get("sensitivity", ""),
                 f.get("direction", "")[:50]] for f in factors]
        pdf.simple_table(headers, rows, [40, 30, 100])

    # ---- SECTION 4: Competitive Positioning ----
    pdf.add_page()
    pdf.section_title(4, "Competitive Positioning")

    # Moats
    moats = competitive.get("moats", {})
    pdf.sub_heading(f"Economic Moat Assessment: {moats.get('moat_strength', 'N/A')}")
    for moat in moats.get("identified_moats", []):
        pdf.bullet(f"{moat.get('type', 'N/A')}: {moat.get('evidence', '')}")
    pdf.ln(2)

    # Peer benchmarking
    bench = competitive.get("peer_benchmarking", {})
    pdf.sub_heading("Peer Benchmarking")
    pdf.body_text(bench.get("summary", "No peer data available."))
    peer_table = bench.get("table", [])
    if peer_table:
        headers = ["Ticker", "Mkt Cap", "Rev Grwth", "Op Margin", "ROE", "Fwd PE"]
        rows = []
        for p in peer_table[:7]:
            rows.append([
                str(p.get("Ticker", ""))[:8],
                fmt_currency(p.get("Market Cap")),
                fmt_percent(p.get("Revenue Growth")),
                fmt_percent(p.get("Operating Margin")),
                fmt_percent(p.get("ROE")),
                f"{p.get('Forward PE', 'N/A'):.1f}x" if p.get("Forward PE") else "N/A",
            ])
        pdf.simple_table(headers, rows, [22, 32, 28, 28, 28, 32])

    # Market share
    ms = competitive.get("market_share_analysis", {})
    pdf.sub_heading("Market Share Analysis")
    pdf.key_value("Trend", ms.get("trend", "N/A"))
    pdf.key_value("Growth Assessment", ms.get("growth_assessment", "N/A"))
    pdf.ln(2)

    # SWOT
    swot = competitive.get("swot", {})
    pdf.sub_heading("SWOT Analysis")
    for category, items in [
        ("Strengths", swot.get("strengths", [])),
        ("Weaknesses", swot.get("weaknesses", [])),
        ("Opportunities", swot.get("opportunities", [])),
        ("Threats", swot.get("threats", [])),
    ]:
        pdf.set_font(PDF_FONT_FAMILY, "B", PDF_BODY_SIZE)
        pdf.cell(0, 5, category, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(PDF_FONT_FAMILY, "", PDF_BODY_SIZE)
        for item in items:
            pdf.bullet(item)
        pdf.ln(1)

    # Porter's cross-reference
    cross_ref = swot.get("porter_cross_reference", [])
    if cross_ref:
        pdf.sub_heading("SWOT x Porter's Cross-Reference")
        for cr in cross_ref:
            pdf.bullet(cr)
        pdf.ln(2)

    # ---- SECTION 5: Operating Model Deep Dive ----
    pdf.add_page()
    pdf.section_title(5, "Operating Model Deep Dive")

    # Revenue drivers
    rev_drivers = operating.get("revenue_drivers", {})
    pdf.sub_heading("Key Revenue Drivers")
    pdf.key_value("Latest Revenue", fmt_currency(rev_drivers.get("total_revenue_latest")))
    pdf.key_value("Revenue Growth", fmt_percent(rev_drivers.get("revenue_growth_rate")))
    pdf.key_value("Quarterly Growth", fmt_percent(rev_drivers.get("quarterly_growth")))
    pdf.key_value("Growth Stability", rev_drivers.get("growth_stability", "N/A"))
    pdf.ln(2)

    # Cost structure
    cost = operating.get("cost_structure", {})
    pdf.sub_heading("Cost Structure Breakdown")
    cbd = cost.get("cost_breakdown", [])
    if cbd:
        headers = ["Category", "Amount", "% of Revenue"]
        rows = [[c["category"], fmt_currency(c.get("amount")),
                 fmt_percent(c.get("pct_of_revenue"))] for c in cbd]
        pdf.simple_table(headers, rows, [70, 45, 55])
    pdf.key_value("Operating Leverage", cost.get("operating_leverage", "N/A"))
    pdf.key_value("Cost Trend", cost.get("cost_trend", "N/A"))
    pdf.ln(2)

    # Unit economics
    ue = operating.get("unit_economics", {})
    pdf.sub_heading("Unit Economics")
    pdf.key_value("Employees", fmt_number(ue.get("employees"), decimals=0))
    pdf.key_value("Revenue/Employee", fmt_currency(ue.get("revenue_per_employee")))
    for metric in ue.get("efficiency_metrics", []):
        pdf.bullet(f"{metric['metric']}: {metric.get('assessment', '')}")
    pdf.ln(2)

    # KPIs
    kpis = operating.get("key_kpis", [])
    pdf.sub_heading("Key KPIs the Market Monitors")
    if kpis:
        headers = ["KPI", "Current Value", "Importance"]
        rows = []
        for k in kpis:
            val = k.get("value")
            if isinstance(val, float) and abs(val) < 1:
                val_str = fmt_percent(val)
            elif isinstance(val, (int, float)):
                val_str = fmt_number(val)
            else:
                val_str = str(val) if val else "N/A"
            rows.append([k.get("kpi", ""), val_str, k.get("importance", "")[:40]])
        pdf.simple_table(headers, rows, [40, 35, 95])

    # ---- SECTION 6: Historical Financial Analysis ----
    pdf.add_page()
    pdf.section_title(6, "Historical Financial Analysis")

    # P&L summary
    pnl = financials_analysis.get("income_statement_summary", {})
    years = pnl.get("years", [])
    pdf.sub_heading("Income Statement Summary (5-Year)")
    if years:
        headers = ["Metric"] + years
        w = [35] + [((pdf.w - 2 * PDF_MARGIN - 35) / len(years))] * len(years)
        metrics = [
            ("Revenue", pnl.get("revenue", []), fmt_currency),
            ("Gross Profit", pnl.get("gross_profit", []), fmt_currency),
            ("Operating Inc", pnl.get("operating_income", []), fmt_currency),
            ("Net Income", pnl.get("net_income", []), fmt_currency),
            ("EPS", pnl.get("eps", []), lambda v: f"${v:.2f}" if v else "N/A"),
            ("Gross Margin", pnl.get("gross_margin", []), fmt_percent),
            ("Op Margin", pnl.get("operating_margin", []), fmt_percent),
            ("Net Margin", pnl.get("net_margin", []), fmt_percent),
        ]
        rows = []
        for label, values, formatter in metrics:
            row = [label]
            for v in values:
                row.append(formatter(v) if v is not None else "N/A")
            rows.append(row)
        pdf.simple_table(headers, rows, w)

    pdf.key_value("Revenue CAGR", fmt_percent(pnl.get("revenue_cagr")))
    pdf.key_value("Net Income CAGR", fmt_percent(pnl.get("net_income_cagr")))
    pdf.ln(2)

    # Balance sheet
    bs = financials_analysis.get("balance_sheet_summary", {})
    pdf.sub_heading("Balance Sheet Summary")
    if years:
        headers = ["Metric"] + years
        metrics_bs = [
            ("Total Assets", bs.get("total_assets", []), fmt_currency),
            ("Total Debt", bs.get("total_debt", []), fmt_currency),
            ("Total Equity", bs.get("total_equity", []), fmt_currency),
            ("Cash", bs.get("cash", []), fmt_currency),
            ("Net Debt", bs.get("net_debt", []), fmt_currency),
        ]
        rows = []
        for label, values, formatter in metrics_bs:
            row = [label]
            for v in values:
                row.append(formatter(v) if v is not None else "N/A")
            rows.append(row)
        pdf.simple_table(headers, rows, w)

    # Cash flow
    cf = financials_analysis.get("cash_flow_summary", {})
    pdf.sub_heading("Cash Flow Summary")
    if years:
        headers = ["Metric"] + years
        metrics_cf = [
            ("Operating CF", cf.get("operating_cash_flow", []), fmt_currency),
            ("CapEx", cf.get("capex", []), fmt_currency),
            ("Free Cash Flow", cf.get("free_cash_flow", []), fmt_currency),
            ("FCF Margin", cf.get("fcf_margin", []), fmt_percent),
        ]
        rows = []
        for label, values, formatter in metrics_cf:
            row = [label]
            for v in values:
                row.append(formatter(v) if v is not None else "N/A")
            rows.append(row)
        pdf.simple_table(headers, rows, w)

    # Quality of earnings
    qoe = financials_analysis.get("quality_of_earnings", {})
    pdf.sub_heading(f"Quality of Earnings: {qoe.get('assessment', 'N/A')} ({qoe.get('score', 'N/A')}/5)")
    for factor in qoe.get("factors", []):
        pdf.bullet(factor)
    pdf.ln(2)

    # Leverage
    lev = financials_analysis.get("leverage_liquidity", {})
    pdf.sub_heading("Leverage & Liquidity")
    cl = lev.get("current_leverage", {})
    pdf.key_value("Debt/Equity", fmt_ratio(cl.get("debt_to_equity")))
    pdf.key_value("Net Debt/EBITDA", fmt_ratio(cl.get("net_debt_to_ebitda")))
    pdf.key_value("Current Ratio", fmt_ratio(cl.get("current_ratio")))
    pdf.key_value("Leverage Trend", lev.get("leverage_trend", "N/A"))
    pdf.key_value("Liquidity", lev.get("liquidity_assessment", "N/A"))
    for flag in lev.get("flags", []):
        pdf.bullet(f"FLAG: {flag}")
    pdf.ln(2)

    # Returns
    returns = financials_analysis.get("return_metrics", {})
    pdf.sub_heading("Return Metrics")
    pdf.body_text(returns.get("assessment", "N/A"))
    if years and returns.get("roic"):
        headers = ["Metric"] + years
        metrics_ret = [
            ("ROE", returns.get("roe", []), fmt_percent),
            ("ROA", returns.get("roa", []), fmt_percent),
            ("ROIC", returns.get("roic", []), fmt_percent),
        ]
        rows = []
        for label, values, formatter in metrics_ret:
            row = [label]
            for v in values:
                row.append(formatter(v) if v is not None else "N/A")
            rows.append(row)
        pdf.simple_table(headers, rows, w)

    # ---- SECTION 7: Forecasts & Scenario Building ----
    pdf.add_page()
    pdf.section_title(7, "Forecasts & Scenario Building")

    current_price = forecasts.get("current_price", 0)
    pdf.key_value("Current Price", f"${current_price:,.2f}" if current_price else "N/A")
    pdf.key_value("Weighted Target", fmt_currency(forecasts.get("weighted_target"), decimals=0))
    pdf.key_value("Weighted Upside", fmt_percent(forecasts.get("weighted_upside")))
    pdf.ln(2)

    # Scenarios
    scenarios = forecasts.get("scenarios", {})
    probs = forecasts.get("scenario_probabilities", {})
    for label, sc in scenarios.items():
        pdf.sub_heading(f"{label} Case (Probability: {fmt_percent(probs.get(label.lower(), 0))})")
        assumptions = sc.get("assumptions", {})
        pdf.key_value("Revenue Growth", fmt_percent(assumptions.get("revenue_growth")))
        pdf.key_value("PE Multiple", fmt_ratio(assumptions.get("pe_multiple")))
        pdf.key_value("Target Price", f"${sc.get('target_price', 0):,.0f}")
        pdf.key_value("DCF Value", f"${sc.get('dcf_value', 0):,.0f}")
        pdf.key_value("Implied Return", fmt_percent(sc.get("upside_pct")))

        proj = sc.get("projections", {})
        proj_years = proj.get("years", [])
        if proj_years:
            headers = ["Year"] + proj_years
            w_proj = [30] + [((pdf.w - 2 * PDF_MARGIN - 30) / len(proj_years))] * len(proj_years)
            rows = [
                ["Revenue"] + [fmt_currency(v) for v in proj.get("revenue", [])],
                ["EPS"] + [f"${v:.2f}" if v else "N/A" for v in proj.get("eps", [])],
                ["FCF"] + [fmt_currency(v) for v in proj.get("fcf", [])],
            ]
            pdf.simple_table(headers, rows, w_proj)
        pdf.ln(1)

    # Analyst targets comparison
    at = forecasts.get("analyst_targets", {})
    pdf.sub_heading("Analyst Target Comparison")
    pdf.key_value("Analyst Mean", fmt_currency(at.get("mean"), decimals=0))
    pdf.key_value("Analyst High", fmt_currency(at.get("high"), decimals=0))
    pdf.key_value("Analyst Low", fmt_currency(at.get("low"), decimals=0))
    pdf.ln(2)

    # Relative value
    rv = forecasts.get("relative_value", {})
    pdf.sub_heading("Relative Value")
    pdf.key_value("Forward PE", fmt_ratio(rv.get("forward_pe")))
    pdf.key_value("Trailing PE", fmt_ratio(rv.get("trailing_pe")))
    pdf.key_value("PEG Ratio", fmt_ratio(rv.get("peg_ratio")))
    pdf.body_text(rv.get("assessment", ""))
    pdf.ln(2)

    # ---- SECTION 8: Catalysts ----
    pdf.add_page()
    pdf.section_title(8, "Catalysts & Event Calendar")

    pdf.body_text(catalysts.get("catalyst_summary", ""))
    pdf.ln(2)

    # Company events
    events = catalysts.get("quantifiable_events", [])
    pdf.sub_heading("Quantifiable Company Events")
    if events:
        headers = ["Event", "Date", "Type", "Impact"]
        rows = [[e.get("event", "")[:35], e.get("date", ""),
                 e.get("type", ""), e.get("impact", "")[:35]] for e in events]
        pdf.simple_table(headers, rows, [50, 30, 25, 65])

    # Macro dates
    macro_events = catalysts.get("macro_dates", [])
    pdf.sub_heading("Key Macro Event Calendar")
    if macro_events:
        headers = ["Event", "Frequency", "Impact"]
        rows = [[m.get("event", "")[:40], m.get("frequency", ""),
                 m.get("impact", "")[:40]] for m in macro_events]
        pdf.simple_table(headers, rows, [60, 40, 70])

    # Milestones
    milestones = catalysts.get("hard_milestones", [])
    pdf.sub_heading("Hard Milestones")
    if milestones:
        headers = ["Milestone", "Type", "Impact"]
        rows = [[m.get("milestone", "")[:45], m.get("type", ""),
                 m.get("impact", "")[:35]] for m in milestones]
        pdf.simple_table(headers, rows, [70, 30, 70])

    # Disclaimer
    pdf.ln(5)
    pdf.set_font(PDF_FONT_FAMILY, "I", 7)
    pdf.set_text_color(128, 128, 128)
    pdf.multi_cell(0, 3.5,
        "DISCLAIMER: This report is generated algorithmically using publicly available data "
        "from financial APIs. It is intended for informational and educational purposes only "
        "and does not constitute investment advice. All forecasts, scenarios, and assessments "
        "are based on quantitative heuristics and should be supplemented with professional "
        "analysis. Past performance is not indicative of future results. Always conduct your "
        "own due diligence before making investment decisions."
    )

    # Output
    return pdf.output()

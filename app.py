"""Investment Bot 2000 - Stock Initiation Report Generator.

A Streamlit application that generates comprehensive stock initiation reports
following a professional equity research framework.

Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import time

from config.settings import APP_TITLE, APP_ICON, COLORS
from data.fetcher import StockDataFetcher
from analysis.company_overview import analyze_company_overview
from analysis.management import analyze_management
from analysis.industry_macro import analyze_industry_macro
from analysis.competitive import analyze_competitive_positioning
from analysis.operating_model import analyze_operating_model
from analysis.financial_analysis import analyze_financials
from analysis.forecasts import build_forecasts
from analysis.catalysts import analyze_catalysts
from reports.pdf_generator import generate_report
from utils.formatting import fmt_currency, fmt_percent, fmt_ratio, fmt_number
from utils.charts import (
    price_chart, revenue_profit_chart, margin_chart,
    return_metrics_chart, leverage_chart, scenario_waterfall,
    peer_scatter, capital_allocation_chart, fcf_bridge_chart,
)

# Page config
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #193C78; margin-bottom: 0; }
    .sub-header { font-size: 1rem; color: #666; margin-top: 0; }
    .metric-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        border-radius: 10px; padding: 15px; margin: 5px 0;
    }
    .section-divider { border-top: 2px solid #193C78; margin: 20px 0; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #f0f2f6; border-radius: 4px 4px 0 0;
        padding: 8px 16px;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">Investment Bot 2000</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Stock Initiation Report Generator</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("Stock Selection")
    ticker_input = st.text_input(
        "Enter Stock Ticker",
        value="",
        placeholder="e.g. AAPL, MSFT, GOOGL",
        help="Enter a valid stock ticker symbol",
    ).upper().strip()

    generate_btn = st.button("Generate Report", type="primary", use_container_width=True)

    st.divider()
    st.caption("**How it works:**")
    st.caption("1. Enter a stock ticker above")
    st.caption("2. Click 'Generate Report'")
    st.caption("3. Review the 8-section analysis")
    st.caption("4. Download the PDF report")
    st.divider()
    st.caption(
        "Data sourced from Yahoo Finance. "
        "For informational purposes only - not investment advice."
    )


def run_analysis(ticker: str):
    """Run the full analysis pipeline."""
    progress = st.progress(0, text="Initializing data fetch...")
    fetcher = StockDataFetcher(ticker)

    # Step 1: Fetch all data
    progress.progress(5, text="Fetching company data...")
    overview_data = fetcher.get_company_overview()

    progress.progress(15, text="Fetching management data...")
    mgmt_data = fetcher.get_management_data()

    progress.progress(25, text="Fetching industry data...")
    industry_data = fetcher.get_industry_data()

    progress.progress(35, text="Fetching financial history...")
    financial_history = fetcher.get_financial_history()

    progress.progress(45, text="Fetching operating KPIs...")
    operating_data = fetcher.get_operating_kpis()

    progress.progress(50, text="Fetching peer data...")
    peer_data = fetcher.get_peer_data()

    progress.progress(55, text="Fetching forecast inputs...")
    forecast_inputs = fetcher.get_forecast_inputs()

    progress.progress(60, text="Fetching catalyst data...")
    catalyst_data = fetcher.get_catalyst_data()

    progress.progress(65, text="Fetching price history...")
    hist = fetcher.hist

    # Step 2: Run analysis
    progress.progress(70, text="Analyzing company overview...")
    overview = analyze_company_overview(overview_data)

    progress.progress(75, text="Analyzing management...")
    management = analyze_management(mgmt_data)

    progress.progress(80, text="Analyzing industry & macro...")
    industry = analyze_industry_macro(industry_data, financial_history)

    progress.progress(82, text="Analyzing competitive positioning...")
    competitive = analyze_competitive_positioning(
        {**industry_data, **overview_data, "ticker": ticker},
        peer_data, financial_history,
        industry.get("porters_five_forces", {}),
    )

    progress.progress(85, text="Analyzing operating model...")
    operating = analyze_operating_model(operating_data)

    progress.progress(87, text="Analyzing financials...")
    financials_analysis = analyze_financials(financial_history)

    progress.progress(90, text="Building forecasts & scenarios...")
    forecasts = build_forecasts(forecast_inputs)

    progress.progress(92, text="Analyzing catalysts...")
    catalysts = analyze_catalysts(catalyst_data, industry_data)

    # Step 3: Generate PDF
    progress.progress(95, text="Generating PDF report...")
    pdf_bytes = generate_report(
        overview, management, industry, competitive,
        operating, financials_analysis, forecasts, catalysts,
        financial_history,
    )

    progress.progress(100, text="Complete!")
    time.sleep(0.5)
    progress.empty()

    return {
        "overview": overview,
        "management": management,
        "industry": industry,
        "competitive": competitive,
        "operating": operating,
        "financials_analysis": financials_analysis,
        "forecasts": forecasts,
        "catalysts": catalysts,
        "financial_history": financial_history,
        "peer_data": peer_data,
        "hist": hist,
        "pdf_bytes": pdf_bytes,
        "ticker": ticker,
    }


# Main area
if generate_btn and ticker_input:
    try:
        results = run_analysis(ticker_input)

        # Store in session state
        st.session_state["results"] = results
        st.session_state["ticker"] = ticker_input

    except Exception as e:
        st.error(f"Error generating report: {str(e)}")
        st.info("Please verify the ticker symbol is valid and try again.")

# Display results if available
if "results" in st.session_state:
    r = st.session_state["results"]
    ticker = r["ticker"]
    overview = r["overview"]
    management = r["management"]
    industry = r["industry"]
    competitive = r["competitive"]
    operating = r["operating"]
    financials_analysis = r["financials_analysis"]
    forecasts = r["forecasts"]
    catalysts = r["catalysts"]
    financial_history = r["financial_history"]
    peer_data = r["peer_data"]
    hist = r["hist"]
    pdf_bytes = r["pdf_bytes"]

    # Download button
    st.download_button(
        label=f"Download Full PDF Report - {ticker}",
        data=pdf_bytes,
        file_name=f"{ticker}_Initiation_Report.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )

    st.divider()

    # Key metrics row
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Market Cap", fmt_currency(overview.get("market_cap")))
    with col2:
        st.metric("EV", fmt_currency(overview.get("enterprise_value")))
    with col3:
        weighted_target = forecasts.get("weighted_target", 0)
        current_price = forecasts.get("current_price", 0)
        st.metric("Target Price", f"${weighted_target:,.0f}" if weighted_target else "N/A",
                  delta=fmt_percent(forecasts.get("weighted_upside")))
    with col4:
        moat = competitive.get("moats", {}).get("moat_strength", "N/A")
        st.metric("Moat", moat)
    with col5:
        qoe = financials_analysis.get("quality_of_earnings", {})
        st.metric("Earnings Quality", f"{qoe.get('score', 'N/A')}/5")

    # Tabs for each section
    tabs = st.tabs([
        "1. Company", "2. Management", "3. Industry", "4. Competitive",
        "5. Operating", "6. Financials", "7. Forecasts", "8. Catalysts"
    ])

    # ---- TAB 1: Company Overview ----
    with tabs[0]:
        st.header(f"{overview.get('company_name', ticker)} ({ticker})")
        st.caption(f"{overview.get('sector', '')} | {overview.get('industry', '')} | {overview.get('exchange', '')}")
        st.write(overview.get("description", ""))

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Key Facts")
            facts = {
                "Country": overview.get("country"),
                "Employees": fmt_number(overview.get("employees"), decimals=0),
                "Website": overview.get("website"),
                "Total Revenue": fmt_currency(overview.get("total_revenue")),
                "Gross Margin": fmt_percent(overview.get("gross_margin")),
            }
            for k, v in facts.items():
                st.write(f"**{k}:** {v}")

        with col2:
            st.subheader("Shareholder Structure")
            sh = overview.get("shareholder_structure", {})
            sh_facts = {
                "Insider Ownership": fmt_percent(sh.get("insider_pct")),
                "Institutional Ownership": fmt_percent(sh.get("institutional_pct")),
                "Free Float": fmt_number(sh.get("float_shares"), decimals=0),
                "Shares Outstanding": fmt_number(sh.get("shares_outstanding"), decimals=0),
            }
            for k, v in sh_facts.items():
                st.write(f"**{k}:** {v}")

        # Price chart
        if hist is not None and not hist.empty:
            st.plotly_chart(price_chart(hist, ticker), use_container_width=True)

        # Capital allocation
        st.subheader("Capital Allocation Track Record")
        cap = overview.get("capital_allocation", {})
        st.write(f"**Allocation Style:** {cap.get('style', 'N/A')}")
        cap_years = cap.get("years", [])
        if cap_years:
            st.plotly_chart(
                capital_allocation_chart(
                    cap.get("capex", []), cap.get("dividends", []),
                    cap.get("buybacks", []), cap_years,
                ),
                use_container_width=True,
            )

        st.subheader("Supply Chain Dependencies")
        st.write(overview.get("supply_chain_notes", "N/A"))

        # Top holders
        holders = sh.get("top_holders", [])
        if holders:
            st.subheader("Top Institutional Holders")
            df_holders = pd.DataFrame(holders)
            st.dataframe(df_holders, use_container_width=True)

    # ---- TAB 2: Management ----
    with tabs[1]:
        st.header("Management Assessment")

        officers = management.get("officers", [])
        if officers:
            st.subheader("Key Officers")
            df_officers = pd.DataFrame(officers)
            st.dataframe(df_officers, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Governance Risk Scores")
            gov = management.get("governance_scores", {})
            for k, label in [
                ("overall_risk", "Overall Risk"),
                ("audit_risk", "Audit Risk"),
                ("board_risk", "Board Risk"),
                ("compensation_risk", "Compensation Risk"),
                ("shareholder_rights_risk", "Shareholder Rights"),
            ]:
                val = gov.get(k)
                st.write(f"**{label}:** {val}/10" if val else f"**{label}:** N/A")

        with col2:
            st.subheader("Track Record vs Guidance")
            track = management.get("guidance_track_record", {})
            st.write(f"**Consistency:** {track.get('consistency_rating', 'N/A')}")
            st.write(f"**Beats/Misses/In-Line:** "
                     f"{track.get('beats', 0)}/{track.get('misses', 0)}/{track.get('in_line', 0)}")
            avg_s = track.get("avg_surprise_pct")
            st.write(f"**Avg Surprise:** {avg_s:.1f}%" if avg_s else "**Avg Surprise:** N/A")

        st.subheader("Incentive Alignment")
        incentive = management.get("incentive_alignment", {})
        st.write(f"**Skin in the Game:** {incentive.get('skin_in_game', 'Unknown')}")
        st.write(f"**Alignment Score:** {incentive.get('alignment_score', 'N/A')}/5")
        for flag in incentive.get("compensation_flags", []):
            st.warning(flag)

        st.subheader("Succession Planning")
        succession = management.get("succession_assessment", {})
        st.write(f"**Bench Depth:** {succession.get('depth_assessment', 'Unknown')}")
        st.write(f"**Key Person Risk:** {succession.get('key_person_risk', 'Unknown')}")

    # ---- TAB 3: Industry & Macro ----
    with tabs[2]:
        st.header("Industry & Macro Context")

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Market Position")
            mkt_pos = industry.get("market_position", {})
            st.write(f"**Tier:** {mkt_pos.get('market_cap_tier', 'N/A')}")
            st.write(f"**Position:** {mkt_pos.get('inferred_position', 'N/A')}")

            st.subheader("Growth Profile")
            growth = industry.get("growth_comparison", {})
            st.write(f"**Revenue Growth:** {fmt_percent(growth.get('company_revenue_growth'))}")
            st.write(f"**Earnings Growth:** {fmt_percent(growth.get('company_earnings_growth'))}")
            st.write(f"**Assessment:** {growth.get('assessment', 'N/A')}")

        with col2:
            st.subheader("Analyst Consensus")
            consensus = industry.get("analyst_consensus", {})
            rec = str(consensus.get("recommendation", "N/A")).upper()
            st.write(f"**Recommendation:** {rec}")
            st.write(f"**# Analysts:** {consensus.get('analyst_count', 'N/A')}")
            st.write(f"**Target Mean:** {fmt_currency(consensus.get('target_mean'), decimals=0)}")
            st.write(f"**Target Range:** {fmt_currency(consensus.get('target_low'), decimals=0)} - "
                     f"{fmt_currency(consensus.get('target_high'), decimals=0)}")
            st.write(f"**Upside:** {fmt_percent(consensus.get('upside_pct'))}")

        st.subheader("Porter's Five Forces Analysis")
        porters = industry.get("porters_five_forces", {})
        force_names = {
            "threat_of_new_entrants": "Threat of New Entrants",
            "bargaining_power_suppliers": "Supplier Bargaining Power",
            "bargaining_power_buyers": "Buyer Bargaining Power",
            "threat_of_substitutes": "Threat of Substitutes",
            "competitive_rivalry": "Competitive Rivalry",
        }
        porter_rows = []
        for key, label in force_names.items():
            force = porters.get(key, {})
            porter_rows.append({
                "Force": label,
                "Score (1-5)": force.get("score", "N/A"),
                "Rationale": force.get("rationale", ""),
            })
        overall = porters.get("overall_competitive_intensity", {})
        porter_rows.append({
            "Force": "OVERALL",
            "Score (1-5)": overall.get("score", "N/A"),
            "Rationale": overall.get("assessment", ""),
        })
        st.dataframe(pd.DataFrame(porter_rows), use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Regulatory Environment")
            reg = industry.get("regulatory_environment", {})
            st.write(f"**Risk Level:** {reg.get('risk_level', 'N/A')}")
            for factor in reg.get("key_factors", []):
                st.write(f"- {factor}")

        with col2:
            st.subheader("Macro Sensitivities")
            macro = industry.get("macro_sensitivities", {})
            st.write(f"**Beta:** {macro.get('beta', 'N/A')}")
            st.write(f"**Sensitivity:** {macro.get('market_sensitivity', 'N/A')}")
            factors = macro.get("factors", [])
            if factors:
                df_factors = pd.DataFrame(factors)
                st.dataframe(df_factors, use_container_width=True)

    # ---- TAB 4: Competitive Positioning ----
    with tabs[3]:
        st.header("Competitive Positioning")

        moats = competitive.get("moats", {})
        st.subheader(f"Economic Moat: {moats.get('moat_strength', 'N/A')} (Score: {moats.get('moat_score', 0)})")
        for moat in moats.get("identified_moats", []):
            st.write(f"**{moat.get('type', '')}** ({moat.get('strength', '')}): {moat.get('evidence', '')}")

        st.subheader("Peer Benchmarking")
        bench = competitive.get("peer_benchmarking", {})
        st.write(bench.get("summary", ""))
        peer_table = bench.get("table", [])
        if peer_table:
            df_peers = pd.DataFrame(peer_table)
            st.dataframe(df_peers, use_container_width=True)

            # Peer scatter plot
            if len(df_peers) > 1:
                numeric_cols = df_peers.select_dtypes(include="number").columns.tolist()
                if len(numeric_cols) >= 2:
                    st.plotly_chart(
                        peer_scatter(df_peers, numeric_cols[0], numeric_cols[1],
                                    title="Peer Comparison"),
                        use_container_width=True,
                    )

        st.subheader("Market Share Analysis")
        ms = competitive.get("market_share_analysis", {})
        st.write(f"**Trend:** {ms.get('trend', 'N/A')}")
        st.write(f"**Assessment:** {ms.get('growth_assessment', 'N/A')}")

        st.subheader("SWOT Analysis")
        swot = competitive.get("swot", {})
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Strengths**")
            for s in swot.get("strengths", []):
                st.write(f"+ {s}")
            st.markdown("**Opportunities**")
            for o in swot.get("opportunities", []):
                st.write(f"+ {o}")
        with col2:
            st.markdown("**Weaknesses**")
            for w in swot.get("weaknesses", []):
                st.write(f"- {w}")
            st.markdown("**Threats**")
            for t in swot.get("threats", []):
                st.write(f"- {t}")

        cross = swot.get("porter_cross_reference", [])
        if cross:
            st.subheader("SWOT x Porter's Cross-Reference")
            for c in cross:
                st.info(c)

    # ---- TAB 5: Operating Model ----
    with tabs[4]:
        st.header("Operating Model Deep Dive")

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Revenue Drivers")
            rev_d = operating.get("revenue_drivers", {})
            st.write(f"**Latest Revenue:** {fmt_currency(rev_d.get('total_revenue_latest'))}")
            st.write(f"**Growth Rate:** {fmt_percent(rev_d.get('revenue_growth_rate'))}")
            st.write(f"**Stability:** {rev_d.get('growth_stability', 'N/A')}")

        with col2:
            st.subheader("Cost Structure")
            cost = operating.get("cost_structure", {})
            st.write(f"**Operating Leverage:** {cost.get('operating_leverage', 'N/A')}")
            st.write(f"**Cost Trend:** {cost.get('cost_trend', 'N/A')}")

        cbd = cost.get("cost_breakdown", [])
        if cbd:
            st.subheader("Cost Breakdown")
            df_cost = pd.DataFrame(cbd)
            st.dataframe(df_cost, use_container_width=True)

        st.subheader("Unit Economics")
        ue = operating.get("unit_economics", {})
        st.write(f"**Employees:** {fmt_number(ue.get('employees'), decimals=0)}")
        st.write(f"**Revenue/Employee:** {fmt_currency(ue.get('revenue_per_employee'))}")
        for m in ue.get("efficiency_metrics", []):
            st.write(f"- **{m['metric']}:** {m.get('assessment', '')}")

        st.subheader("Key KPIs")
        kpis = operating.get("key_kpis", [])
        if kpis:
            df_kpis = pd.DataFrame(kpis)
            st.dataframe(df_kpis, use_container_width=True)

    # ---- TAB 6: Historical Financials ----
    with tabs[5]:
        st.header("Historical Financial Analysis")

        # Charts
        if financial_history.get("revenue"):
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(
                    revenue_profit_chart(financial_history),
                    use_container_width=True,
                )
            with col2:
                st.plotly_chart(
                    margin_chart(financial_history),
                    use_container_width=True,
                )

            col3, col4 = st.columns(2)
            with col3:
                st.plotly_chart(
                    return_metrics_chart(financial_history),
                    use_container_width=True,
                )
            with col4:
                st.plotly_chart(
                    leverage_chart(financial_history),
                    use_container_width=True,
                )

        # P&L table
        pnl = financials_analysis.get("income_statement_summary", {})
        years = pnl.get("years", [])
        if years:
            st.subheader("Income Statement Summary")
            pnl_data = {
                "Revenue": [fmt_currency(v) for v in pnl.get("revenue", [])],
                "Gross Profit": [fmt_currency(v) for v in pnl.get("gross_profit", [])],
                "Operating Income": [fmt_currency(v) for v in pnl.get("operating_income", [])],
                "Net Income": [fmt_currency(v) for v in pnl.get("net_income", [])],
                "EPS": [f"${v:.2f}" if v else "N/A" for v in pnl.get("eps", [])],
                "Gross Margin": [fmt_percent(v) for v in pnl.get("gross_margin", [])],
                "Op Margin": [fmt_percent(v) for v in pnl.get("operating_margin", [])],
            }
            df_pnl = pd.DataFrame(pnl_data, index=years)
            st.dataframe(df_pnl, use_container_width=True)
            st.write(f"**Revenue CAGR:** {fmt_percent(pnl.get('revenue_cagr'))}")

        # Quality of earnings
        qoe = financials_analysis.get("quality_of_earnings", {})
        st.subheader(f"Quality of Earnings: {qoe.get('assessment', 'N/A')} ({qoe.get('score', 'N/A')}/5)")
        for factor in qoe.get("factors", []):
            st.write(f"- {factor}")

        # Leverage
        lev = financials_analysis.get("leverage_liquidity", {})
        st.subheader("Leverage & Liquidity")
        cl = lev.get("current_leverage", {})
        st.write(f"**D/E:** {fmt_ratio(cl.get('debt_to_equity'))} | "
                 f"**ND/EBITDA:** {fmt_ratio(cl.get('net_debt_to_ebitda'))} | "
                 f"**Current Ratio:** {fmt_ratio(cl.get('current_ratio'))}")
        st.write(f"**Trend:** {lev.get('leverage_trend', 'N/A')} | "
                 f"**Liquidity:** {lev.get('liquidity_assessment', 'N/A')}")
        for flag in lev.get("flags", []):
            st.warning(flag)

        # Returns
        returns = financials_analysis.get("return_metrics", {})
        st.subheader("Return Metrics")
        st.write(returns.get("assessment", "N/A"))

    # ---- TAB 7: Forecasts ----
    with tabs[6]:
        st.header("Forecasts & Scenario Building")

        current_price = forecasts.get("current_price", 0)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Current Price", f"${current_price:,.2f}" if current_price else "N/A")
        with col2:
            wt = forecasts.get("weighted_target", 0)
            st.metric("Weighted Target", f"${wt:,.0f}" if wt else "N/A")
        with col3:
            st.metric("Implied Upside", fmt_percent(forecasts.get("weighted_upside")))

        # Scenario chart
        scenarios = forecasts.get("scenarios", {})
        if scenarios:
            st.plotly_chart(
                scenario_waterfall(scenarios),
                use_container_width=True,
            )

        # Scenario details
        for label, sc in scenarios.items():
            prob = forecasts.get("scenario_probabilities", {}).get(label.lower(), 0)
            with st.expander(f"{label} Case (p={fmt_percent(prob)}) - Target: ${sc.get('target_price', 0):,.0f}"):
                assumptions = sc.get("assumptions", {})
                st.write(f"**Revenue Growth:** {fmt_percent(assumptions.get('revenue_growth'))}")
                st.write(f"**PE Multiple:** {fmt_ratio(assumptions.get('pe_multiple'))}")
                st.write(f"**DCF Value:** ${sc.get('dcf_value', 0):,.0f}")
                st.write(f"**Implied Return:** {fmt_percent(sc.get('upside_pct'))}")

                proj = sc.get("projections", {})
                proj_years = proj.get("years", [])
                if proj_years:
                    proj_data = {
                        "Revenue": [fmt_currency(v) for v in proj.get("revenue", [])],
                        "EPS": [f"${v:.2f}" if v else "N/A" for v in proj.get("eps", [])],
                        "FCF": [fmt_currency(v) for v in proj.get("fcf", [])],
                    }
                    st.dataframe(pd.DataFrame(proj_data, index=proj_years), use_container_width=True)

        # Relative value
        rv = forecasts.get("relative_value", {})
        st.subheader("Relative Value")
        st.write(f"**Forward PE:** {fmt_ratio(rv.get('forward_pe'))} | "
                 f"**Trailing PE:** {fmt_ratio(rv.get('trailing_pe'))} | "
                 f"**PEG:** {fmt_ratio(rv.get('peg_ratio'))}")
        st.write(rv.get("assessment", ""))

        # Analyst comparison
        at = forecasts.get("analyst_targets", {})
        st.subheader("vs Analyst Targets")
        st.write(f"**Mean:** {fmt_currency(at.get('mean'), decimals=0)} | "
                 f"**High:** {fmt_currency(at.get('high'), decimals=0)} | "
                 f"**Low:** {fmt_currency(at.get('low'), decimals=0)}")

    # ---- TAB 8: Catalysts ----
    with tabs[7]:
        st.header("Catalysts & Event Calendar")
        st.write(catalysts.get("catalyst_summary", ""))

        st.subheader("Company-Specific Events")
        events = catalysts.get("quantifiable_events", [])
        if events:
            df_events = pd.DataFrame(events)
            st.dataframe(df_events, use_container_width=True)

        st.subheader("Key Macro Event Calendar")
        macro_events = catalysts.get("macro_dates", [])
        if macro_events:
            df_macro = pd.DataFrame(macro_events)
            st.dataframe(df_macro, use_container_width=True)

        st.subheader("Hard Milestones")
        milestones = catalysts.get("hard_milestones", [])
        if milestones:
            df_miles = pd.DataFrame(milestones)
            st.dataframe(df_miles, use_container_width=True)

else:
    # Landing page when no report is generated yet
    st.info("Enter a stock ticker in the sidebar and click 'Generate Report' to begin analysis.")

    st.subheader("Report Framework")
    col1, col2 = st.columns(2)
    with col1:
        sections_left = [
            "**1. Company Overview** - History, revenue mix, capital allocation, shareholders",
            "**2. Management Assessment** - Track record, incentives, succession planning",
            "**3. Industry & Macro** - TAM, Porter's Five Forces, regulatory, macro sensitivity",
            "**4. Competitive Positioning** - Moats, peer benchmarking, SWOT vs Porter's",
        ]
        for s in sections_left:
            st.write(s)
    with col2:
        sections_right = [
            "**5. Operating Model** - Revenue drivers, cost structure, unit economics, KPIs",
            "**6. Historical Financials** - 5yr P&L, balance sheet, cash flow, returns",
            "**7. Forecasts & Scenarios** - Bull/base/bear, DCF, relative value",
            "**8. Catalysts** - Earnings, macro events, industry milestones",
        ]
        for s in sections_right:
            st.write(s)

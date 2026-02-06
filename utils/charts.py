"""Chart generation utilities using Plotly."""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from config.settings import COLORS


def price_chart(hist: pd.DataFrame, ticker: str) -> go.Figure:
    """Create a stock price chart with volume overlay."""
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=hist.index, open=hist["Open"], high=hist["High"],
        low=hist["Low"], close=hist["Close"], name="Price",
    ))
    fig.add_trace(go.Bar(
        x=hist.index, y=hist["Volume"], name="Volume",
        marker_color="rgba(31,119,180,0.3)", yaxis="y2",
    ))
    fig.update_layout(
        title=f"{ticker} - Price History",
        yaxis=dict(title="Price ($)", side="left"),
        yaxis2=dict(title="Volume", side="right", overlaying="y", showgrid=False),
        xaxis_rangeslider_visible=False, height=450,
        margin=dict(l=60, r=60, t=50, b=40),
    )
    return fig


def revenue_profit_chart(financials: dict) -> go.Figure:
    """Create revenue and net income bar chart."""
    years = list(financials.get("years", []))
    revenue = financials.get("revenue", [])
    net_income = financials.get("net_income", [])

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=years, y=revenue, name="Revenue",
        marker_color=COLORS["primary"],
    ))
    fig.add_trace(go.Bar(
        x=years, y=net_income, name="Net Income",
        marker_color=COLORS["secondary"],
    ))
    fig.update_layout(
        title="Revenue & Net Income", barmode="group",
        yaxis_title="USD", height=400,
        margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig


def margin_chart(financials: dict) -> go.Figure:
    """Create margin trend lines."""
    years = list(financials.get("years", []))
    fig = go.Figure()
    for key, label, color in [
        ("gross_margin", "Gross Margin", COLORS["primary"]),
        ("operating_margin", "Operating Margin", COLORS["secondary"]),
        ("net_margin", "Net Margin", COLORS["positive"]),
    ]:
        values = financials.get(key, [])
        if values:
            fig.add_trace(go.Scatter(
                x=years, y=[v * 100 if v else None for v in values],
                name=label, mode="lines+markers", line=dict(color=color),
            ))
    fig.update_layout(
        title="Margin Trends (%)", yaxis_title="Margin %",
        height=350, margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig


def return_metrics_chart(financials: dict) -> go.Figure:
    """Create return metrics chart (ROE, ROA, ROIC)."""
    years = list(financials.get("years", []))
    fig = go.Figure()
    for key, label, color in [
        ("roe", "ROE", COLORS["primary"]),
        ("roa", "ROA", COLORS["secondary"]),
        ("roic", "ROIC", COLORS["positive"]),
    ]:
        values = financials.get(key, [])
        if values:
            fig.add_trace(go.Scatter(
                x=years, y=[v * 100 if v else None for v in values],
                name=label, mode="lines+markers", line=dict(color=color),
            ))
    fig.update_layout(
        title="Return Metrics (%)", yaxis_title="%",
        height=350, margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig


def leverage_chart(financials: dict) -> go.Figure:
    """Create leverage ratio chart."""
    years = list(financials.get("years", []))
    fig = go.Figure()
    for key, label, color in [
        ("debt_to_equity", "Debt/Equity", COLORS["primary"]),
        ("net_debt_to_ebitda", "Net Debt/EBITDA", COLORS["secondary"]),
        ("current_ratio", "Current Ratio", COLORS["positive"]),
    ]:
        values = financials.get(key, [])
        if values:
            fig.add_trace(go.Scatter(
                x=years, y=values,
                name=label, mode="lines+markers", line=dict(color=color),
            ))
    fig.update_layout(
        title="Leverage & Liquidity Ratios", yaxis_title="Ratio",
        height=350, margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig


def scenario_waterfall(scenarios: dict) -> go.Figure:
    """Create scenario valuation waterfall chart."""
    names = list(scenarios.keys())
    values = [scenarios[k].get("target_price", 0) for k in names]
    colors = [COLORS.get(k.lower(), COLORS["neutral"]) for k in names]

    fig = go.Figure(go.Bar(
        x=names, y=values, marker_color=colors,
        text=[f"${v:,.0f}" for v in values], textposition="auto",
    ))
    fig.update_layout(
        title="Scenario Target Prices", yaxis_title="Price ($)",
        height=350, margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig


def peer_scatter(peer_data: pd.DataFrame, x_col: str, y_col: str,
                 size_col: str = None, title: str = "") -> go.Figure:
    """Create peer comparison scatter plot."""
    fig = px.scatter(
        peer_data, x=x_col, y=y_col,
        size=size_col if size_col and size_col in peer_data.columns else None,
        text="Ticker" if "Ticker" in peer_data.columns else None,
        color_discrete_sequence=[COLORS["primary"]],
    )
    fig.update_traces(textposition="top center")
    fig.update_layout(
        title=title or f"{y_col} vs {x_col}",
        height=400, margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig


def capital_allocation_chart(capex: list, dividends: list,
                              buybacks: list, years: list) -> go.Figure:
    """Stacked bar chart for capital allocation."""
    fig = go.Figure()
    fig.add_trace(go.Bar(x=years, y=capex, name="CapEx",
                         marker_color=COLORS["primary"]))
    fig.add_trace(go.Bar(x=years, y=dividends, name="Dividends",
                         marker_color=COLORS["secondary"]))
    fig.add_trace(go.Bar(x=years, y=buybacks, name="Buybacks",
                         marker_color=COLORS["positive"]))
    fig.update_layout(
        title="Capital Allocation History", barmode="stack",
        yaxis_title="USD", height=400,
        margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig


def fcf_bridge_chart(labels: list, values: list, title: str = "FCF Bridge") -> go.Figure:
    """Create waterfall/bridge chart for FCF decomposition."""
    colors = []
    for i, v in enumerate(values):
        if i == 0 or i == len(values) - 1:
            colors.append(COLORS["primary"])
        elif v >= 0:
            colors.append(COLORS["positive"])
        else:
            colors.append(COLORS["negative"])

    measure = ["absolute"] + ["relative"] * (len(values) - 2) + ["total"]
    fig = go.Figure(go.Waterfall(
        x=labels, y=values, measure=measure,
        connector=dict(line=dict(color="rgba(0,0,0,0)")),
        decreasing=dict(marker=dict(color=COLORS["negative"])),
        increasing=dict(marker=dict(color=COLORS["positive"])),
        totals=dict(marker=dict(color=COLORS["primary"])),
    ))
    fig.update_layout(
        title=title, yaxis_title="USD", height=400,
        margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig

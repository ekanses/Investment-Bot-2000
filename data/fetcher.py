"""Data fetching layer using yfinance for all stock/financial data."""

import yfinance as yf
import pandas as pd
import numpy as np
from typing import Optional
from utils.formatting import safe_div


class StockDataFetcher:
    """Fetches and organizes all data for a given ticker."""

    def __init__(self, ticker: str):
        self.ticker = ticker.upper()
        self.yf_ticker = yf.Ticker(self.ticker)
        self._info = None
        self._income_stmt = None
        self._balance_sheet = None
        self._cashflow = None
        self._hist = None

    @property
    def info(self) -> dict:
        if self._info is None:
            self._info = self.yf_ticker.info or {}
        return self._info

    @property
    def income_stmt(self) -> pd.DataFrame:
        if self._income_stmt is None:
            self._income_stmt = self.yf_ticker.income_stmt
        return self._income_stmt

    @property
    def balance_sheet(self) -> pd.DataFrame:
        if self._balance_sheet is None:
            self._balance_sheet = self.yf_ticker.balance_sheet
        return self._balance_sheet

    @property
    def cashflow(self) -> pd.DataFrame:
        if self._cashflow is None:
            self._cashflow = self.yf_ticker.cashflow
        return self._cashflow

    @property
    def hist(self) -> pd.DataFrame:
        if self._hist is None:
            self._hist = self.yf_ticker.history(period="5y")
        return self._hist

    def get_company_overview(self) -> dict:
        """Section 1: Company Overview data."""
        info = self.info
        return {
            "name": info.get("longName", self.ticker),
            "ticker": self.ticker,
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "description": info.get("longBusinessSummary", "No description available."),
            "website": info.get("website", "N/A"),
            "employees": info.get("fullTimeEmployees"),
            "country": info.get("country", "N/A"),
            "city": info.get("city", "N/A"),
            "market_cap": info.get("marketCap"),
            "enterprise_value": info.get("enterpriseValue"),
            "currency": info.get("currency", "USD"),
            "exchange": info.get("exchange", "N/A"),
            "revenue_mix": self._get_revenue_mix(),
            "capital_allocation": self._get_capital_allocation(),
            "shareholder_structure": self._get_shareholder_structure(),
        }

    def _get_revenue_mix(self) -> dict:
        """Extract revenue mix from available segment data."""
        result = {"total_revenue": None, "segments": []}
        try:
            is_df = self.income_stmt
            if not is_df.empty:
                latest = is_df.iloc[:, 0]
                total_rev = latest.get("Total Revenue")
                result["total_revenue"] = total_rev
                gross = latest.get("Gross Profit")
                cost = latest.get("Cost Of Revenue")
                if total_rev and gross:
                    result["gross_margin"] = safe_div(gross, total_rev)
                if total_rev and cost:
                    result["cost_ratio"] = safe_div(cost, total_rev)
        except Exception:
            pass
        return result

    def _get_capital_allocation(self) -> dict:
        """Extract capital allocation data over time."""
        result = {"years": [], "capex": [], "dividends": [], "buybacks": []}
        try:
            cf = self.cashflow
            if cf.empty:
                return result
            for col in cf.columns:
                year = col.year if hasattr(col, "year") else str(col)[:4]
                result["years"].append(str(year))
                capex = cf.at["Capital Expenditure", col] if "Capital Expenditure" in cf.index else 0
                result["capex"].append(abs(float(capex)) if capex and not pd.isna(capex) else 0)
                # Dividends from cashflow
                div_key = None
                for k in ["Common Stock Dividend Paid", "Payment Of Dividends",
                           "Cash Dividends Paid"]:
                    if k in cf.index:
                        div_key = k
                        break
                div_val = cf.at[div_key, col] if div_key else 0
                result["dividends"].append(abs(float(div_val)) if div_val and not pd.isna(div_val) else 0)
                # Buybacks
                bb_key = None
                for k in ["Repurchase Of Capital Stock", "Common Stock Payments",
                           "Purchase Of Stock"]:
                    if k in cf.index:
                        bb_key = k
                        break
                bb_val = cf.at[bb_key, col] if bb_key else 0
                result["buybacks"].append(abs(float(bb_val)) if bb_val and not pd.isna(bb_val) else 0)
        except Exception:
            pass
        return result

    def _get_shareholder_structure(self) -> dict:
        """Get institutional and insider ownership data."""
        info = self.info
        result = {
            "insider_pct": info.get("heldPercentInsiders"),
            "institutional_pct": info.get("heldPercentInstitutions"),
            "float_shares": info.get("floatShares"),
            "shares_outstanding": info.get("sharesOutstanding"),
            "top_holders": [],
        }
        try:
            holders = self.yf_ticker.institutional_holders
            if holders is not None and not holders.empty:
                for _, row in holders.head(10).iterrows():
                    result["top_holders"].append({
                        "holder": row.get("Holder", "Unknown"),
                        "shares": row.get("Shares", 0),
                        "pct": row.get("pctHeld", row.get("% Out", 0)),
                    })
        except Exception:
            pass
        return result

    def get_management_data(self) -> dict:
        """Section 2: Management Assessment data."""
        info = self.info
        result = {
            "officers": [],
            "insider_pct": info.get("heldPercentInsiders"),
            "governance_score": info.get("overallRisk"),
            "audit_risk": info.get("auditRisk"),
            "board_risk": info.get("boardRisk"),
            "compensation_risk": info.get("compensationRisk"),
            "shareholder_rights_risk": info.get("shareHolderRightsRisk"),
            "guidance_history": self._get_guidance_history(),
        }
        try:
            officers = info.get("companyOfficers", [])
            for o in officers[:10]:
                result["officers"].append({
                    "name": o.get("name", "N/A"),
                    "title": o.get("title", "N/A"),
                    "age": o.get("age"),
                    "total_pay": o.get("totalPay"),
                    "exercised_value": o.get("exercisedValue"),
                    "unexercised_value": o.get("unexercisedValue"),
                })
        except Exception:
            pass
        return result

    def _get_guidance_history(self) -> dict:
        """Compare analyst estimates vs actual results."""
        result = {"earnings_history": []}
        try:
            earnings = self.yf_ticker.earnings_history
            if earnings is not None and not earnings.empty:
                for _, row in earnings.iterrows():
                    result["earnings_history"].append({
                        "date": str(row.get("Earnings Date", "")),
                        "estimate": row.get("EPS Estimate"),
                        "actual": row.get("Reported EPS"),
                        "surprise": row.get("Surprise(%)"),
                    })
        except Exception:
            pass
        return result

    def get_industry_data(self) -> dict:
        """Section 3: Industry & Macro Context data."""
        info = self.info
        return {
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "beta": info.get("beta"),
            "market_cap": info.get("marketCap"),
            "forward_pe": info.get("forwardPE"),
            "trailing_pe": info.get("trailingPE"),
            "peg_ratio": info.get("pegRatio"),
            "revenue_growth": info.get("revenueGrowth"),
            "earnings_growth": info.get("earningsGrowth"),
            "recommendation": info.get("recommendationKey"),
            "analyst_count": info.get("numberOfAnalystOpinions"),
            "target_mean": info.get("targetMeanPrice"),
            "target_high": info.get("targetHighPrice"),
            "target_low": info.get("targetLowPrice"),
            "current_price": info.get("currentPrice", info.get("regularMarketPrice")),
        }

    def get_peer_data(self) -> list:
        """Get data for peer comparison."""
        peers = []
        try:
            # Use yfinance's recommendations or sector peers
            recs = self.info.get("recommendedSymbols", [])
            peer_tickers = [r.get("symbol") for r in recs if r.get("symbol")][:6]

            if not peer_tickers:
                # Fallback: no peers available
                return peers

            for pt in peer_tickers:
                try:
                    p = yf.Ticker(pt)
                    pi = p.info or {}
                    peers.append({
                        "Ticker": pt,
                        "Name": pi.get("shortName", pt),
                        "Market Cap": pi.get("marketCap"),
                        "Revenue Growth": pi.get("revenueGrowth"),
                        "Gross Margin": pi.get("grossMargins"),
                        "Operating Margin": pi.get("operatingMargins"),
                        "Net Margin": pi.get("profitMargins"),
                        "ROE": pi.get("returnOnEquity"),
                        "Debt/Equity": pi.get("debtToEquity"),
                        "Forward PE": pi.get("forwardPE"),
                        "PEG": pi.get("pegRatio"),
                        "Price": pi.get("currentPrice",
                                        pi.get("regularMarketPrice")),
                    })
                except Exception:
                    continue
        except Exception:
            pass
        return peers

    def get_financial_history(self) -> dict:
        """Section 6: Historical Financial Analysis data."""
        result = {
            "years": [], "revenue": [], "gross_profit": [], "operating_income": [],
            "net_income": [], "ebitda": [], "eps": [],
            "gross_margin": [], "operating_margin": [], "net_margin": [],
            "roe": [], "roa": [], "roic": [],
            "total_assets": [], "total_debt": [], "total_equity": [],
            "cash": [], "current_ratio": [],
            "debt_to_equity": [], "net_debt_to_ebitda": [],
            "ocf": [], "fcf": [], "capex": [],
        }
        try:
            is_df = self.income_stmt
            bs_df = self.balance_sheet
            cf_df = self.cashflow

            if is_df.empty:
                return result

            cols = list(is_df.columns)
            for col in cols:
                year = col.year if hasattr(col, "year") else str(col)[:4]
                result["years"].append(str(year))

                # Income statement items
                rev = self._safe_get(is_df, "Total Revenue", col)
                gp = self._safe_get(is_df, "Gross Profit", col)
                oi = self._safe_get(is_df, "Operating Income", col)
                ni = self._safe_get(is_df, "Net Income", col)
                ebitda = self._safe_get(is_df, "EBITDA", col)
                basic_eps = self._safe_get(is_df, "Basic EPS", col)
                diluted_eps = self._safe_get(is_df, "Diluted EPS", col)

                result["revenue"].append(rev)
                result["gross_profit"].append(gp)
                result["operating_income"].append(oi)
                result["net_income"].append(ni)
                result["ebitda"].append(ebitda)
                result["eps"].append(diluted_eps or basic_eps)

                # Margins
                result["gross_margin"].append(safe_div(gp, rev))
                result["operating_margin"].append(safe_div(oi, rev))
                result["net_margin"].append(safe_div(ni, rev))

                # Balance sheet
                if not bs_df.empty and col in bs_df.columns:
                    ta = self._safe_get(bs_df, "Total Assets", col)
                    td = self._safe_get(bs_df, "Total Debt", col)
                    te = self._safe_get(bs_df, "Total Equity Gross Minority Interest", col)
                    if te is None:
                        te = self._safe_get(bs_df, "Stockholders Equity", col)
                    cash_val = self._safe_get(bs_df, "Cash And Cash Equivalents", col)
                    ca = self._safe_get(bs_df, "Current Assets", col)
                    cl = self._safe_get(bs_df, "Current Liabilities", col)

                    result["total_assets"].append(ta)
                    result["total_debt"].append(td)
                    result["total_equity"].append(te)
                    result["cash"].append(cash_val)
                    result["current_ratio"].append(safe_div(ca, cl))
                    result["debt_to_equity"].append(
                        safe_div(td, te) if td and te else None)

                    net_debt = (td or 0) - (cash_val or 0)
                    result["net_debt_to_ebitda"].append(
                        safe_div(net_debt, ebitda) if ebitda else None)

                    # Return metrics
                    result["roe"].append(safe_div(ni, te))
                    result["roa"].append(safe_div(ni, ta))
                    # ROIC = NOPAT / Invested Capital
                    tax_rate = 0.25  # estimate
                    nopat = oi * (1 - tax_rate) if oi else None
                    invested_capital = ((te or 0) + (td or 0) - (cash_val or 0))
                    result["roic"].append(
                        safe_div(nopat, invested_capital) if invested_capital > 0 else None)
                else:
                    for k in ["total_assets", "total_debt", "total_equity", "cash",
                              "current_ratio", "debt_to_equity", "net_debt_to_ebitda",
                              "roe", "roa", "roic"]:
                        result[k].append(None)

                # Cash flow
                if not cf_df.empty and col in cf_df.columns:
                    ocf = self._safe_get(cf_df, "Operating Cash Flow", col)
                    capex_val = self._safe_get(cf_df, "Capital Expenditure", col)
                    result["ocf"].append(ocf)
                    result["capex"].append(abs(capex_val) if capex_val else None)
                    fcf_val = (ocf or 0) + (capex_val or 0)  # capex is negative
                    result["fcf"].append(fcf_val)
                else:
                    result["ocf"].append(None)
                    result["capex"].append(None)
                    result["fcf"].append(None)

        except Exception:
            pass
        return result

    def get_operating_kpis(self) -> dict:
        """Section 5: Operating Model data."""
        info = self.info
        financials = self.get_financial_history()
        return {
            "revenue_per_employee": safe_div(
                info.get("totalRevenue"), info.get("fullTimeEmployees")),
            "employees": info.get("fullTimeEmployees"),
            "gross_margins": info.get("grossMargins"),
            "operating_margins": info.get("operatingMargins"),
            "profit_margins": info.get("profitMargins"),
            "revenue_growth": info.get("revenueGrowth"),
            "earnings_growth": info.get("earningsGrowth"),
            "quarterly_revenue_growth": info.get("quarterlyRevenueGrowth"),
            "quarterly_earnings_growth": info.get("quarterlyEarningsGrowth"),
            "financials": financials,
        }

    def get_forecast_inputs(self) -> dict:
        """Section 7: Data for building forecasts."""
        info = self.info
        financials = self.get_financial_history()
        current_price = info.get("currentPrice", info.get("regularMarketPrice", 0))
        shares = info.get("sharesOutstanding", 1)

        # Latest values for projection base
        latest_rev = financials["revenue"][0] if financials["revenue"] else 0
        latest_ni = financials["net_income"][0] if financials["net_income"] else 0
        latest_fcf = financials["fcf"][0] if financials["fcf"] else 0
        latest_eps = financials["eps"][0] if financials["eps"] else 0

        # Historical growth rates
        rev_growth = info.get("revenueGrowth", 0.05) or 0.05
        earn_growth = info.get("earningsGrowth", 0.05) or 0.05

        return {
            "current_price": current_price,
            "shares_outstanding": shares,
            "market_cap": info.get("marketCap", 0),
            "enterprise_value": info.get("enterpriseValue", 0),
            "latest_revenue": latest_rev,
            "latest_net_income": latest_ni,
            "latest_fcf": latest_fcf,
            "latest_eps": latest_eps,
            "revenue_growth": rev_growth,
            "earnings_growth": earn_growth,
            "forward_pe": info.get("forwardPE"),
            "trailing_pe": info.get("trailingPE"),
            "peg_ratio": info.get("pegRatio"),
            "target_mean": info.get("targetMeanPrice"),
            "target_high": info.get("targetHighPrice"),
            "target_low": info.get("targetLowPrice"),
            "beta": info.get("beta", 1.0),
            "dividend_yield": info.get("dividendYield", 0),
            "financials": financials,
        }

    def get_catalyst_data(self) -> dict:
        """Section 8: Catalysts data."""
        result = {
            "earnings_dates": [],
            "dividend_dates": [],
            "ex_dividend_date": self.info.get("exDividendDate"),
            "recommendation": self.info.get("recommendationKey"),
            "analyst_count": self.info.get("numberOfAnalystOpinions"),
        }
        try:
            cal = self.yf_ticker.calendar
            if cal is not None:
                if isinstance(cal, dict):
                    result["earnings_dates"] = [str(d) for d in cal.get("Earnings Date", [])]
                    if cal.get("Dividend Date"):
                        result["dividend_dates"].append(str(cal["Dividend Date"]))
                    if cal.get("Ex-Dividend Date"):
                        result["ex_dividend_date"] = str(cal["Ex-Dividend Date"])
                elif isinstance(cal, pd.DataFrame) and not cal.empty:
                    result["calendar_data"] = cal.to_dict()
        except Exception:
            pass
        return result

    @staticmethod
    def _safe_get(df: pd.DataFrame, key: str, col, default=None):
        """Safely get a value from a DataFrame."""
        try:
            if key in df.index:
                val = df.at[key, col]
                if pd.notna(val):
                    return float(val)
        except Exception:
            pass
        return default

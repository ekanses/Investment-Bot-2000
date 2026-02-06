"""Application settings and constants."""

APP_TITLE = "Investment Bot 2000 - Stock Initiation Report"
APP_ICON = "📊"

# Analysis parameters
HISTORY_YEARS = 5
FORECAST_YEARS = 3
RISK_FREE_RATE = 0.043  # 10Y US Treasury approximate

# Scenario weights
SCENARIO_WEIGHTS = {
    "bull": 0.25,
    "base": 0.50,
    "bear": 0.25,
}

# Peer comparison defaults
MAX_PEERS = 6

# Porter's Five Forces rating scale
PORTER_SCALE = {
    1: "Very Low",
    2: "Low",
    3: "Moderate",
    4: "High",
    5: "Very High",
}

# SWOT categories
SWOT_CATEGORIES = ["Strengths", "Weaknesses", "Opportunities", "Threats"]

# Financial ratio thresholds for scoring
LEVERAGE_THRESHOLDS = {
    "low": 1.0,
    "moderate": 2.5,
    "high": 4.0,
}

# Color palette for charts
COLORS = {
    "primary": "#1f77b4",
    "secondary": "#ff7f0e",
    "positive": "#2ca02c",
    "negative": "#d62728",
    "neutral": "#7f7f7f",
    "bull": "#2ca02c",
    "base": "#1f77b4",
    "bear": "#d62728",
}

# PDF settings
PDF_MARGIN = 15
PDF_FONT_FAMILY = "Helvetica"
PDF_TITLE_SIZE = 18
PDF_HEADING_SIZE = 14
PDF_SUBHEADING_SIZE = 11
PDF_BODY_SIZE = 9

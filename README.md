# Investment Bot 2000

Stock Initiation Report Generator that produces comprehensive equity research reports following a professional 8-section framework.

## Features

- **Interactive Web UI** - Select any public stock ticker and generate a full analysis
- **Downloadable PDF Reports** - Professional-grade initiation reports
- **8-Section Analysis Framework:**
  1. Company Overview (revenue mix, capital allocation, shareholder structure)
  2. Management Assessment (track record, incentive alignment, succession planning)
  3. Industry & Macro Context (TAM, Porter's Five Forces, regulatory, macro sensitivities)
  4. Competitive Positioning (moats, peer benchmarking, SWOT vs Porter's cross-reference)
  5. Operating Model Deep Dive (revenue drivers, cost structure, unit economics, KPIs)
  6. Historical Financial Analysis (5yr P&L, balance sheet, cash flow, quality of earnings)
  7. Forecasts & Scenario Building (bull/base/bear, DCF, relative value)
  8. Catalysts (earnings calendar, macro events, industry milestones)

## Setup

### Prerequisites

- Python 3.9+
- pip

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd Investment-Bot-2000

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### Running the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Usage

1. Enter a stock ticker (e.g., AAPL, MSFT, GOOGL) in the sidebar
2. Click "Generate Report"
3. Browse the 8 analysis sections via tabs
4. Click "Download Full PDF Report" for the complete document

## Project Structure

```
Investment-Bot-2000/
├── app.py                        # Main Streamlit application
├── requirements.txt              # Python dependencies
├── config/
│   └── settings.py               # App configuration and constants
├── data/
│   └── fetcher.py                # Yahoo Finance data fetching layer
├── analysis/
│   ├── company_overview.py       # Section 1: Company Overview
│   ├── management.py             # Section 2: Management Assessment
│   ├── industry_macro.py         # Section 3: Industry & Macro Context
│   ├── competitive.py            # Section 4: Competitive Positioning
│   ├── operating_model.py        # Section 5: Operating Model
│   ├── financial_analysis.py     # Section 6: Historical Financials
│   ├── forecasts.py              # Section 7: Forecasts & Scenarios
│   └── catalysts.py              # Section 8: Catalysts
├── reports/
│   └── pdf_generator.py          # PDF report generation
└── utils/
    ├── formatting.py             # Number/date formatting utilities
    └── charts.py                 # Plotly chart generation
```

## Data Sources

- **Yahoo Finance** (via yfinance) - Stock prices, financial statements, company info, analyst estimates

## Disclaimer

This tool is for informational and educational purposes only. It does not constitute investment advice. All analysis is generated algorithmically from publicly available data. Always conduct your own due diligence before making investment decisions.

# NexusFinance AI Command Centre

Streamlit-first enterprise finance portfolio application with executive KPIs, forecasting, budget variance, explainable risk alerts, AP review, reconciliation, audit controls, and a grounded finance assistant.

## Run locally

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open `http://localhost:8501` if the browser does not open automatically.

## Test

```powershell
python -m pytest -v
```

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open `https://share.streamlit.io` and sign in with GitHub.
3. Click **Create app** and choose **Yup, I have an app**.
4. Select the repository and `main` branch.
5. Set the entrypoint to `streamlit_app.py`.
6. In Advanced settings, use Python 3.12.
7. Click **Deploy**.

No secrets are required for the synthetic demonstration version.

## Controls

- Synthetic data only.
- Deterministic calculations are separate from narrative generation.
- Risk alerts are investigation signals, not allegations.
- Payment release, journal posting, supplier changes, and sign-off require humans.

## AI Market Research Agent
Tracks Apple (AAPL), Alphabet (GOOGL), NVIDIA (NVDA), Amazon (AMZN), Microsoft (MSFT), Meta (META), Tesla (TSLA), and Samsung Electronics (005930.KS). It uses pandas and NumPy for indicators and forecasts, yfinance for educational/personal-use market data, a transparent five-factor signal, historical 20-trading-day directional evaluation, and SQLite signal journaling.

The app deliberately uses **Bullish research signal / Neutral / Bearish research signal**, not guaranteed Buy/Sell profit instructions. It does not connect to a broker or execute orders.

### Correct local command
From the folder containing `streamlit_app.py`:
```powershell
python -m streamlit run streamlit_app.py
```

## Accounting statements and reconciliation
- Responsive full-width KPI cards prevent value/label truncation.
- Uploadable general ledger produces trial balance, Schedule III-style management P&L, balance sheet, cash flow, changes in equity and notes register.
- Bank reconciliation accepts bank and cash-book CSV/XLSX, performs amount/date matching, creates a formal reconciliation statement and exports an exception register.
- Other reconciliation types are represented as controlled workflows pending organization-specific source schemas.

## One-file finance automation
Upload one raw general-ledger CSV/XLSX. The app detects columns and sheets, normalizes aliases, presents an editable account-mapping review, validates debit/credit equality, and creates a single downloadable Excel pack containing normalized ledger, trial balance, P&L, balance sheet, cash flow, changes in equity and CFO monthly data. The existing CFO, accounting, reconciliation and market features remain included.

## MarketSphere-style CFO Intelligence
The default homepage now mirrors the information architecture of the user's MarketSphere application: dark executive workspace, horizontal workspace selector, complete non-truncated KPI cards, enterprise outlook, action center, advanced KPI library, statements catalog, reconciliation center, data operations and governance. Existing one-file upload, statements, reconciliation, live market, AI market agent and CFO pages are preserved.

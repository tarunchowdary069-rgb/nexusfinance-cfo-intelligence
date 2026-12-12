from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "financial_kpis.csv"

@pd.api.extensions.register_dataframe_accessor("finance")
class FinanceAccessor:
    def __init__(self, pandas_obj): self._obj = pandas_obj
    def latest(self): return self._obj.iloc[-1]

def load_kpis() -> pd.DataFrame:
    df = pd.read_csv(DATA_FILE, parse_dates=["period"])
    required = {"period", "revenue", "expenses", "net_profit", "gross_margin", "cash_balance", "working_capital"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    return df.sort_values("period").reset_index(drop=True)

def budget_data() -> pd.DataFrame:
    return pd.DataFrame([
        ["Marketing", 1_100_000, 1_238_000, 138_000, "High"],
        ["Operations", 2_150_000, 2_076_000, -74_000, "Healthy"],
        ["Technology", 1_570_000, 1_621_000, 51_000, "Review"],
        ["People", 1_420_000, 1_398_000, -22_000, "Healthy"],
    ], columns=["Department", "Budget", "Actual", "Variance", "Status"])

def risk_data() -> pd.DataFrame:
    return pd.DataFrame([
        ["TXN-84921", "Northstar Supplies", 84_200, 91, "High", "Unusual amount and new bank details"],
        ["TXN-84908", "Kite Systems", 22_900, 67, "Review", "Near-duplicate invoice reference"],
        ["TXN-84877", "Atlas Office", 8_450, 24, "Low", "Within normal vendor pattern"],
    ], columns=["Transaction", "Counterparty", "Amount", "Risk score", "Status", "Reason"])

def ap_data() -> pd.DataFrame:
    return pd.DataFrame([
        ["INV-2026-1842", "Apex Manufacturing", 42_800, "Review", "Quantity mismatch"],
        ["INV-2026-1838", "Cloudline Tech", 18_200, "Matched", "Three-way match passed"],
        ["INV-2026-1824", "Northstar Supplies", 84_200, "Escalated", "Possible duplicate"],
    ], columns=["Invoice", "Supplier", "Amount", "Status", "Explanation"])

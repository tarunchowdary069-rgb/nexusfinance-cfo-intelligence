import numpy as np
import pandas as pd
from app.cfo_engine import sample_finance_data, kpis, forecast_frame, actions

KPI_CATALOG = {
    "Profitability": [
        ("Revenue", "Total income from operations"), ("Revenue growth", "Period-over-period revenue movement"),
        ("Gross profit", "Revenue less cost of goods sold"), ("Gross margin", "Gross profit divided by revenue"),
        ("EBITDA", "Operating profit before D&A"), ("EBITDA margin", "EBITDA divided by revenue"),
        ("Net profit", "Profit after operating costs and tax"), ("Net margin", "Net profit divided by revenue")],
    "Liquidity and working capital": [
        ("Cash balance", "Cash and bank resources"), ("Current ratio", "Current assets divided by current liabilities"),
        ("Quick ratio", "Liquid current assets divided by current liabilities"), ("DSO", "Average collection period"),
        ("DPO", "Average supplier payment period"), ("Inventory days", "Inventory holding period"),
        ("Cash conversion cycle", "DSO plus inventory days less DPO"), ("Working capital", "Current assets less current liabilities")],
    "Efficiency and returns": [
        ("Operating expense ratio", "Operating expenses divided by revenue"), ("Revenue per employee", "Revenue divided by headcount"),
        ("ROA", "Net profit divided by assets"), ("ROE", "Net profit divided by equity"),
        ("ROIC", "NOPAT divided by invested capital"), ("Asset turnover", "Revenue divided by average assets")],
    "Planning and risk": [
        ("Budget variance", "Actual less approved budget"), ("Forecast accuracy", "One minus absolute forecast error"),
        ("Cash runway", "Cash divided by monthly cash burn"), ("Debt to EBITDA", "Debt divided by annualized EBITDA"),
        ("Interest coverage", "EBIT divided by finance cost"), ("Concentration risk", "Top-customer share of revenue")]
}

def flatten_kpi_catalog(catalog):
    return {
        name: description
        for category_items in catalog.values()
        for name, description in category_items
    }

KPI_DESCRIPTIONS = flatten_kpi_catalog(KPI_CATALOG)

def demo_metrics():
    d=kpis(sample_finance_data());a=d.iloc[-1];p=d.iloc[-13]
    inventory=float(a.get('inventory',0)); debt=float(a.get('debt',0)); head=float(a.get('headcount',1)); gp=a.gross_profit; ebitda=a.ebitda
    return {
      'Revenue':a.revenue,'Revenue growth':a.revenue/p.revenue-1,'Gross profit':gp,'Gross margin':a.gross_margin,
      'EBITDA':ebitda,'EBITDA margin':a.ebitda_margin,'Net profit':ebitda*.72,'Net margin':ebitda*.72/a.revenue,
      'Cash balance':a.cash,'Current ratio':2.14,'Quick ratio':1.48,'DSO':a.dso,'DPO':a.dpo,
      'Inventory days':inventory/a.cogs*30 if a.cogs else 0,'Cash conversion cycle':a.cash_conversion,
      'Working capital':a.cash+a.accounts_receivable+inventory-a.accounts_payable,
      'Operating expense ratio':a.operating_expenses/a.revenue,'Revenue per employee':a.revenue/max(head,1),
      'ROA':.118,'ROE':.194,'ROIC':.167,'Asset turnover':1.32,'Budget variance':a.revenue/a.budget_revenue-1,
      'Forecast accuracy':.912,'Cash runway':18.6,'Debt to EBITDA':debt/max(ebitda*12,1),'Interest coverage':8.4,'Concentration risk':.27}

def format_metric(name,value):
    currency={'Revenue','Gross profit','EBITDA','Net profit','Cash balance','Working capital','Revenue per employee'}
    percentage={'Revenue growth','Gross margin','EBITDA margin','Net margin','Operating expense ratio','ROA','ROE','ROIC','Budget variance','Forecast accuracy','Concentration risk'}
    days={'DSO','DPO','Inventory days','Cash conversion cycle'}
    if name in currency:return f"₹{value/10_000_000:.2f} Cr" if abs(value)>=10_000_000 else f"₹{value/100_000:.2f} L"
    if name in percentage:return f"{value:.1%}"
    if name in days:return f"{value:.1f} days"
    if name=='Cash runway':return f"{value:.1f} months"
    if name in {'Current ratio','Quick ratio','Asset turnover','Debt to EBITDA','Interest coverage'}:return f"{value:.2f}x"
    return f"{value:,.2f}"

def outlook_table():
    d=kpis(sample_finance_data());f=forecast_frame(d,12);rev=f[f.metric=='revenue'];cash=f[f.metric=='cash']
    return pd.DataFrame([
      ['Observed annualized revenue',d.revenue.tail(12).sum(),'Historical',d.date.min(),d.date.max()],
      ['Forecast next-12-month revenue',rev.forecast.sum(),'Model estimate',rev.date.min(),rev.date.max()],
      ['Forecast ending cash',rev.forecast.iloc[-1] if False else cash.forecast.iloc[-1],'Model estimate',cash.date.min(),cash.date.max()],
      ['Likely / upside / downside revenue',rev.forecast.sum(),f"₹{rev.upper_80.sum():,.0f} / ₹{rev.lower_80.sum():,.0f}",rev.date.min(),rev.date.max()]
    ],columns=['Measure','Value','Status / range','From','To'])

import streamlit as st
from app.ui import configure, DARK_CFO_CSS, executive_header
from app.auth import require_authentication, logout_button
from app import pages

configure("NexusFinance CFO Intelligence")
require_authentication()
st.markdown(DARK_CFO_CSS, unsafe_allow_html=True)
logout_button()
executive_header()

with st.sidebar:
    st.markdown("## NexusFinance AI")
    st.caption("Enterprise Financial Intelligence")
    st.success("Synthetic demo workspace")

navigation = st.navigation({
 "CFO Intelligence":[st.Page(pages.cfo_intelligence_center,title="CFO Intelligence Home",icon=":material/home:",url_path="cfo-intelligence",default=True),st.Page(pages.cfo_command_center,title="CFO Command Center",icon=":material/dashboard:",url_path="cfo"),st.Page(pages.overview,title="Executive Overview",icon=":material/monitoring:",url_path="overview")],
 "Financial Analytics":[st.Page(pages.advanced_kpi_intelligence,title="Advanced KPI Intelligence",icon=":material/analytics:",url_path="kpi-intelligence"),st.Page(pages.forecast,title="Internal Forecasting",icon=":material/show_chart:",url_path="forecast"),st.Page(pages.budget,title="Budget & Variance",icon=":material/calculate:",url_path="budget")],
 "Financial Reporting":[st.Page(pages.unified_finance_import,title="One-File Finance Automation",icon=":material/upload_file:",url_path="one-file"),st.Page(pages.financial_statements,title="Financial Statements",icon=":material/account_balance:",url_path="financial-statements"),st.Page(pages.reconciliation_workbench,title="Reconciliation Workbench",icon=":material/swap_horiz:",url_path="reconciliation")],
 "Finance Operations":[st.Page(pages.risk,title="Risk & Fraud",icon=":material/shield:",url_path="risk"),st.Page(pages.payable,title="AP & Procurement",icon=":material/receipt_long:",url_path="payable"),st.Page(pages.audit,title="Audit & Controls",icon=":material/verified_user:",url_path="audit")],
 "Market Intelligence":[st.Page(pages.live_market_monitor,title="Live Market Monitor",icon="🌐",url_path="live-market"),st.Page(pages.market_agent,title="AI Market Agent",icon="🤖",url_path="market-agent")],
 "AI Intelligence":[st.Page(pages.assistant,title="Ask Finance AI",icon=":material/psychology:",url_path="assistant")],},expanded=True)
navigation.run()

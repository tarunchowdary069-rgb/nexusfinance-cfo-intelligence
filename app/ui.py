import streamlit as st
import pandas as pd

CSS = """
<style>
:root { --purple:#6f4bf2; --ink:#172033; --muted:#6d7487; }
[data-testid="stAppViewContainer"] { background:linear-gradient(180deg,#f8f8fc 0%,#f3f4fa 100%); }
[data-testid="stSidebar"] { background:#17152d; }
[data-testid="stSidebar"] * { color:#eeeef6; }
.block-container { max-width:1420px; padding-top:1.6rem; padding-bottom:3rem; }
.hero { background:linear-gradient(135deg,#211c46,#6f4bf2); color:white; padding:24px 28px; border-radius:20px; margin-bottom:18px; box-shadow:0 16px 38px rgba(42,31,104,.18); }
.hero h1 { margin:0; font-size:2rem; } .hero p { margin:.4rem 0 0; color:#ded8ff; }
.eyebrow { letter-spacing:.14em; font-weight:800; font-size:.72rem; color:#bdb2ff; }
[data-testid="stMetric"] { background:white; border:1px solid #e8e8f1; padding:16px; border-radius:15px; box-shadow:0 8px 26px rgba(35,31,70,.06); }
[data-testid="stMetricLabel"] { color:#6d7487; }
div[data-testid="stDataFrame"] { border:1px solid #e7e7ef; border-radius:14px; overflow:hidden; }
.insight { padding:14px; border:1px solid #e6e3f5; border-radius:13px; background:white; margin:8px 0; }
.tag { display:inline-block; padding:4px 9px; border-radius:50px; background:#eee9ff; color:#6844d8; font-size:.75rem; font-weight:700; }
.small-note { color:#74798b; font-size:.82rem; }
</style>
"""

def configure(title="NexusFinance AI"):
    st.set_page_config(page_title=title, page_icon="📊", layout="wide", initial_sidebar_state="expanded")
    st.markdown(CSS, unsafe_allow_html=True)

def hero(title, subtitle, eyebrow="ENTERPRISE FINANCE • SYNTHETIC DEMO"):
    st.markdown(f'<section class="hero"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p></section>', unsafe_allow_html=True)

def money(value):
    return f"${value/1_000_000:.1f}M" if abs(value) >= 1_000_000 else f"${value:,.0f}"

def footer():
    st.caption("Synthetic demonstration data. Outputs support human review and do not release payments, post journals, or make investment decisions.")

def executive_header():
    current = pd.Timestamp.now(tz=None)
    st.markdown(
        f"""
        <section class="executive-header">
          <div>
            <div class="header-brand">NEXUSFINANCE CFO INTELLIGENCE</div>
            <div class="header-subtitle">Enterprise Financial Command Center</div>
          </div>
          <div class="header-meta">
            <div><span>Workspace</span><strong>Executive Finance</strong></div>
            <div><span>Entity</span><strong>NexusFinance Demo Private Limited</strong></div>
            <div><span>Reporting period</span><strong>30 April 2026</strong></div>
            <div><span>Data source</span><strong>Synthetic demo dataset</strong></div>
            <div><span>Validation</span><strong class="status-valid">Validated</strong></div>
            <div><span>Last updated</span><strong>{current:%d %b %Y %H:%M}</strong></div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

# Responsive KPI component that never truncates the value or label.
def kpi_card(label, value, delta=None, detail=None):
    delta_html = f'<div class="kpi-delta">{delta}</div>' if delta else ''
    detail_html = f'<div class="kpi-detail">{detail}</div>' if detail else ''
    st.markdown(f'''<div class="kpi-full"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div>{delta_html}{detail_html}</div>''', unsafe_allow_html=True)

# Extra accounting-suite styles.
CSS += """
<style>
.kpi-full{background:#fff;border:1px solid #e6e8f0;border-radius:16px;padding:18px;min-height:150px;box-shadow:0 8px 26px rgba(35,31,70,.06);overflow:visible}
.kpi-label{color:#667085;font-size:.92rem;font-weight:650;white-space:normal;line-height:1.3;min-height:2.4em}
.kpi-value{color:#172033;font-size:clamp(1.55rem,2.4vw,2.3rem);font-weight:780;line-height:1.15;overflow-wrap:anywhere;margin:.45rem 0}
.kpi-delta{display:inline-block;background:#e8f7f0;color:#087a55;border-radius:999px;padding:4px 9px;font-size:.8rem;font-weight:700;white-space:normal}
.kpi-detail{color:#74798b;font-size:.76rem;margin-top:.5rem;line-height:1.35}
.statement-title{text-align:center;font-weight:800;font-size:1.25rem;color:#172033}
.statement-subtitle{text-align:center;color:#667085;margin-bottom:1rem}
.statement-total{font-weight:800;background:#eef2ff}
.recon-ok{background:#e8f7f0;border-left:5px solid #16a36a;padding:14px;border-radius:10px}
.recon-warn{background:#fff4df;border-left:5px solid #f3a83b;padding:14px;border-radius:10px}
@media(max-width:900px){.kpi-full{min-height:130px}.kpi-value{font-size:1.55rem}}
</style>
"""

# MarketSphere-inspired dark executive workspace.
DARK_CFO_CSS = """
<style>
:root{--nexus-bg:#07111F;--nexus-sidebar:#0A1728;--nexus-card:#101F33;--nexus-elevated:#152840;--nexus-cyan:#39D5FF;--nexus-violet:#8B5CF6;--nexus-success:#22C55E;--nexus-warning:#F59E0B;--nexus-danger:#F87171;--nexus-text:#F8FAFC;--nexus-muted:#A8B6C8;--nexus-border:#26384D}
.stApp,[data-testid="stAppViewContainer"]{background:var(--nexus-bg);color:var(--nexus-text)}
[data-testid="stHeader"]{background:var(--nexus-bg)}
[data-testid="stSidebar"]{background:var(--nexus-sidebar);border-right:1px solid var(--nexus-border)}
[data-testid="stSidebar"] *{color:#EAF2FC!important}
.block-container{max-width:1380px;padding-top:1.25rem;padding-bottom:3rem}
h1,h2,h3,p,label,[data-testid="stMarkdownContainer"]{color:var(--nexus-text)}
.hero{background:var(--nexus-card);border:1px solid var(--nexus-border);border-radius:16px;box-shadow:none}
.hero h1{color:var(--nexus-text)}.hero p{color:var(--nexus-muted)}
.eyebrow{color:var(--nexus-cyan)}
.kpi-full{background:var(--nexus-card);border:1px solid var(--nexus-border);border-radius:16px;box-shadow:none;min-height:178px}
.kpi-label{color:var(--nexus-muted)}.kpi-value{color:var(--nexus-text)}.kpi-detail{color:var(--nexus-muted)}.kpi-delta{background:#123A31;color:#86EFAC}
[data-testid="stMetric"]{background:var(--nexus-card)!important;border:1px solid var(--nexus-border)!important;box-shadow:none!important}
[data-testid="stMetricLabel"],[data-testid="stMetricDelta"]{color:var(--nexus-muted)!important}[data-testid="stMetricValue"]{color:var(--nexus-text)!important}
[data-testid="stDataFrame"],div[data-testid="stTable"]{border:1px solid var(--nexus-border);border-radius:14px;overflow:hidden;background:var(--nexus-card)}
.stTabs [data-baseweb="tab-list"]{gap:8px}.stTabs [data-baseweb="tab"]{background:var(--nexus-card);border:1px solid var(--nexus-border);border-radius:9px;padding:10px 14px}
.stTabs [aria-selected="true"]{background:var(--nexus-elevated)!important;color:var(--nexus-cyan)!important;border-color:#3F607D!important}
[data-testid="stFileUploader"]{background:var(--nexus-card);border:1px solid var(--nexus-border);border-radius:14px;padding:12px;color:var(--nexus-text)}
[data-testid="stFileUploaderDropzone"]{background:var(--nexus-elevated)!important;border:1px dashed #3F607D!important;border-radius:12px!important}
[data-testid="stFileUploaderDropzoneInstructions"]{color:var(--nexus-text)!important}
[data-testid="stFileUploaderDropzoneInstructions"] span,[data-testid="stFileUploaderDropzoneInstructions"] small,[data-testid="stFileUploader"] small{color:var(--nexus-muted)!important}
[data-testid="stFileUploader"] button{background:var(--nexus-elevated)!important;border:1px solid #4F7190!important;color:#FFFFFF!important}
[data-testid="stFileUploader"] button:hover{border-color:var(--nexus-cyan)!important}
[data-testid="stFileUploader"] button:focus-visible{outline:3px solid var(--nexus-cyan)!important;outline-offset:2px}
[data-testid="stAlert"]{background:var(--nexus-card)!important;border:1px solid var(--nexus-border)!important;color:var(--nexus-text)!important}
[data-testid="stAlert"] p,[data-testid="stAlert"] span,[data-testid="stAlert"] strong{color:var(--nexus-text)!important}
[data-testid="stWidgetLabel"],[data-testid="stWidgetLabel"] p{color:#DCE7F2!important}
[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="textarea"]>div{background:var(--nexus-elevated)!important;border-color:var(--nexus-border)!important;color:var(--nexus-text)!important}
[data-testid="stRadio"] label,[data-testid="stRadio"] div{color:var(--nexus-text)!important}
[data-testid="stDownloadButton"] button,.stDownloadButton button,.stButton button{background:var(--nexus-elevated)!important;border:1px solid #4F7190!important;color:#FFFFFF!important}
button:focus-visible,input:focus-visible,textarea:focus-visible,[role="button"]:focus-visible{outline:3px solid var(--nexus-cyan)!important;outline-offset:2px!important}
.insight{background:var(--nexus-card);border:1px solid var(--nexus-border);border-radius:12px}.small-note{color:var(--nexus-muted)}.tag{background:#17324B;color:var(--nexus-cyan)}
hr{border-color:var(--nexus-border)}
.login-shell{min-height:0;width:100%;text-align:center;margin:2.5rem auto 1rem}
.login-card{max-width:460px;margin:0 auto;background:var(--nexus-card);border:1px solid var(--nexus-border);border-radius:20px;padding:30px 32px 22px;box-shadow:0 24px 60px rgba(0,0,0,.28)}
.brand-mark{width:52px;height:52px;margin:0 auto 12px;display:grid;place-items:center;border:1px solid #4FBDE7;border-radius:14px;background:#17324B;color:var(--nexus-cyan);font-size:1.55rem;font-weight:800}
.login-brand{font-size:1.28rem;font-weight:800;letter-spacing:.14em;color:var(--nexus-text)}
.login-product{margin-top:4px;font-size:.82rem;font-weight:800;letter-spacing:.22em;color:var(--nexus-cyan)}
.login-subtitle{margin:14px 0 16px!important;color:var(--nexus-muted)!important}
.login-divider{height:1px;background:var(--nexus-border);margin:0 0 16px}
.secure-label{font-size:.74rem;font-weight:800;letter-spacing:.18em;color:var(--nexus-muted)}
.login-authorized{text-align:center;margin:10px 0;color:var(--nexus-muted);font-size:.82rem}
.login-footer{text-align:center;margin-top:18px;color:#8598AD;font-size:.78rem}
.executive-header{display:flex;justify-content:space-between;align-items:flex-start;gap:18px;margin-bottom:20px;padding:18px 20px;background:var(--nexus-card);border:1px solid var(--nexus-border);border-radius:16px}
.header-brand{font-size:1.05rem;font-weight:800;letter-spacing:.04em;color:var(--nexus-text)}
.header-subtitle{margin-top:5px;color:var(--nexus-muted);font-size:.88rem}
.header-meta{display:grid;grid-template-columns:repeat(3,minmax(120px,1fr));gap:10px 18px}
.header-meta div{display:flex;flex-direction:column;min-width:0}.header-meta span{font-size:.68rem;text-transform:uppercase;letter-spacing:.08em;color:var(--nexus-muted)}.header-meta strong{margin-top:2px;font-size:.78rem;color:var(--nexus-text);white-space:normal}.status-valid{color:var(--nexus-success)!important}
.statement-title{text-align:center;font-weight:800;font-size:1.25rem;color:var(--nexus-text)}.statement-subtitle{text-align:center;color:var(--nexus-muted);margin-bottom:1rem}.statement-total{font-weight:800;background:var(--nexus-elevated)}
@media(max-width:900px){.executive-header{flex-direction:column}.header-meta{width:100%;grid-template-columns:repeat(2,minmax(120px,1fr))}.login-shell{margin-top:1rem}.login-card{padding:24px 20px}.block-container{padding-top:.75rem}}
@media(max-width:500px){.header-meta{grid-template-columns:1fr}.kpi-full{min-height:150px}.login-card{border-radius:16px}}
</style>
"""

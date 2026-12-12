import io
import numpy as np
import pandas as pd
import streamlit as st
from app.data import load_kpis, budget_data, risk_data, ap_data
from app.ui import hero, money, footer, kpi_card, DARK_CFO_CSS

def overview():
    hero("Financial Health Overview", "Unified, explainable intelligence across the finance operating cycle.")
    df=load_kpis(); latest=df.iloc[-1]; previous=df.iloc[-2]
    cols=st.columns(4)
    metrics=[("Revenue",latest.revenue,(latest.revenue/previous.revenue-1)*100,"%"),("Gross margin",latest.gross_margin,latest.gross_margin-previous.gross_margin," pts"),("Net profit",latest.net_profit,(latest.net_profit/previous.net_profit-1)*100,"%"),("Cash balance",latest.cash_balance,(latest.cash_balance/previous.cash_balance-1)*100,"%"),("Working capital",latest.working_capital,(latest.working_capital/previous.working_capital-1)*100,"%")]
    for c,(label,val,delta,suffix) in zip(cols,metrics):
        display=f"{val:.1f}%" if label=="Gross margin" else money(val)
        with c:
            kpi_card(label, display, delta=f"{delta:+.1f}{suffix}")
    left,right=st.columns([1.8,1])
    with left:
        st.subheader("Revenue and expense trend")
        chart=df.set_index("period")[["revenue","expenses"]].rename(columns={"revenue":"Revenue","expenses":"Expenses"})/1_000_000
        st.line_chart(chart, color=["#6F4BF2","#E95B6A"], height=330)
    with right:
        st.subheader("Financial health")
        st.metric("Health score","82 / 100","Grade A")
        st.progress(0.82, text="Overall financial health")
        st.write("**Liquidity:** Strong")
        st.write("**Profitability:** Healthy")
        st.write("**Risk posture:** Moderate")
    a,b,c=st.columns([1.25,1,1])
    with a:
        st.subheader("Cash-flow outlook")
        cash=df.set_index("period")[["cash_balance","working_capital"]].rename(columns={"cash_balance":"Cash","working_capital":"Working capital"})/1_000_000
        st.bar_chart(cash, color=["#6F4BF2","#CFC3FF"], height=270)
    with b:
        st.subheader("AI insights")
        st.markdown('<div class="insight"><b>↗ Cash runway improving</b><br><span class="small-note">Collections improved by 6.2 days.</span></div>',unsafe_allow_html=True)
        st.markdown('<div class="insight"><b>! Budget variance</b><br><span class="small-note">Marketing is 12.5% above plan.</span></div>',unsafe_allow_html=True)
        st.markdown('<div class="insight"><b>✓ AP opportunity</b><br><span class="small-note">18 invoices qualify for early-pay review.</span></div>',unsafe_allow_html=True)
    with c:
        st.subheader("Audit controls")
        st.metric("Effectiveness","71 / 100")
        st.progress(.71)
        st.write("High risk controls: **3**")
        st.write("Open controls: **12**")
        st.write("Evidence complete: **89%**")
    footer()

def forecast():
    hero("Forecasting & Cash Flow", "Base, upside, and downside liquidity scenarios with explicit assumptions.")
    df=load_kpis(); base=float(df.cash_balance.iloc[-1]); growth=st.slider("Monthly cash growth assumption",-10.0,15.0,4.0,0.5)/100
    months=np.arange(1,13); scenarios=pd.DataFrame({"Month":months,"Downside":[base*((1+growth-.05)**m) for m in months],"Base":[base*((1+growth)**m) for m in months],"Upside":[base*((1+growth+.03)**m) for m in months]}).set_index("Month")/1_000_000
    k1,k2,k3=st.columns(3); k1.metric("12-month base",money(scenarios.Base.iloc[-1]*1_000_000));k2.metric("Downside",money(scenarios.Downside.iloc[-1]*1_000_000));k3.metric("Upside",money(scenarios.Upside.iloc[-1]*1_000_000))
    st.line_chart(scenarios,color=["#E95B6A","#6F4BF2","#16A36A"],height=420)
    with st.expander("Forecast assumptions and limitations",expanded=True): st.write("Scenario mathematics are deterministic. These illustrative projections are not guarantees and should not be the sole basis for borrowing, investment, or staffing decisions.")
    footer()

def budget():
    hero("Budget & Variance", "Controlled departmental planning and material variance review.")
    df=budget_data(); threshold=st.slider("Material variance threshold",5,25,10)/100
    df["Variance %"]=df["Variance"]/df["Budget"]
    df["Material"]=df["Variance %"].abs()>=threshold
    c1,c2,c3=st.columns(3);c1.metric("Approved budget",money(df.Budget.sum()));c2.metric("Actual spend",money(df.Actual.sum()));c3.metric("Net variance",money(df.Variance.sum()))
    st.bar_chart(df.set_index("Department")[["Budget","Actual"]],color=["#CFC3FF","#6F4BF2"],height=360)
    st.dataframe(df,hide_index=True,width="stretch",column_config={"Budget":st.column_config.NumberColumn(format="$%d"),"Actual":st.column_config.NumberColumn(format="$%d"),"Variance":st.column_config.NumberColumn(format="$%d"),"Variance %":st.column_config.NumberColumn(format="%.1f%%")})
    footer()

def risk():
    hero("Risk & Fraud Monitoring", "Explainable anomaly signals for investigation, not automated accusations.")
    df=risk_data(); minimum=st.slider("Minimum risk score",0,100,50); view=df[df["Risk score"]>=minimum]
    c1,c2,c3=st.columns(3);c1.metric("Monitored transactions",f"{len(df):,}");c2.metric("Review queue",f"{len(view):,}");c3.metric("Highest risk",f"{df['Risk score'].max()}/100")
    st.bar_chart(df.set_index("Transaction")["Risk score"],color="#E95B6A",height=300)
    st.dataframe(view,hide_index=True,width="stretch",column_config={"Amount":st.column_config.NumberColumn(format="$%d"),"Risk score":st.column_config.ProgressColumn(min_value=0,max_value=100)})
    footer()

def payable():
    hero("Accounts Payable & Procurement", "Invoice matching, discrepancy review, and controlled approval status.")
    df=ap_data(); c1,c2,c3=st.columns(3);c1.metric("Invoice value",money(df.Amount.sum()));c2.metric("Matched",str((df.Status=="Matched").sum()));c3.metric("Needs review",str((df.Status!="Matched").sum()))
    st.dataframe(df,hide_index=True,width="stretch",column_config={"Amount":st.column_config.NumberColumn(format="$%d")})
    st.subheader("Review action")
    invoice=st.selectbox("Select invoice",df.Invoice); decision=st.radio("Reviewer decision",["Keep in review","Approve match","Escalate"],horizontal=True)
    if st.button("Record demo decision",type="primary"): st.success(f"Demo decision recorded for {invoice}: {decision}. No payment was released.")
    footer()

def reconciliation():
    hero("Reconciliation", "Deterministic matching, exception evidence, and reviewer-controlled closure.")
    recon=pd.DataFrame([["Bank ↔ Ledger",2418,2450],["AP ↔ PO",684,721],["AR ↔ Receipts",910,926]],columns=["Reconciliation","Matched","Total"]);recon["Rate"]=recon.Matched/recon.Total;recon["Exceptions"]=recon.Total-recon.Matched
    c1,c2=st.columns(2);c1.metric("Overall match rate",f"{recon.Matched.sum()/recon.Total.sum():.1%}");c2.metric("Open exceptions",f"{recon.Exceptions.sum():,}")
    st.bar_chart(recon.set_index("Reconciliation")[["Matched","Exceptions"]],color=["#6F4BF2","#E95B6A"],height=350)
    st.dataframe(recon,hide_index=True,width="stretch",column_config={"Rate":st.column_config.ProgressColumn(format="%.1f%%",min_value=0,max_value=1)})
    footer()

def audit():
    hero("Audit & Controls", "Control effectiveness, evidence completeness, and traceable review ownership.")
    controls=pd.DataFrame([["Access review","Finance Admin",92,"Healthy"],["Invoice approval","AP Manager",84,"Review"],["Vendor master","Controller",68,"High"]],columns=["Control","Owner","Evidence %","Status"])
    c1,c2,c3=st.columns(3);c1.metric("Control effectiveness","71 / 100");c2.metric("Evidence complete",f"{controls['Evidence %'].mean():.0f}%");c3.metric("High-risk controls",str((controls.Status=="High").sum()))
    st.dataframe(controls,hide_index=True,width="stretch",column_config={"Evidence %":st.column_config.ProgressColumn(min_value=0,max_value=100)})
    st.download_button("Download audit evidence CSV",controls.to_csv(index=False),"audit_controls.csv","text/csv")
    footer()

def assistant():
    hero("Finance AI Assistant", "Evidence-linked management commentary from the approved synthetic dataset.")
    q=st.text_area("Ask a finance question",placeholder="Why did profitability improve?",height=110)
    if st.button("Generate grounded answer",type="primary",disabled=not q.strip()):
        df=load_kpis(); latest,prev=df.iloc[-1],df.iloc[-2]
        st.success(f"Revenue increased {latest.revenue/prev.revenue-1:.1%} from the previous period while gross margin improved by {latest.gross_margin-prev.gross_margin:.1f} points. Working capital reached {money(latest.working_capital)}. Marketing remains the largest monitored positive budget variance.")
        st.caption("Sources: financial_kpis.csv and deterministic budget register. Human review required before management or board use.")
    footer()

def market_agent():
    from app.market_data import COMPANIES,get_prices,features,fundamentals,rule_signal,walk_forward,record_signal,signal_history
    hero("AI Market Research Agent", "Live company tracking, time-aware validation, signal logging, and financial dashboards.", "MARKET INTELLIGENCE • RESEARCH ONLY")
    st.warning("Research signals are not guaranteed profits, personalized investment advice, or automatic trade instructions. Validate independently and use risk controls.")
    company=st.selectbox("Select company",list(COMPANIES)); ticker=COMPANIES[company]
    period=st.selectbox("History",['2y','5y','10y'],index=1)
    try:
        with st.spinner(f"Loading {company} ({ticker}) market and financial data..."):
            raw=get_prices(ticker,period); feat=features(raw); latest=feat.iloc[-1]; facts=fundamentals(ticker); result=walk_forward(raw); score,label=rule_signal(latest)
    except Exception as e:
        st.error(f"Data provider error: {e}"); st.info("Check internet access, ticker availability, and provider limits."); return
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Latest adjusted price",f"${latest.Close:,.2f}")
    c2.metric("20-day momentum",f"{latest.momentum20:.1%}")
    c3.metric("Annualized volatility",f"{latest.volatility20:.1%}")
    c4.metric("RSI (14)",f"{latest.rsi14:.1f}")
    st.subheader(label); st.progress((score+5)/10,text=f"Transparent rule score: {score:+d} on a -5 to +5 scale")
    with st.expander("Why this signal?",expanded=True):
        st.write(f"Price vs SMA20: **{'above' if latest.Close>latest.sma20 else 'below'}**")
        st.write(f"SMA20 vs SMA50: **{'above' if latest.sma20>latest.sma50 else 'below'}**")
        st.write(f"20-day momentum: **{latest.momentum20:.1%}**; RSI: **{latest.rsi14:.1f}**; annualized volatility: **{latest.volatility20:.1%}**")
    chart=feat[['Close','sma20','sma50']].rename(columns={'Close':'Adjusted close','sma20':'SMA 20','sma50':'SMA 50'})
    st.line_chart(chart,color=['#172033','#6F4BF2','#E95B6A'],height=420)
    st.subheader("Latest reported company metrics")
    f1,f2,f3=st.columns(3); f1.metric("Market capitalization",money(facts['market_cap']) if np.isfinite(facts['market_cap']) else 'Unavailable'); f2.metric("Quarterly revenue",money(facts['revenue']) if np.isfinite(facts['revenue']) else 'Unavailable'); f3.metric("Quarterly net income",money(facts['net_income']) if np.isfinite(facts['net_income']) else 'Unavailable')
    st.subheader("Historical opportunity significance")
    b1,b2,b3=st.columns(3); b1.metric("Past signals",result['opportunities']); b2.metric("Directional accuracy",f"{result['accuracy']:.1%}" if np.isfinite(result['accuracy']) else 'N/A'); b3.metric("Mean signed 20-day return",f"{result['avg_forward_return']:.1%}" if np.isfinite(result['avg_forward_return']) else 'N/A')
    st.caption("Walk-forward-style historical evaluation uses only indicators available on each date. It excludes fees, slippage, tax, liquidity, survivorship effects, and execution delay.")
    if st.button("Record current research signal",type="primary"):
        record_signal(ticker,company,score,label,latest.Close); st.success("Signal recorded locally with UTC timestamp. No order was placed.")
    hist=signal_history(); st.subheader("Agent signal journal")
    if hist.empty: st.info("No recorded signals yet.")
    else:
        st.dataframe(hist,hide_index=True,width="stretch")
        st.download_button("Download signal journal",hist.to_csv(index=False),"nexusfinance_signal_journal.csv","text/csv")
    footer()

def cfo_command_center():
 from app.cfo_engine import sample_finance_data,read_finance_file,kpis,forecast_frame,actions
 hero('CFO Command Center','Strategic performance, liquidity, forecasting, variance intelligence, and corrective-action priorities.','EXECUTIVE FINANCE • DECISION SUPPORT')
 u=st.file_uploader('Upload finance data',type=['csv','xlsx'],help='Required: date, revenue, cogs, operating_expenses, cash, accounts_receivable, accounts_payable',max_upload_size=25)
 with st.expander('Upload structure and template'):
  st.write('Required: `date`, `revenue`, `cogs`, `operating_expenses`, `cash`, `accounts_receivable`, `accounts_payable`. Optional: `budget_revenue`, `budget_expenses`, `inventory`, `debt`, `headcount`.');tmp=sample_finance_data();st.download_button('Download CFO CSV template',tmp.to_csv(index=False),'cfo_finance_template.csv','text/csv')
 try:df=kpis(read_finance_file(u) if u else sample_finance_data())
 except Exception as e:st.error(str(e));return
 a=df.iloc[-1];p=df.iloc[-min(13,len(df))];  cs=st.columns(4)
 with cs[0]:kpi_card('Revenue',money(a.revenue),delta=f'{a.revenue/p.revenue-1:+.1%}',detail='Latest reporting period')
 with cs[1]:kpi_card('Gross margin',f'{a.gross_margin:.1%}',detail='Revenue less cost of goods sold')
 with cs[2]:kpi_card('EBITDA',money(a.ebitda),delta=f'{a.ebitda_margin:.1%} margin',detail='Operating performance')
 with cs[3]:kpi_card('Cash',money(a.cash),detail='Cash and bank resources')
 cs2=st.columns(4)
 net_profit=a.ebitda*0.72
 with cs2[0]:kpi_card('Net profit',money(net_profit),detail='Management estimate')
 with cs2[1]:kpi_card('Net margin',f'{net_profit/a.revenue:.1%}' if a.revenue else '0.0%',detail='Net profit as a share of revenue')
 with cs2[2]:kpi_card('Working capital',money(a.cash+a.accounts_receivable+a.inventory-a.accounts_payable) if hasattr(a,'inventory') else money(a.cash+a.accounts_receivable-a.accounts_payable),detail='Current operating liquidity')
 with cs2[3]:kpi_card('Cash conversion',f'{a.cash_conversion:.0f} days',detail='DSO plus inventory less DPO')
 tabs=st.tabs(['Executive Summary','P&L and Margins','Cash & Working Capital','Forecast & Scenarios','Corrective Actions','Data Quality'])
 with tabs[0]:
  l,r=st.columns([1.7,1]);l.line_chart(df.set_index('date')[['revenue','gross_profit','ebitda']],color=['#2563EB','#21C7A8','#6F4BF2'],height=360);health=np.mean([a.gross_margin>=.35,a.ebitda_margin>=.12,a.dso<=45,a.cash_conversion<=55]);r.metric('CFO health index',f'{health*100:.0f}/100');r.progress(float(health));r.write(f'**DSO:** {a.dso:.0f} days\n\n**DPO:** {a.dpo:.0f} days')
 with tabs[1]:st.bar_chart(df.set_index('date')[['revenue','cogs','operating_expenses']],color=['#2563EB','#F59E0B','#E95B6A'],height=380);st.line_chart(df.set_index('date')[['gross_margin','ebitda_margin']]*100)
 with tabs[2]:
  x,y=st.columns(2);x.line_chart(df.set_index('date')[['cash','accounts_receivable','accounts_payable']],height=360);y.line_chart(df.set_index('date')[['dso','dpo','cash_conversion']],height=360)
 with tabs[3]:
  h=st.slider('Forecast horizon in months',3,24,12);f=forecast_frame(df,h);m=st.selectbox('Forecast metric',['revenue','cash','cogs','operating_expenses']);st.line_chart(f[f.metric==m].set_index('date')[['forecast','lower_80','upper_80']],height=390);shock=st.slider('Downside revenue shock',0,30,10)/100;st.metric('Final revenue under downside',money(f[f.metric=='revenue'].forecast.iloc[-1]*(1-shock)));st.caption('Trend-plus-seasonality estimate with an 80% residual band; not a guarantee.')
 with tabs[4]:
  for title,priority,text in actions(df):st.markdown(f'<div class="insight"><span class="tag">{priority}</span><br><b>{title}</b><br><span class="small-note">{text}</span></div>',unsafe_allow_html=True)
 with tabs[5]:st.dataframe(pd.DataFrame({'Column':df.columns,'Missing':df.isna().sum().values,'Missing %':df.isna().mean().values}),hide_index=True,width="stretch");st.dataframe(df.tail(24),width="stretch")
 footer()

def live_market_monitor():
 from app.market_live import MAJOR,bulk_snapshot,regimes,empirical_risk
 from app.market_data import get_prices
 hero('Live Market Monitor','Continuously refreshed major-company snapshots, turning points, trend regimes, and empirical risk estimates.','MARKET SURVEILLANCE • DELAYED DATA')
 st.warning('Quotes may be delayed and are not exchange-certified real time. Historical likelihoods are not guarantees or personalized advice.')
 sel=st.multiselect('Companies to monitor',list(MAJOR),default=list(MAJOR)[:8]);custom=st.text_input('Optional ticker',placeholder='JPM, V, INFY.NS');ts=[MAJOR[x] for x in sel]+([custom.strip().upper()] if custom.strip() else [])
 if not ts:st.info('Select at least one company.');return
 refresh=st.selectbox('Refresh interval',['Manual','30 seconds','60 seconds','5 minutes'],index=2);interval={'Manual':None,'30 seconds':'30s','60 seconds':'60s','5 minutes':'5min'}[refresh]
 @st.fragment(run_every=interval)
 def monitor():
  if st.button('Refresh market snapshot'):pass
  try:snap=bulk_snapshot(ts);st.caption(f'Last refresh: {pd.Timestamp.now():%Y-%m-%d %H:%M:%S}');st.dataframe(snap,hide_index=True,width="stretch",column_config={'Price':st.column_config.NumberColumn(format='%.2f'),'Last bar %':st.column_config.NumberColumn(format='%.2f%%'),'Period %':st.column_config.NumberColumn(format='%.2f%%')})
  except Exception as e:st.error(f'Market feed unavailable: {e}')
 monitor();t=st.selectbox('Detailed turning-point analysis',ts);w=st.selectbox('History',['1y','2y','5y'],index=1)
 try:raw=get_prices(t,w)
 except Exception as e:st.error(str(e));return
 rg=regimes(raw.Close);risk=empirical_risk(raw.Close);latest=float(raw.Close.iloc[-1]);first=float(raw.Close.iloc[0]);c=st.columns(4);c[0].metric('Latest adjusted close',f'{latest:,.2f}',f'{latest/first-1:+.1%} period');c[1].metric('Historical profit frequency',f'{risk["profit"]:.1%}');c[2].metric('Historical loss frequency',f'{risk["loss"]:.1%}');c[3].metric('5% downside quantile',f'{risk["var95"]:.1%}');st.line_chart(raw[['Close']],height=390);st.subheader('Detected increase/decrease regimes');st.dataframe(rg.tail(100),hide_index=True,width="stretch");st.caption(f'Based on {risk["samples"]:,} rolling 20-session outcomes; excludes fees, slippage, gaps, taxes and market-regime change.');footer()


def financial_statements():
 from app.accounting_engine import sample_ledger,read_ledger,trial_balance,pnl_statement,balance_sheet,cash_flow,changes_equity
 hero('Financial Statements Suite','Schedule III-style management formats, trial balance integrity, and downloadable statement schedules.','FINANCIAL REPORTING • MANAGEMENT DRAFT')
 st.info('These are management-reporting formats, not signed statutory financial statements. Final classification, notes, comparatives and disclosures require review under the applicable AS/Ind AS and Schedule III division.')
 up=st.file_uploader('Upload general ledger',type=['csv','xlsx'],help='Required columns: date, voucher_no, account, account_type, debit, credit, description, counterparty')
 sample=sample_ledger();st.download_button('Download general-ledger template',sample.to_csv(index=False),'general_ledger_template.csv','text/csv')
 try:ledger=read_ledger(up) if up else sample
 except Exception as e:st.error(str(e));return
 tb=trial_balance(ledger);dr=tb.debit.sum();cr=tb.credit.sum();c1,c2,c3=st.columns(3)
 with c1:kpi_card('Total ledger debits',money(dr),detail='All journal debit postings')
 with c2:kpi_card('Total ledger credits',money(cr),detail='All journal credit postings')
 with c3:kpi_card('Trial-balance difference',money(abs(dr-cr)),'Balanced' if abs(dr-cr)<1 else 'Review required',detail='Must be zero before finalization')
 statement=st.selectbox('Select statement',['Profit and Loss Statement','Balance Sheet','Cash Flow Statement','Statement of Changes in Equity','Trial Balance','Notes to Financial Statements'])
 company=st.text_input('Entity name','NexusFinance Demo Private Limited');period=st.text_input('Reporting period','For the period ended 30 April 2026')
 st.markdown(f'<div class="statement-title">{company}</div><div class="statement-subtitle">{statement}<br>{period}<br>(Amounts in INR)</div>',unsafe_allow_html=True)
 if statement=='Profit and Loss Statement':out=pnl_statement(ledger)
 elif statement=='Balance Sheet':out=balance_sheet(ledger)
 elif statement=='Cash Flow Statement':out=cash_flow(ledger)
 elif statement=='Statement of Changes in Equity':out=changes_equity(ledger)
 elif statement=='Trial Balance':out=tb[['account','account_type','debit','credit','debit_balance','credit_balance']]
 else:
  out=pd.DataFrame([['1','Corporate information','Nature of operations, registered office and reporting entity.'],['2','Basis of preparation','Applicable accounting framework, going concern and measurement basis.'],['3','Material accounting policies','Revenue, inventories, PPE, financial instruments, tax and employee benefits.'],['4','Judgements and estimates','Key assumptions, estimation uncertainty and sensitivity.'],['5','Supporting schedules','Receivables, payables, borrowings, related parties, commitments and contingencies.']],columns=['Note','Heading','Required content'])
 st.dataframe(out,hide_index=True,width="stretch",height=520)
 st.download_button(f'Download {statement} CSV',out.to_csv(index=False),statement.lower().replace(' ','_')+'.csv','text/csv')
 footer()

def reconciliation_workbench():
 from app.accounting_engine import sample_bank_books,read_bank,reconcile
 hero('Reconciliation Workbench','Bank, general-ledger, receivable, payable, inventory, intercompany, tax and cost-profit control statements.','ACCOUNTING CONTROL • EXCEPTION MANAGEMENT')
 types=['Bank Reconciliation','General Ledger Reconciliation','Accounts Receivable Reconciliation','Accounts Payable Reconciliation','Inventory Reconciliation','Cost vs Financial Profit Reconciliation','Intercompany Reconciliation','GST / Tax Reconciliation']
 typ=st.selectbox('Reconciliation type',types)
 if typ!='Bank Reconciliation':
  st.subheader(typ)
  st.write('Upload two schedules with common fields `reference`, `date`, and `amount`. The production workflow should apply account-specific matching rules, reviewer status, evidence links and sign-off.')
  left=st.file_uploader('Upload control account / source A',type=['csv','xlsx'],key='ra');right=st.file_uploader('Upload sub-ledger / source B',type=['csv','xlsx'],key='rb')
  st.info('The complete automatic matcher is enabled for Bank Reconciliation below. The selected control remains a structured workflow placeholder until the two corporate source schemas are supplied.');return
 bank0,book0=sample_bank_books();a,b=st.columns(2)
 with a: bank_up=st.file_uploader('Upload bank statement',type=['csv','xlsx'],key='bank');st.download_button('Download bank template',bank0.to_csv(index=False),'bank_statement_template.csv','text/csv')
 with b: book_up=st.file_uploader('Upload cash book',type=['csv','xlsx'],key='book');st.download_button('Download cash-book template',book0.to_csv(index=False),'cash_book_template.csv','text/csv')
 try:bank=read_bank(bank_up) if bank_up else bank0;book=read_bank(book_up) if book_up else book0
 except Exception as e:st.error(str(e));return
 tolerance=st.number_input('Amount matching tolerance',min_value=0.0,value=1.0,step=1.0);days=st.slider('Date matching window in days',0,15,3);r=reconcile(bank,book,tolerance,days)
 matched=(r.Status=='Matched').sum();book_only=(r.Status=='Book only').sum();bank_only=(r.Status=='Bank only').sum();c=st.columns(4)
 with c[0]:kpi_card('Matched transactions',f'{matched:,}',detail='Amount and date rules passed')
 with c[1]:kpi_card('Cash-book exceptions',f'{book_only:,}',detail='Recorded in books, not found in bank')
 with c[2]:kpi_card('Bank-only exceptions',f'{bank_only:,}',detail='Recorded by bank, not found in books')
 with c[3]:kpi_card('Match rate',f'{matched/max(len(r),1):.1%}',detail=f'{len(r)} total reconciliation lines')
 opening=st.number_input('Opening cash-book bank balance',value=25000000.0,step=1000.0);cash_closing=opening+book.amount.sum();bank_closing=opening+bank.amount.sum();outstanding_payments=-r.loc[(r.Status=='Book only')&(r['Book amount']<0),'Book amount'].sum();deposits_transit=r.loc[(r.Status=='Book only')&(r['Book amount']>0),'Book amount'].sum();bank_charges=-r.loc[(r.Status=='Bank only')&(r['Bank amount']<0),'Bank amount'].sum();direct_credits=r.loc[(r.Status=='Bank only')&(r['Bank amount']>0),'Bank amount'].sum();adjusted=cash_closing-bank_charges+direct_credits;reconciled=bank_closing+outstanding_payments-deposits_transit
 st.subheader('Bank Reconciliation Statement')
 brs=pd.DataFrame([['Balance as per cash book',cash_closing],['Less: Bank charges / direct debits not in cash book',-bank_charges],['Add: Direct credits not in cash book',direct_credits],['Adjusted cash-book balance',adjusted],['Balance as per bank statement',bank_closing],['Add: Cheques issued but not presented',outstanding_payments],['Less: Deposits in transit',-deposits_transit],['Reconciled bank balance',reconciled],['Unexplained difference',adjusted-reconciled]],columns=['Particulars','Amount'])
 st.dataframe(brs,hide_index=True,width="stretch")
 st.subheader('Transaction matching and exceptions');st.dataframe(r,hide_index=True,width="stretch",height=420)
 status='Reconciled' if abs(adjusted-reconciled)<=tolerance else 'Unreconciled';st.success(f'{status}: difference {money(abs(adjusted-reconciled))}') if status=='Reconciled' else st.error(f'{status}: investigate difference {money(abs(adjusted-reconciled))}')
 st.download_button('Download reconciliation statement',brs.to_csv(index=False),'bank_reconciliation_statement.csv','text/csv');st.download_button('Download exception register',r.to_csv(index=False),'bank_reconciliation_exceptions.csv','text/csv');footer()

def unified_finance_import():
 from app.unified_import import inspect_workbook,detect_sheet_type,normalize_ledger,account_mapping_table,apply_mapping,management_from_ledger,build_excel_package
 from app.accounting_engine import trial_balance,pnl_statement,balance_sheet,cash_flow,changes_equity
 from app.cfo_engine import kpis,forecast_frame,actions
 hero('One-File Finance Automation','Upload one raw CSV or Excel workbook and generate the complete accounting and CFO reporting pack.','UNIFIED INGESTION • STATEMENTS • DASHBOARDS')
 st.info('Best input: a transaction-level general ledger. Excel workbooks may contain multiple sheets. The system detects ledger, management-finance, bank and cash-book data, then validates mappings before generating outputs.')
 up=st.file_uploader('Upload one raw financial file',type=['csv','xlsx'],max_upload_size=25,key='unified_upload')
 if not up:
  st.write('The preferred ledger columns are: `date`, `voucher_no`, `account`, `account_type`, `debit`, `credit`, `description`, `counterparty`. Common aliases such as Ledger Name, Dr, Cr, Narration and Reference are recognized.');return
 try:sheets=inspect_workbook(up)
 except Exception as e:st.error(f'Unable to read the file: {e}');return
 file_kb=up.size/1024
 st.caption(f'File: **{up.name}**  |  Type: **{up.type or "Unknown"}**  |  Size: **{file_kb:.1f} KB**  |  Detected sheets: **{", ".join(sheets) if sheets else "None"}**')
 inventory=pd.DataFrame([{'Sheet':name,'Rows':len(df),'Columns':len(df.columns),'Detected type':detect_sheet_type(df)} for name,df in sheets.items()]);st.subheader('1. File inspection');st.dataframe(inventory,hide_index=True,width="stretch")
 ledger_names=[n for n,d in sheets.items() if detect_sheet_type(d)=='general_ledger']
 if not ledger_names:
  st.error('No transaction-level general ledger was detected. Include date, account/ledger, debit and credit columns in one sheet.');return
 source=st.selectbox('Detected ledger sheet',ledger_names)
 try:raw_ledger=normalize_ledger(sheets[source])
 except Exception as e:st.error(str(e));return
 st.subheader('2. Account mapping review');mapping=account_mapping_table(raw_ledger);edited=st.data_editor(mapping,hide_index=True,width="stretch",column_config={'mapped_type':st.column_config.SelectboxColumn(options=['Asset','Liability','Equity','Revenue','Expense','Unmapped'],required=True)},disabled=['account','account_type'])
 unmapped=(edited.mapped_type=='Unmapped').sum()
 if unmapped:st.warning(f'{unmapped} accounts remain unmapped. Map every material account before relying on final statements.')
 ledger=apply_mapping(raw_ledger,edited);tb=trial_balance(ledger);difference=float(tb.debit.sum()-tb.credit.sum())
 st.subheader('3. Validation');c=st.columns(4)
 with c[0]:kpi_card('Imported transactions',f'{len(ledger):,}',detail=f'{ledger.date.min():%d %b %Y} to {ledger.date.max():%d %b %Y}')
 with c[1]:kpi_card('Distinct accounts',f'{ledger.account.nunique():,}',detail='After account-name normalization')
 with c[2]:kpi_card('Trial-balance difference',money(abs(difference)),'Balanced' if abs(difference)<1 else 'Review required',detail='Debit total minus credit total')
 with c[3]:kpi_card('Unmapped accounts',f'{unmapped:,}','Ready' if unmapped==0 else 'Action needed',detail='Review before reporting')
 if abs(difference)>=1:st.error('The ledger is not balanced. Statements are displayed as a draft only.')
 statements={'Trial Balance':tb,'Profit and Loss':pnl_statement(ledger),'Balance Sheet':balance_sheet(ledger),'Cash Flow':cash_flow(ledger),'Changes in Equity':changes_equity(ledger)}
 mgmt=management_from_ledger(ledger);statements['CFO Monthly Data']=mgmt
 st.subheader('4. Automatically generated reporting pack');tabs=st.tabs(['Profit & Loss','Balance Sheet','Cash Flow','Changes in Equity','Trial Balance','CFO Dashboard','Forecast','Corrective Actions','Raw Data'])
 with tabs[0]:st.dataframe(statements['Profit and Loss'],hide_index=True,width="stretch",height=480)
 with tabs[1]:st.dataframe(statements['Balance Sheet'],hide_index=True,width="stretch",height=480)
 with tabs[2]:st.dataframe(statements['Cash Flow'],hide_index=True,width="stretch",height=480)
 with tabs[3]:st.dataframe(statements['Changes in Equity'],hide_index=True,width="stretch")
 with tabs[4]:st.dataframe(tb,hide_index=True,width="stretch",height=480)
 with tabs[5]:
  d=kpis(mgmt);latest=d.iloc[-1];cc=st.columns(5)
  with cc[0]:kpi_card('Revenue',money(latest.revenue),detail='Derived from mapped revenue accounts')
  with cc[1]:kpi_card('Gross margin',f'{latest.gross_margin:.1%}',detail='Revenue less mapped cost accounts')
  with cc[2]:kpi_card('EBITDA',money(latest.ebitda),detail=f'{latest.ebitda_margin:.1%} margin')
  with cc[3]:kpi_card('Cash balance',money(latest.cash),detail='Cumulative mapped cash and bank movements')
  with cc[4]:kpi_card('Cash conversion',f'{latest.cash_conversion:.1f} days',detail='Based on available AR, AP and inventory')
  st.line_chart(d.set_index('date')[['revenue','gross_profit','ebitda']],height=360)
 with tabs[6]:
  try:f=forecast_frame(kpis(mgmt),12);metric=st.selectbox('Forecast metric',['revenue','cash','cogs','operating_expenses'],key='unified_metric');st.line_chart(f[f.metric==metric].set_index('date')[['forecast','lower_80','upper_80']],height=380)
  except Exception as e:st.warning(f'Forecast unavailable: {e}')
 with tabs[7]:
  try:
   for title,priority,text in actions(kpis(mgmt)):st.markdown(f'<div class="insight"><span class="tag">{priority}</span><br><b>{title}</b><br><span class="small-note">{text}</span></div>',unsafe_allow_html=True)
  except Exception as e:st.warning(f'Corrective actions unavailable: {e}')
 with tabs[8]:st.dataframe(ledger,hide_index=True,width="stretch",height=500)
 pack=build_excel_package(ledger,statements);st.download_button('Download complete finance workbook',pack,'complete_finance_reporting_pack.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',type='primary')
 st.caption('The workbook contains the normalized ledger, trial balance, P&L, balance sheet, cash flow, equity statement and CFO monthly dataset. Statutory filing still requires professional review.');footer()

def advanced_kpi_intelligence():
    st.session_state['_cfo_area'] = 'Intelligence'
    cfo_intelligence_center()

def cfo_intelligence_center():
 from app.cfo_intelligence import KPI_CATALOG,KPI_DESCRIPTIONS,demo_metrics,format_metric,outlook_table
 from app.cfo_engine import sample_finance_data,kpis,forecast_frame,actions
 st.markdown(DARK_CFO_CSS,unsafe_allow_html=True)
 st.title('NexusFinance CFO Intelligence')
 st.caption('Enterprise financial command center • Evidence-based KPIs • Statements • Forecasting • Controls')
 areas=['CFO Command Center','Intelligence','Financial Statements','Reconciliations','Data Operations','Governance']
 default_area=st.session_state.pop('_cfo_area', 'CFO Command Center')
 area=st.radio('Workspace navigation',areas,index=areas.index(default_area),horizontal=True,label_visibility='collapsed')
 metrics=demo_metrics()
 if area=='CFO Command Center':
  st.header('CFO Command Center')
  st.caption('Headline financial performance and action priorities')
  names=['Revenue','Revenue growth','Gross margin','EBITDA','EBITDA margin','Cash balance','Working capital','Cash conversion cycle']
  for start in range(0,len(names),4):
   cols=st.columns(4)
   for col,name in zip(cols,names[start:start+4]):
    with col:kpi_card(name,format_metric(name,metrics[name]),detail=KPI_DESCRIPTIONS.get(name,''))
  st.header('Enterprise financial outlook');st.dataframe(outlook_table(),hide_index=True,width="stretch")
  d=kpis(sample_finance_data());l,r=st.columns([1.7,1])
  with l:st.subheader('Revenue, gross profit and EBITDA');st.line_chart(d.set_index('date')[['revenue','gross_profit','ebitda']],height=360)
  with r:
   st.subheader('CFO action center')
   for title,priority,text in actions(d):st.markdown(f'<div class="insight"><span class="tag">{priority}</span><br><b>{title}</b><br><span class="small-note">{text}</span></div>',unsafe_allow_html=True)
 elif area=='Intelligence':
  st.header('Advanced Finance KPI Library')
  for section,items in KPI_CATALOG.items():
   st.subheader(section)
   for start in range(0,len(items),3):
    cols=st.columns(3)
    for col,(name,desc) in zip(cols,items[start:start+3]):
     with col:kpi_card(name,format_metric(name,metrics[name]),detail=desc)
 elif area=='Financial Statements':
  st.header('Financial Statements and Accounting Reports')
  st.write('Use the dedicated statement pages below for ledger-driven reports. Every statement remains part of the same application.')
  statements=['Profit and Loss Statement','Trading Account','Profit and Loss Appropriation Account','Balance Sheet','Cash Flow Statement','Statement of Changes in Equity','Statement of Comprehensive Income','Notes to Financial Statements','Trial Balance','AR Aging Schedule','AP Aging Schedule','Fixed Asset and Depreciation Schedule','Budget vs Actual Statement']
  st.dataframe(pd.DataFrame({'Statement / schedule':statements,'Purpose':['Income, expenses and profit','Gross profit from trading','Distribution of profit','Assets, liabilities and equity','Operating, investing and financing cash','Movements in capital and reserves','Profit plus other comprehensive income','Policies and disclosures','Debit-credit control','Customer overdue analysis','Vendor overdue analysis','Cost and carrying value of assets','Plan versus performance']}),hide_index=True,width="stretch")
  st.info('Open “One-File Finance Automation” or “Financial Statements” from the sidebar to generate reports from uploaded data.')
 elif area=='Reconciliations':
  st.header('Reconciliation Control Center')
  recs=['Bank Reconciliation Statement','General Ledger Reconciliation','Accounts Receivable Reconciliation','Accounts Payable Reconciliation','Inventory Reconciliation','Cost vs Financial Profit Reconciliation','Intercompany Reconciliation','GST / Tax Reconciliation']
  st.dataframe(pd.DataFrame({'Reconciliation':recs,'Control objective':['Match cash book to bank','Match GL to support schedules','Match customer sub-ledger to control','Match vendor sub-ledger to control','Match book stock to physical count','Explain accounting profit differences','Eliminate group balance differences','Match books to statutory returns']}),hide_index=True,width="stretch")
  st.info('Open “Reconciliation Workbench” from the sidebar to execute bank matching and manage exceptions.')
 elif area=='Data Operations':
  st.header('Finance Data Operations')
  st.write('The one-file pipeline ingests CSV/XLSX ledgers, normalizes columns, reviews account mappings, validates debit-credit equality and builds a complete Excel reporting pack.')
  st.info('Open “One-File Finance Automation” from the sidebar for the upload workflow.')
 else:
  st.header('Finance Governance')
  governance=pd.DataFrame([['Trial balance equality','Required','Debit total equals credit total'],['Account mapping review','Required','No material account remains unmapped'],['Statement approval','Human approval','Controller/CFO review before use'],['Forecast labeling','Required','Estimate and uncertainty clearly disclosed'],['Reconciliation sign-off','Required','Preparer, reviewer and evidence retained'],['Market intelligence','Research only','No automatic brokerage execution']],columns=['Control','Status','Evidence requirement'])
  st.dataframe(governance,hide_index=True,width="stretch")
 footer()

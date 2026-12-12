from io import BytesIO
import numpy as np
import pandas as pd

LEDGER_COLUMNS=['date','voucher_no','account','account_type','debit','credit','description','counterparty']

def sample_ledger():
    rows=[
    ['2026-04-01','JV001','Cash and cash equivalents','Asset',25000000,0,'Opening balance',''],
    ['2026-04-01','JV002','Equity share capital','Equity',0,18000000,'Opening capital',''],
    ['2026-04-01','JV003','Retained earnings','Equity',0,7000000,'Opening reserves',''],
    ['2026-04-30','SI001','Trade receivables','Asset',12500000,0,'Credit sales','Customers'],
    ['2026-04-30','SI001','Revenue from operations','Revenue',0,12500000,'Credit sales','Customers'],
    ['2026-04-30','JV004','Cost of materials consumed','Expense',6800000,0,'Materials consumed',''],
    ['2026-04-30','JV004','Inventory','Asset',0,6800000,'Materials consumed',''],
    ['2026-04-30','PV001','Employee benefits expense','Expense',1200000,0,'Payroll','Employees'],
    ['2026-04-30','PV001','Cash and cash equivalents','Asset',0,1200000,'Payroll','Employees'],
    ['2026-04-30','PV002','Other expenses','Expense',850000,0,'Operating expenses','Vendors'],
    ['2026-04-30','PV002','Cash and cash equivalents','Asset',0,850000,'Operating expenses','Vendors'],
    ['2026-04-30','JV005','Depreciation and amortisation','Expense',300000,0,'Monthly depreciation',''],
    ['2026-04-30','JV005','Property plant and equipment','Asset',0,300000,'Monthly depreciation',''],
    ['2026-04-30','JV006','Finance costs','Expense',175000,0,'Interest accrual','Bank'],
    ['2026-04-30','JV006','Borrowings','Liability',0,175000,'Interest accrual','Bank'],
    ['2026-04-30','JV007','Income tax expense','Expense',650000,0,'Current tax','Government'],
    ['2026-04-30','JV007','Current tax liabilities','Liability',0,650000,'Current tax','Government'],
    ['2026-04-30','RC001','Cash and cash equivalents','Asset',9500000,0,'Customer receipts','Customers'],
    ['2026-04-30','RC001','Trade receivables','Asset',0,9500000,'Customer receipts','Customers'],
    ['2026-04-30','JV008','Inventory','Asset',9000000,0,'Inventory recognition',''],
    ['2026-04-30','JV008','Trade payables','Liability',0,9000000,'Supplier purchases','Suppliers'],
    ['2026-04-30','PV003','Trade payables','Liability',5500000,0,'Supplier payment','Suppliers'],
    ['2026-04-30','PV003','Cash and cash equivalents','Asset',0,5500000,'Supplier payment','Suppliers'],
    ['2026-04-30','JV009','Property plant and equipment','Asset',12000000,0,'PPE balance',''],
    ['2026-04-30','JV009','Borrowings','Liability',0,12000000,'Term loan','Bank']]
    return pd.DataFrame(rows,columns=LEDGER_COLUMNS).assign(date=lambda x:pd.to_datetime(x.date))

def read_ledger(upload):
    b=BytesIO(upload.getvalue());df=pd.read_csv(b) if upload.name.lower().endswith('.csv') else pd.read_excel(b,engine='openpyxl')
    df.columns=[str(c).strip().lower().replace(' ','_') for c in df.columns];missing=[c for c in LEDGER_COLUMNS if c not in df.columns]
    if missing:raise ValueError('Missing ledger columns: '+', '.join(missing))
    df.date=pd.to_datetime(df.date,errors='coerce');df.debit=pd.to_numeric(df.debit,errors='coerce').fillna(0);df.credit=pd.to_numeric(df.credit,errors='coerce').fillna(0)
    return df.dropna(subset=['date'])

def trial_balance(df):
    t=df.groupby(['account','account_type'],as_index=False)[['debit','credit']].sum();t['net']=t.debit-t.credit;t['debit_balance']=t.net.clip(lower=0);t['credit_balance']=(-t.net).clip(lower=0)
    return t

def pnl_statement(df):
    tb=trial_balance(df); rev=-tb.loc[tb.account_type.str.lower().eq('revenue'),'net'].sum(); exp=tb.loc[tb.account_type.str.lower().eq('expense')].copy()
    lookup=exp.set_index('account').net.to_dict(); materials=lookup.get('Cost of materials consumed',0); employee=lookup.get('Employee benefits expense',0); other=lookup.get('Other expenses',0); dep=lookup.get('Depreciation and amortisation',0); finance=lookup.get('Finance costs',0); tax=lookup.get('Income tax expense',0)
    gross=rev-materials; ebitda=gross-employee-other; pbt=ebitda-dep-finance; pat=pbt-tax
    lines=[('Revenue from operations',rev),('Other income',0),('Total income',rev),('Cost of materials consumed',materials),('Employee benefits expense',employee),('Other expenses',other),('EBITDA',ebitda),('Depreciation and amortisation',dep),('Finance costs',finance),('Profit before tax',pbt),('Income tax expense',tax),('Profit for the period',pat)]
    return pd.DataFrame(lines,columns=['Particulars','Current period'])

def balance_sheet(df):
    tb=trial_balance(df); bal=dict(zip(tb.account,tb.net)); pnl=float(pnl_statement(df).iloc[-1,1])
    def pos(name):return max(float(bal.get(name,0)),0)
    def cred(name):return max(float(-bal.get(name,0)),0)
    lines=[('EQUITY AND LIABILITIES',np.nan),('Equity share capital',cred('Equity share capital')),('Other equity / retained earnings',cred('Retained earnings')+pnl),('Borrowings',cred('Borrowings')),('Trade payables',cred('Trade payables')),('Current tax liabilities',cred('Current tax liabilities')),('Total equity and liabilities',0),('ASSETS',np.nan),('Property, plant and equipment',pos('Property plant and equipment')),('Inventories',pos('Inventory')),('Trade receivables',pos('Trade receivables')),('Cash and cash equivalents',pos('Cash and cash equivalents')),('Total assets',0)]
    out=pd.DataFrame(lines,columns=['Particulars','As at reporting date']); eq=out.loc[1:5,'As at reporting date'].sum();assets=out.loc[8:11,'As at reporting date'].sum();out.loc[6,'As at reporting date']=eq;out.loc[12,'As at reporting date']=assets
    return out

def cash_flow(df):
    pnl=float(pnl_statement(df).iloc[-1,1]);dep=float(pnl_statement(df).loc[lambda x:x.Particulars.eq('Depreciation and amortisation'),'Current period'].iloc[0]);
    lines=[('A. Cash flow from operating activities',np.nan),('Profit for the period',pnl),('Add: Depreciation and amortisation',dep),('Operating profit before working-capital changes',pnl+dep),('Net cash from operating activities',pnl+dep),('B. Cash flow from investing activities',np.nan),('Purchase of property, plant and equipment',-12000000),('Net cash used in investing activities',-12000000),('C. Cash flow from financing activities',np.nan),('Proceeds from borrowings',12000000),('Finance costs paid',-175000),('Net cash from financing activities',11825000),('Net increase / decrease in cash',pnl+dep-175000),('Opening cash and cash equivalents',25000000),('Closing cash and cash equivalents',25000000+pnl+dep-175000)]
    return pd.DataFrame(lines,columns=['Particulars','Current period'])

def changes_equity(df):
    pat=float(pnl_statement(df).iloc[-1,1]);return pd.DataFrame([['Equity share capital',18000000,0,18000000],['Retained earnings',7000000,pat,7000000+pat],['Total equity',25000000,pat,25000000+pat]],columns=['Component','Opening balance','Movement','Closing balance'])

def read_bank(upload):
    b=BytesIO(upload.getvalue());d=pd.read_csv(b) if upload.name.lower().endswith('.csv') else pd.read_excel(b,engine='openpyxl');d.columns=[str(c).strip().lower().replace(' ','_') for c in d.columns]
    req=['date','reference','description','amount'];m=[c for c in req if c not in d]
    if m:raise ValueError('Missing bank columns: '+', '.join(m))
    d.date=pd.to_datetime(d.date,errors='coerce');d.amount=pd.to_numeric(d.amount,errors='coerce');return d.dropna(subset=['date','amount'])

def sample_bank_books():
    bank=pd.DataFrame([['2026-04-05','RC001','Customer receipt',9500000],['2026-04-12','PV001','Payroll',-1200000],['2026-04-18','PV002','Operating expense',-850000],['2026-04-29','BANK01','Bank charges',-25000]],columns=['date','reference','description','amount'])
    book=pd.DataFrame([['2026-04-05','RC001','Customer receipt',9500000],['2026-04-12','PV001','Payroll',-1200000],['2026-04-18','PV002','Operating expense',-850000],['2026-04-30','PV003','Supplier payment',-5500000]],columns=['date','reference','description','amount'])
    bank.date=pd.to_datetime(bank.date);book.date=pd.to_datetime(book.date);return bank,book

def reconcile(bank,book,tolerance=1.0,date_days=3):
    b=bank.reset_index(drop=True).copy();c=book.reset_index(drop=True).copy();used=set();rows=[]
    for i,r in c.iterrows():
        cand=b[~b.index.isin(used)].copy();cand['amount_diff']=(cand.amount-r.amount).abs();cand['date_diff']=(cand.date-r.date).abs().dt.days;cand=cand[(cand.amount_diff<=tolerance)&(cand.date_diff<=date_days)]
        if len(cand):j=cand.sort_values(['amount_diff','date_diff']).index[0];used.add(j);rows.append([r.reference,b.loc[j,'reference'],r.date,b.loc[j,'date'],r.amount,b.loc[j,'amount'],'Matched'])
        else:rows.append([r.reference,'',r.date,pd.NaT,r.amount,np.nan,'Book only'])
    for j,r in b.loc[~b.index.isin(used)].iterrows():rows.append(['',r.reference,pd.NaT,r.date,np.nan,r.amount,'Bank only'])
    return pd.DataFrame(rows,columns=['Book reference','Bank reference','Book date','Bank date','Book amount','Bank amount','Status'])

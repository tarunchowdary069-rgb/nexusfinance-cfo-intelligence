from io import BytesIO
import re
import numpy as np
import pandas as pd

ALIASES={
 'date':['date','transaction_date','posting_date','voucher_date'],
 'voucher_no':['voucher_no','voucher','voucher_number','document_no','reference','ref_no'],
 'account':['account','ledger','ledger_name','account_name','gl_account'],
 'account_type':['account_type','type','group','account_group','nature'],
 'debit':['debit','dr','debit_amount'],
 'credit':['credit','cr','credit_amount'],
 'description':['description','narration','particulars','memo'],
 'counterparty':['counterparty','party','customer_vendor','customer','vendor']}

def _clean(c): return re.sub(r'[^a-z0-9]+','_',str(c).strip().lower()).strip('_')
def _map_columns(df):
    df=df.copy();df.columns=[_clean(c) for c in df.columns]
    rename={}
    for target,names in ALIASES.items():
        for name in names:
            if name in df.columns: rename[name]=target;break
    return df.rename(columns=rename)

def inspect_workbook(upload):
    raw=upload.getvalue(); name=upload.name.lower(); result={}
    if name.endswith('.csv'):
        result['Raw_Data']=_map_columns(pd.read_csv(BytesIO(raw)))
    else:
        book=pd.ExcelFile(BytesIO(raw),engine='openpyxl')
        for sheet in book.sheet_names: result[sheet]=_map_columns(pd.read_excel(book,sheet_name=sheet))
    return result

def detect_sheet_type(df):
    cols=set(df.columns)
    if {'date','account','debit','credit'}.issubset(cols): return 'general_ledger'
    if {'date','reference','amount'}.issubset(cols): return 'bank_or_cashbook'
    if {'date','revenue','cogs','operating_expenses','cash','accounts_receivable','accounts_payable'}.issubset(cols): return 'management_finance'
    return 'unknown'

def normalize_ledger(df):
    x=_map_columns(df)
    required=['date','account','debit','credit'];missing=[c for c in required if c not in x]
    if missing: raise ValueError('Raw ledger is missing: '+', '.join(missing))
    defaults={'voucher_no':'AUTO','account_type':'Unmapped','description':'','counterparty':''}
    for c,v in defaults.items():
        if c not in x:x[c]=v
    x.date=pd.to_datetime(x.date,errors='coerce');x.debit=pd.to_numeric(x.debit,errors='coerce').fillna(0);x.credit=pd.to_numeric(x.credit,errors='coerce').fillna(0)
    x=x.dropna(subset=['date','account'])
    if (x[['debit','credit']]<0).any().any():raise ValueError('Debit and credit fields must not contain negative values.')
    return x[['date','voucher_no','account','account_type','debit','credit','description','counterparty']]

def account_mapping_table(ledger):
    accounts=ledger[['account','account_type']].drop_duplicates().sort_values('account').copy()
    known={'sales':'Revenue','revenue':'Revenue','service income':'Revenue','cash':'Asset','bank':'Asset','receivable':'Asset','inventory':'Asset','property':'Asset','equipment':'Asset','payable':'Liability','loan':'Liability','borrowings':'Liability','capital':'Equity','retained':'Equity','expense':'Expense','cost':'Expense','salary':'Expense','wages':'Expense','depreciation':'Expense','tax':'Expense','interest':'Expense'}
    def infer(row):
        if str(row.account_type).lower() not in ('','nan','unmapped'):return row.account_type
        a=str(row.account).lower()
        for key,value in known.items():
            if key in a:return value
        return 'Unmapped'
    accounts['mapped_type']=accounts.apply(infer,axis=1)
    return accounts

def apply_mapping(ledger,mapping):
    x=ledger.drop(columns=['account_type']).merge(mapping[['account','mapped_type']],on='account',how='left').rename(columns={'mapped_type':'account_type'})
    return x

def management_from_ledger(ledger):
    x=ledger.copy();x['month']=x.date.dt.to_period('M').dt.to_timestamp();x['net']=x.debit-x.credit
    def series(kind,accounts=None):
        z=x[x.account_type.str.lower().eq(kind.lower())]
        if accounts:z=z[z.account.str.lower().str.contains(accounts,regex=True)]
        return z.groupby('month').net.sum()
    months=pd.date_range(x.month.min(),x.month.max(),freq='MS');out=pd.DataFrame({'date':months})
    rev=(-series('Revenue')).reindex(months,fill_value=0);exp=series('Expense').reindex(months,fill_value=0)
    cogs=series('Expense','cost|materials|purchase').reindex(months,fill_value=0);opex=(exp-cogs).clip(lower=0)
    assets=series('Asset').reindex(months,fill_value=0).cumsum();cash=x[x.account.str.lower().str.contains('cash|bank')].groupby('month').net.sum().reindex(months,fill_value=0).cumsum()
    ar=x[x.account.str.lower().str.contains('receivable|debtor')].groupby('month').net.sum().reindex(months,fill_value=0).cumsum()
    ap=(-x[x.account.str.lower().str.contains('payable|creditor')].groupby('month').net.sum()).reindex(months,fill_value=0).cumsum()
    out['revenue']=rev.values;out['cogs']=cogs.values;out['operating_expenses']=opex.values;out['cash']=cash.values;out['accounts_receivable']=ar.values;out['accounts_payable']=ap.values;out['inventory']=x[x.account.str.lower().str.contains('inventory|stock')].groupby('month').net.sum().reindex(months,fill_value=0).cumsum().values
    return out

def build_excel_package(ledger, statements, reconciliation=None):
    output=BytesIO()
    with pd.ExcelWriter(output,engine='openpyxl') as w:
        ledger.to_excel(w,sheet_name='Normalized Ledger',index=False)
        for name,df in statements.items(): df.to_excel(w,sheet_name=name[:31],index=False)
        if reconciliation is not None: reconciliation.to_excel(w,sheet_name='Reconciliation',index=False)
    output.seek(0);return output.getvalue()

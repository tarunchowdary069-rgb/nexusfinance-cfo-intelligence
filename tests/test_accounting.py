from app.accounting_engine import sample_ledger,trial_balance,pnl_statement,balance_sheet,sample_bank_books,reconcile
def test_statements_balance():
 d=sample_ledger();tb=trial_balance(d);assert round(tb.debit.sum(),2)==round(tb.credit.sum(),2);assert pnl_statement(d).iloc[-1,1]>0;bs=balance_sheet(d);assert bs.iloc[-1,1]>0
def test_bank_reconciliation():
 bank,book=sample_bank_books();r=reconcile(bank,book);assert (r.Status=='Matched').sum()==3 and (r.Status=='Bank only').sum()==1 and (r.Status=='Book only').sum()==1

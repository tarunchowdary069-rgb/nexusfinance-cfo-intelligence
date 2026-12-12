from app.accounting_engine import sample_ledger
from app.unified_import import normalize_ledger,account_mapping_table,apply_mapping,management_from_ledger,build_excel_package
from app.accounting_engine import pnl_statement,trial_balance
def test_one_file_pipeline():
 raw=sample_ledger();ledger=normalize_ledger(raw);mapping=account_mapping_table(ledger).rename(columns={'account_type':'original'});mapped=apply_mapping(ledger,mapping);tb=trial_balance(mapped);mgmt=management_from_ledger(mapped);assert abs(tb.debit.sum()-tb.credit.sum())<1 and len(pnl_statement(mapped))>5 and len(mgmt)>0
def test_excel_pack():
 ledger=sample_ledger();blob=build_excel_package(ledger,{'Trial Balance':trial_balance(ledger)});assert len(blob)>1000

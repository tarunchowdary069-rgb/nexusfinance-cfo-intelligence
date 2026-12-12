from app.data import load_kpis, budget_data

def test_kpis_are_complete_and_sorted():
    df=load_kpis()
    assert len(df)>=6
    assert df.period.is_monotonic_increasing
    assert (df[["revenue","expenses","cash_balance"]]>0).all().all()

def test_budget_variance_reconciles():
    df=budget_data()
    assert (df["Actual"]-df["Budget"]==df["Variance"]).all()

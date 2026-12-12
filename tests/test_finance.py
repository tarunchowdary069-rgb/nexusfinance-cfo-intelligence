def npv(rate, cashflows):
    return sum(cf/((1+rate)**i) for i,cf in enumerate(cashflows))

def test_npv_known_case():
    assert round(npv(.10,[-1000,600,600]),2)==41.32

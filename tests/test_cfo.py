from app.cfo_engine import sample_finance_data,kpis,forecast_frame,actions
from app.market_live import regimes,empirical_risk
def test_cfo():
 x=kpis(sample_finance_data());assert len(forecast_frame(x,12))==48 and len(actions(x))
def test_market():
 assert len(regimes([100,101,102,101,100,103,104,102]))>=2 and 0<=empirical_risk(range(100,160),5)['profit']<=1

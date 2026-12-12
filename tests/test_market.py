import numpy as np
import pandas as pd
from app.market_data import features, rule_signal

def test_market_feature_pipeline():
    idx=pd.date_range('2024-01-01',periods=120,freq='B')
    df=pd.DataFrame({'Close':np.linspace(100,160,120),'Open':100,'High':161,'Low':99,'Volume':1000},index=idx)
    out=features(df)
    assert {'sma20','sma50','momentum20','volatility20','rsi14','future_20d_return'}.issubset(out.columns)
    score,label=rule_signal(out.iloc[-1])
    assert -5<=score<=5 and label in {'BULLISH RESEARCH SIGNAL','BEARISH RESEARCH SIGNAL','NEUTRAL / WAIT'}

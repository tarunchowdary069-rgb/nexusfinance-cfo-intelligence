from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'data'/'signals.db'
COMPANIES={
 'Apple':'AAPL','Alphabet (Google)':'GOOGL','NVIDIA':'NVDA','Amazon':'AMZN',
 'Microsoft':'MSFT','Meta':'META','Tesla':'TSLA','Samsung Electronics':'005930.KS'
}

def get_prices(ticker, period='5y'):
    import yfinance as yf
    df=yf.download(ticker,period=period,interval='1d',auto_adjust=True,progress=False,threads=False)
    if df.empty: raise ValueError(f'No market data returned for {ticker}.')
    if isinstance(df.columns,pd.MultiIndex): df.columns=df.columns.get_level_values(0)
    return df.dropna(subset=['Close']).copy()

def features(df):
    x=df.copy(); c=x['Close']
    x['return_1d']=c.pct_change(); x['sma20']=c.rolling(20).mean(); x['sma50']=c.rolling(50).mean()
    x['momentum20']=c.pct_change(20); x['volatility20']=x['return_1d'].rolling(20).std()*np.sqrt(252)
    delta=c.diff(); gain=delta.clip(lower=0).rolling(14).mean(); loss=(-delta.clip(upper=0)).rolling(14).mean()
    rs=gain/loss.replace(0,np.nan)
    fallback=pd.Series(np.where(gain>0,100,50),index=x.index)
    x['rsi14']=(100-(100/(1+rs))).fillna(fallback)
    x['future_20d_return']=c.shift(-20)/c-1
    return x.dropna(subset=['sma20','sma50','momentum20','volatility20','rsi14'])

def fundamentals(ticker):
    import yfinance as yf
    t=yf.Ticker(ticker); info=t.fast_info
    income=t.quarterly_income_stmt
    def row(names):
        for n in names:
            if n in income.index and len(income.loc[n].dropna()): return float(income.loc[n].dropna().iloc[0])
        return np.nan
    return {'price':float(info.get('last_price',np.nan)),'market_cap':float(info.get('market_cap',np.nan)),
            'revenue':row(['Total Revenue','Operating Revenue']),'net_income':row(['Net Income','Net Income Common Stockholders'])}

def rule_signal(latest):
    score=0
    score += 1 if latest.Close>latest.sma20 else -1
    score += 1 if latest.sma20>latest.sma50 else -1
    score += 1 if latest.momentum20>0 else -1
    score += 1 if latest.rsi14<70 else -1
    score += 1 if latest.volatility20<.45 else -1
    label='BULLISH RESEARCH SIGNAL' if score>=3 else 'BEARISH RESEARCH SIGNAL' if score<=-3 else 'NEUTRAL / WAIT'
    return score,label

def walk_forward(df):
    z=features(df).dropna(subset=['future_20d_return']).copy()
    z['score']=((z.Close>z.sma20).astype(int)*2-1)+((z.sma20>z.sma50).astype(int)*2-1)+((z.momentum20>0).astype(int)*2-1)+((z.rsi14<70).astype(int)*2-1)+((z.volatility20<.45).astype(int)*2-1)
    z['prediction']=np.where(z.score>=3,1,np.where(z.score<=-3,-1,0))
    z['correct']=np.where(z.prediction==0,np.nan,(np.sign(z.future_20d_return)==z.prediction))
    opportunities=z[z.prediction!=0]
    return {'opportunities':int(len(opportunities)),'accuracy':float(opportunities.correct.mean()) if len(opportunities) else np.nan,
            'avg_forward_return':float((opportunities.future_20d_return*opportunities.prediction).mean()) if len(opportunities) else np.nan,
            'data':z}

def record_signal(ticker,company,score,label,price):
    DB.parent.mkdir(exist_ok=True)
    with sqlite3.connect(DB) as con:
        con.execute('CREATE TABLE IF NOT EXISTS signals (timestamp TEXT,ticker TEXT,company TEXT,score INTEGER,label TEXT,price REAL)')
        con.execute("INSERT INTO signals VALUES(datetime('now'),?,?,?,?,?)",(ticker,company,int(score),label,float(price)))

def signal_history():
    if not DB.exists(): return pd.DataFrame(columns=['timestamp','ticker','company','score','label','price'])
    with sqlite3.connect(DB) as con: return pd.read_sql_query('SELECT * FROM signals ORDER BY timestamp DESC',con)

import numpy as np,pandas as pd
MAJOR={'Apple':'AAPL','Alphabet':'GOOGL','NVIDIA':'NVDA','Amazon':'AMZN','Microsoft':'MSFT','Meta':'META','Tesla':'TSLA','Samsung':'005930.KS','Reliance':'RELIANCE.NS','TCS':'TCS.NS','Infosys':'INFY.NS'}
def bulk_snapshot(ts):
 import yfinance as yf
 d=yf.download(ts,period='5d',interval='5m',auto_adjust=True,group_by='ticker',progress=False,threads=True,timeout=15);rows=[]
 for t in ts:
  try:
   f=d[t] if isinstance(d.columns,pd.MultiIndex) and t in d.columns.get_level_values(0) else d;c=f.Close.dropna()
   if len(c)<2:
    rows.append([t,float(c.iloc[-1]) if len(c)==1 else np.nan,np.nan,np.nan,c.index[-1] if len(c) else pd.NaT])
   else:
    rows.append([t,float(c.iloc[-1]),float(c.iloc[-1]/c.iloc[-2]-1),float(c.iloc[-1]/c.iloc[0]-1),c.index[-1]])
  except Exception:rows.append([t,np.nan,np.nan,np.nan,pd.NaT])
 return pd.DataFrame(rows,columns=['Ticker','Price','Last bar %','Period %','Timestamp'])
def regimes(close,min_move=.002):
 s=pd.Series(close).dropna().astype(float);di=np.sign(s.pct_change().fillna(0)).replace(0,np.nan).ffill().fillna(0);groups=(di!=di.shift()).cumsum();rows=[]
 for _,g in pd.DataFrame({'price':s,'direction':di}).groupby(groups):
  if len(g)<2 or g.direction.iloc[0]==0:continue
  a,b=float(g.price.iloc[0]),float(g.price.iloc[-1]);r=b/a-1
  if abs(r)>=min_move:rows.append([g.index[0],g.index[-1],'Increase' if r>0 else 'Decrease',a,b,r,len(g)])
 return pd.DataFrame(rows,columns=['Start','End','Regime','Initial point','End point','Move %','Bars'])
def empirical_risk(close,h=20):
 s=pd.Series(close).dropna().astype(float);x=(s.shift(-h)/s-1).dropna()
 return {'profit':float((x>0).mean()),'loss':float((x<=0).mean()),'median':float(x.median()),'var95':float(x.quantile(.05)),'samples':len(x)} if len(x) else dict.fromkeys(['profit','loss','median','var95'],np.nan)|{'samples':0}

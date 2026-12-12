from io import BytesIO
import numpy as np, pandas as pd
REQ=['date','revenue','cogs','operating_expenses','cash','accounts_receivable','accounts_payable']; OPT=['budget_revenue','budget_expenses','inventory','debt','headcount']
def sample_finance_data(n=36):
 r=np.random.default_rng(42);d=pd.date_range(end=pd.Timestamp.today().normalize(),periods=n,freq='MS');t=np.linspace(7.5e6,12.4e6,n);s=1+.08*np.sin(np.arange(n)*2*np.pi/12);rev=t*s*r.normal(1,.025,n);c=rev*r.normal(.57,.018,n);o=np.linspace(2.15e6,2.95e6,n)*r.normal(1,.025,n);cash=np.maximum(3e6,np.cumsum((rev-c-o)*.33)+7e6)
 return pd.DataFrame({'date':d,'revenue':rev,'cogs':c,'operating_expenses':o,'cash':cash,'accounts_receivable':rev*r.normal(.16,.01,n),'accounts_payable':c*r.normal(.13,.01,n),'budget_revenue':t*s*.98,'budget_expenses':o*.97,'inventory':c*r.normal(.19,.012,n),'debt':np.linspace(11e6,8e6,n),'headcount':np.linspace(640,785,n).round()})
def read_finance_file(u):
 b=BytesIO(u.getvalue());df=pd.read_csv(b) if u.name.lower().endswith('.csv') else pd.read_excel(b,engine='openpyxl');df.columns=[str(c).strip().lower().replace(' ','_') for c in df];m=[c for c in REQ if c not in df]
 if m: raise ValueError('Missing required columns: '+', '.join(m))
 df.date=pd.to_datetime(df.date,errors='coerce');df=df.dropna(subset=['date']).sort_values('date')
 for c in set(REQ+OPT)&set(df.columns)-{'date'}:df[c]=pd.to_numeric(df[c],errors='coerce')
 if df.empty:raise ValueError('No valid dated records were found.')
 return df
def kpis(df):
 x=df.copy()
 x['gross_profit']=x.revenue-x.cogs
 x['ebitda']=x.gross_profit-x.operating_expenses
 x['gross_margin']=np.divide(x.gross_profit, x.revenue, out=np.zeros(len(x), dtype=float), where=x.revenue.to_numpy()!=0)
 x['ebitda_margin']=np.divide(x.ebitda, x.revenue, out=np.zeros(len(x), dtype=float), where=x.revenue.to_numpy()!=0)
 x['dso']=np.divide(x.accounts_receivable, x.revenue, out=np.zeros(len(x), dtype=float), where=x.revenue.to_numpy()!=0)*30
 x['dpo']=np.divide(x.accounts_payable, x.cogs, out=np.zeros(len(x), dtype=float), where=x.cogs.to_numpy()!=0)*30
 if 'inventory' in x:
     inventory_days=np.divide(x.inventory, x.cogs, out=np.zeros(len(x), dtype=float), where=x.cogs.to_numpy()!=0)*30
 else:
     inventory_days=np.zeros(len(x), dtype=float)
 x['cash_conversion']=x.dso-x.dpo+inventory_days
 return x.replace([np.inf,-np.inf],np.nan)
def forecast_frame(df,h=12):
 out=[];last=df.date.max()
 for metric in ['revenue','cogs','operating_expenses','cash']:
  y=df[metric].dropna().values.astype(float);n=len(y)
  if n<6:raise ValueError('At least 6 periods are required for forecasting.')
  t=np.arange(n);slope,intercept=np.polyfit(t,y,1);res=y-(intercept+slope*t);season=np.array([res[i::12].mean() if n>=24 and len(res[i::12]) else 0 for i in range(12)]);fut=np.arange(n,n+h);pred=intercept+slope*fut+season[fut%12];sig=np.std(res,ddof=2)
  out.append(pd.DataFrame({'date':pd.date_range(last+pd.offsets.MonthBegin(1),periods=h,freq='MS'),'metric':metric,'forecast':pred,'lower_80':pred-1.282*sig,'upper_80':pred+1.282*sig}))
 return pd.concat(out,ignore_index=True)
def actions(df):
 x=kpis(df);a=x.iloc[-1];p=x.iloc[-min(4,len(x))];z=[];g=a.revenue/p.revenue-1
 if g<.03:z.append(('Revenue acceleration','High',f'Revenue grew {g:.1%}. Review pricing, retention and segment pipeline; assign a 90-day target.'))
 if a.gross_margin<.35:z.append(('Gross-margin recovery','High',f'Gross margin is {a.gross_margin:.1%}. Renegotiate suppliers and analyse product/customer contribution.'))
 if a.dso>45:z.append(('Receivables collection','High',f'DSO is {a.dso:.0f} days. Segment overdue accounts and run weekly collection reviews.'))
 if a.cash_conversion>55:z.append(('Working-capital release','Medium',f'Cash conversion is {a.cash_conversion:.0f} days. Reduce slow inventory and align payment terms.'))
 if a.ebitda_margin<.12:z.append(('Operating-cost reset','High',f'EBITDA margin is {a.ebitda_margin:.1%}. Apply zero-based review to discretionary spend.'))
 if 'budget_revenue' in x and a.revenue<a.budget_revenue:z.append(('Close revenue-plan gap','High',f'Revenue is {a.revenue/a.budget_revenue-1:.1%} versus budget. Build account-level recovery scenarios.'))
 return z or [('Protect current performance','Medium','KPIs are within default thresholds. Stress-test downside scenarios and preserve liquidity.')]

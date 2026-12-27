import numpy as np
import pandas as pd
import sqlite3
from pathlib import Path

DIVISIONS=['Technology','Consumer Products','Financial Services','Distribution','Professional Services']

def generate(seed=42,n=50000):
    if n<180: raise ValueError('At least 180 transactions required')
    rng=np.random.default_rng(seed)
    month=np.arange(n)%36; rng.shuffle(month)
    year=month//12
    d=pd.DataFrame({'id':np.arange(1,n+1),'month':pd.period_range('2023-01',periods=36,freq='M').astype(str).to_numpy()[month],'year':year+2023,'division':rng.choice(DIVISIONS,n),'region':rng.choice(['North','South','East','West','Central','International'],n),'revenue':rng.lognormal(10,0.8,n)})
    for y,target in enumerate([120e7,145e7,180e7]):
        mask=year==y; d.loc[mask,'revenue']*=target/d.loc[mask,'revenue'].sum()
    d['cogs']=d.revenue*(.48+.045*year+rng.uniform(-.08,.08,n))
    d['variable_opex']=d.revenue*.12
    d['fixed_opex']=d.revenue*(.20+.005*year)
    d['depreciation']=d.revenue*.025
    d['interest']=d.revenue*.015
    d['budget_revenue']=d.revenue/(1+rng.uniform(-.15,.15,n))
    d['budget_cost']=d.budget_revenue*.80
    return d

def validate(d):
    if d.empty or d.id.duplicated().any() or d.isna().any().any(): raise ValueError('Empty, duplicate or missing records')
    cols=['revenue','cogs','variable_opex','fixed_opex','depreciation','interest','budget_revenue','budget_cost']
    if not np.isfinite(d[cols]).all().all() or (d[cols]<0).any().any(): raise ValueError('Invalid financial amounts')

def metrics(d,by='year'):
    cols=['revenue','cogs','variable_opex','fixed_opex','depreciation','interest','budget_revenue','budget_cost']
    x=d.groupby(by)[cols].sum().reset_index()
    x['gross_profit']=x.revenue-x.cogs
    x['operating_cost']=x.cogs+x.variable_opex+x.fixed_opex
    x['ebitda']=x.revenue-x.operating_cost
    x['ebit']=x.ebitda-x.depreciation
    x['pretax_profit']=x.ebit-x.interest
    x['net_profit']=x.pretax_profit-x.pretax_profit.clip(lower=0)*.25
    x['ebitda_margin']=x.ebitda/x.revenue.replace(0,np.nan)
    x['revenue_variance']=x.revenue-x.budget_revenue
    x['cost_variance']=x.budget_cost-x.operating_cost
    x['contribution']=x.revenue-x.cogs-x.variable_opex
    ratio=x.contribution/x.revenue.replace(0,np.nan)
    x['break_even_revenue']=x.fixed_opex/ratio.where(ratio>0)
    return x

def scenario(d,growth=0,cost_inflation=0):
    if growth<=-1 or cost_inflation<=-1: raise ValueError('Invalid scenario')
    r=d.revenue.sum()*(1+growth)
    variable=(d.cogs+d.variable_opex).sum()*(1+growth)*(1+cost_inflation)
    fixed=d.fixed_opex.sum()*(1+cost_inflation)
    return {'revenue':r,'ebitda':r-variable-fixed,'margin':(r-variable-fixed)/r}

def forecast(d,months=6):
    x=metrics(d,'month'); t=np.arange(len(x)); future=np.arange(len(x),len(x)+months)
    out=pd.DataFrame({'month':pd.period_range(pd.Period(x.month.iloc[-1])+1,periods=months,freq='M').astype(str)})
    for col in ['revenue','operating_cost']:
        out[col]=np.maximum(0,np.polyval(np.polyfit(t,x[col],1),future))
    out['ebitda']=out.revenue-out.operating_cost
    return out

def build(path='data/finsight.db'):
    d=generate(); validate(d); Path(path).parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(path) as c:
        d.to_sql('transactions',c,if_exists='replace',index=False)
        c.execute('CREATE UNIQUE INDEX transaction_id ON transactions(id)')
    return d

if __name__=='__main__':
    print(metrics(build()).to_string(index=False))

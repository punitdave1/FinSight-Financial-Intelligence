import numpy as np
import pytest
from src.engine import generate,validate,metrics,scenario,forecast,build

def test_data():
 d=generate();validate(d);assert len(d)==50000;assert d.id.is_unique

def test_targets():
 x=metrics(generate());assert np.allclose(x.revenue,[120e7,145e7,180e7]);assert x.ebitda_margin.iloc[-1]<x.ebitda_margin.iloc[0]

def test_identity():
 x=metrics(generate());assert np.allclose(x.ebitda,x.revenue-x.operating_cost)

def test_duplicate():
 d=generate(42,180);d.loc[1,'id']=d.loc[0,'id']
 with pytest.raises(ValueError):validate(d)

def test_scenario():
 d=generate();assert np.isclose(scenario(d)['ebitda'],metrics(d).ebitda.sum());assert scenario(d,0,.1)['ebitda']<scenario(d)['ebitda']

def test_forecast():
 x=forecast(generate());assert len(x)==6;assert np.isfinite(x.ebitda).all()

def test_database(tmp_path):
 import sqlite3
 p=tmp_path/'test.db';build(p)
 with sqlite3.connect(p) as c:assert c.execute('select count(*) from transactions').fetchone()[0]==50000

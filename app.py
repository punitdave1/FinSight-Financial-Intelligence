import streamlit as st
from src.engine import generate,validate,metrics,scenario,forecast
st.set_page_config(page_title='FinSight',layout='wide')
st.title('FinSight | Financial Intelligence')
st.caption('Synthetic management reporting • INR')
@st.cache_data
def load():
    d=generate();validate(d);return d
d=load()
divisions=st.sidebar.multiselect('Divisions',sorted(d.division.unique()),default=sorted(d.division.unique()))
if not divisions: st.stop()
d=d[d.division.isin(divisions)]
annual=metrics(d); latest=annual.iloc[-1]
a,b,c=st.columns(3)
a.metric('Revenue (INR Cr)',f'{latest.revenue/1e7:.2f}')
b.metric('EBITDA (INR Cr)',f'{latest.ebitda/1e7:.2f}')
c.metric('EBITDA margin',f'{latest.ebitda_margin:.1%}')
st.bar_chart(annual.set_index('year')[['revenue','ebitda']]/1e7)
st.subheader('Division profitability and budget variances')
st.dataframe(metrics(d,'division'))
st.line_chart(metrics(d,'month').set_index('month')[['revenue','ebitda']]/1e7)
st.subheader('Six-month trend forecast')
st.dataframe(forecast(d))
g=st.slider('Revenue change %',-30,30,0)
i=st.slider('Cost inflation %',-20,30,0)
st.write(scenario(d[d.year==latest.year],g/100,i/100))
st.download_button('Export transactions',d.to_csv(index=False),'transactions.csv','text/csv')

from datetime import date, timedelta
from pathlib import Path
import pandas as pd
import requests
import streamlit as st
import plotly.express as px
from train_model import train

st.set_page_config(page_title='Air Quality Lab', page_icon='🌿', layout='wide')
CITIES = {'Bengaluru':(12.97,77.59),'Hubballi':(15.36,75.12),'Delhi':(28.61,77.21),'Mumbai':(19.08,72.88)}

@st.cache_data(ttl=3600)
def fetch(city):
    lat,lon=CITIES[city]
    end=date.today()-timedelta(days=2)
    response=requests.get('https://air-quality-api.open-meteo.com/v1/air-quality',params={'latitude':lat,'longitude':lon,'hourly':'pm2_5,pm10','start_date':str(end-timedelta(days=89)),'end_date':str(end),'timezone':'Asia/Kolkata'},timeout=25)
    response.raise_for_status()
    d=pd.DataFrame(response.json()['hourly'])
    d['date']=pd.to_datetime(d.pop('time')).dt.normalize()
    return d.groupby('date',as_index=False)[['pm2_5','pm10']].mean()

st.title('Air Quality Monitoring & Prediction')
st.caption('Historical particulate matter analysis • Random Forest regression • Next-day estimate')
mode=st.sidebar.radio('Data source',['Offline demo (synthetic)','Open-Meteo historical estimates','Upload daily CSV'])
try:
    if mode.startswith('Offline'):
        df=pd.read_csv(Path(__file__).parent/'data'/'demo.csv')
        st.warning('Synthetic demonstration data only. Results do not describe actual air quality.')
    elif mode.startswith('Open'):
        city=st.sidebar.selectbox('City',list(CITIES))
        df=fetch(city)
        st.info(f'{city}: Open-Meteo / CAMS modeled historical estimates, not station observations. Latest available date may lag today.')
    else:
        upload=st.sidebar.file_uploader('CSV: date, pm2_5, pm10',type='csv')
        if upload is None: st.stop()
        df=pd.read_csv(upload)
    df['date']=pd.to_datetime(df['date']).dt.normalize()
    for c in ['pm2_5','pm10']:
        df[c]=pd.to_numeric(df[c],errors='coerce').where(lambda x:x>=0)
    df=df.groupby('date',as_index=False)[['pm2_5','pm10']].mean().sort_values('date')
    prediction,metrics,comparison=train(df)
except Exception as exc:
    st.error(f'Unable to load or train: {exc}. Try offline demo or a valid CSV.')
    st.stop()
latest=df.iloc[-1]
a,b,c=st.columns(3)
a.metric('Latest PM2.5',f'{latest.pm2_5:.1f} µg/m³')
b.metric('Latest PM10',f'{latest.pm10:.1f} µg/m³')
c.metric('Next-day PM2.5 estimate',f'{prediction:.1f} µg/m³')
st.caption(f'Latest data: {latest.date.date()} | Prediction date: {(latest.date+pd.Timedelta(days=1)).date()}')
st.subheader('Historical trends')
st.plotly_chart(px.line(df,x='date',y=['pm2_5','pm10'],labels={'value':'µg/m³','date':'Date'}),use_container_width=True)
st.subheader('Model evaluation — chronological 80/20 split')
for col,(name,value) in zip(st.columns(4),metrics.items()): col.metric(name,f'{value:.2f}')
st.caption('MAE and RMSE are in µg/m³. Baseline predicts tomorrow equals today. Lower error is better; R² can be negative.')
st.plotly_chart(px.line(comparison,labels={'value':'PM2.5 (µg/m³)','index':'Target date'}),use_container_width=True)
st.subheader('Daily data')
st.dataframe(df,use_container_width=True)
st.download_button('Download daily CSV',df.to_csv(index=False),'air_quality.csv','text/csv')
st.caption('Educational prototype, not a health advisory. PM2.5 concentration is not an official AQI score. No official AQI is calculated.')

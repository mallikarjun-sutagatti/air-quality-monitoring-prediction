# Air Quality Monitoring & Prediction System
Educational Python/Streamlit prototype for daily PM2.5 and PM10 analysis and next-day PM2.5 regression.

## Run on Windows
Open this folder in VS Code. In Terminal > New Terminal (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Open http://localhost:8501 if the browser does not open automatically. Ctrl+C stops the server.

## Data
Default offline CSV is explicitly synthetic, generated for demonstration, not real measurements. Select Open-Meteo historical estimates to request 90 days of modeled air quality from Open-Meteo/CAMS (internet required; API availability not guaranteed). Attribution: https://open-meteo.com/en/docs/air-quality-api . Check provider terms before redistributing data. Alternatively upload daily CSV with date, pm2_5, pm10 (µg/m³).

## Method
Random Forest uses today's PM2.5 and PM10, two previous PM2.5 values and a trailing three-day average to predict next day's PM2.5. Missing daily values are excluded, not interpolated. Chronological 80/20 evaluation compares against persistence; final model refits on all labeled samples. MAE, RMSE and R² describe held-out performance, not guaranteed future accuracy. This is not an official AQI calculator or health advisory.

## Authorship
Initial implementation generated with ChatGPT. Before publishing, study the code, test it, make your own improvements, and describe your contributions accurately. Do not present this as an undergraduate project completed in the past.

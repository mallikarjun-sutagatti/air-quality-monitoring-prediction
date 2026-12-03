"""Train and evaluate a one-day-ahead PM2.5 regression model."""
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

FEATURES = ['pm2_5', 'pm10', 'lag1', 'lag2', 'mean3']

def train(df):
    d = df.sort_values('date').set_index('date').asfreq('D').copy()
    d['lag1'] = d.pm2_5.shift(1)
    d['lag2'] = d.pm2_5.shift(2)
    d['mean3'] = d.pm2_5.rolling(3).mean()
    d['target'] = d.pm2_5.shift(-1)
    latest = d.iloc[[-1]][FEATURES]
    if latest.isna().any().any():
        raise ValueError('The latest three days must contain complete measurements.')
    samples = d.dropna(subset=FEATURES+['target'])
    if len(samples)<30:
        raise ValueError('At least 30 complete training examples are required.')
    split = int(len(samples)*.8)
    a,b = samples.iloc[:split],samples.iloc[split:]
    model = RandomForestRegressor(n_estimators=100, random_state=42, min_samples_leaf=2, n_jobs=1)
    model.fit(a[FEATURES],a.target)
    pred = model.predict(b[FEATURES])
    metrics = {'MAE':mean_absolute_error(b.target,pred),'RMSE':mean_squared_error(b.target,pred)**.5,'R²':r2_score(b.target,pred),'Baseline MAE':mean_absolute_error(b.target,b.pm2_5)}
    comparison = pd.DataFrame({'Actual':b.target.to_numpy(),'Predicted':pred},index=b.index+pd.Timedelta(days=1))
    model.fit(samples[FEATURES],samples.target)
    return float(model.predict(latest)[0]), metrics, comparison

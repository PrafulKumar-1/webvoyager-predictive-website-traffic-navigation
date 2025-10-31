import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error
import matplotlib.pyplot as plt
import seaborn as sns
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.stattools import adfuller

# Generate synthetic website traffic data
np.random.seed(42)
dates = pd.date_range(start='2020-01-01', end='2023-12-31', freq='W')
traffic = np.random.randint(1000, 5000, size=len(dates))
# Add a trend
trend = np.linspace(0, 2000, len(dates))
traffic = traffic + trend
# Add seasonality
seasonal = 1000 * np.sin(np.linspace(0, 10 * np.pi, len(dates)))
traffic = traffic + seasonal
# Create a Pandas DataFrame
data = pd.DataFrame({'date': dates, 'traffic': traffic})
data.set_index('date', inplace=True)

# Simulate social media data (correlation with traffic)
social_media = np.random.randint(50, 500, size=len(dates)) + traffic / 10
data['social_media'] = social_media

# Exploratory Data Analysis (EDA)
# Time series decomposition
decomposition = seasonal_decompose(data['traffic'], model='additive', period=52) # Assuming yearly seasonality
# Stationarity test (Augmented Dickey-Fuller test)
adf_result = adfuller(data['traffic'])

# Feature Engineering
data['lag_1'] = data['traffic'].shift(1)
data['lag_4'] = data['traffic'].shift(4)
data.fillna(data.mean(), inplace=True) # Handle NaN values from shifting

# Split data into training and testing sets
train_data, test_data = train_test_split(data, test_size=0.2, shuffle=False)

# ARIMA Model
# Identify optimal p, d, q values using ACF and PACF plots (example values used)
# plot_acf(train_data['traffic'], lags=40)
# plot_pacf(train_data['traffic'], lags=40)
# plt.show() #Uncomment to view plots and determine parameters

p, d, q = 5, 1, 0 # Example values, tune based on ACF/PACF plots
arima_model = ARIMA(train_data['traffic'], order=(p, d, q))
arima_fit = arima_model.fit()

# Linear Regression Model (using social media as a feature)
X_train = train_data[['social_media', 'lag_1', 'lag_4']]
y_train = train_data['traffic']
X_test = test_data[['social_media', 'lag_1', 'lag_4']]
y_test = test_data['traffic']

linear_model = LinearRegression()
linear_model.fit(X_train, y_train)

# Predictions
arima_predictions = arima_fit.predict(start=len(train_data), end=len(data)-1, typ='levels')
linear_predictions = linear_model.predict(X_test)

# Evaluate Models
arima_rmse = np.sqrt(mean_squared_error(test_data['traffic'], arima_predictions))
linear_rmse = np.sqrt(mean_squared_error(test_data['traffic'], linear_predictions))

# Combine predictions (simple averaging)
combined_predictions = (arima_predictions + linear_predictions) / 2

# Evaluate combined model
combined_rmse = np.sqrt(mean_squared_error(test_data['traffic'], combined_predictions))

# Print Results
print(f"ARIMA RMSE: {arima_rmse}")
print(f"Linear Regression RMSE: {linear_rmse}")
print(f"Combined Model RMSE: {combined_rmse}")

# Future forecasting (next quarter - 13 weeks)
future_dates = pd.date_range(start=data.index[-1] + pd.Timedelta(weeks=1), periods=13, freq='W')
# Simple extrapolation for social media (replace with a more sophisticated forecast if available)
future_social_media = np.linspace(data['social_media'].iloc[-1], data['social_media'].iloc[-1] * 1.1, 13) # 10% increase
future_lag1 = data['traffic'].iloc[-1]
future_lag4 = data['traffic'].iloc[-4]
future_data = pd.DataFrame({'social_media': future_social_media, 'lag_1': future_lag1, 'lag_4': future_lag4}, index=future_dates)

future_linear_predictions = linear_model.predict(future_data[['social_media', 'lag_1', 'lag_4']])

# Plotting
plt.figure(figsize=(12, 6))
plt.plot(data['traffic'], label='Historical Traffic')
plt.plot(test_data.index, combined_predictions, label='Combined Predictions', color='green')
plt.plot(future_dates, future_linear_predictions, label='Future Forecast', color='red')
plt.xlabel('Date')
plt.ylabel('Website Traffic')
plt.title('Website Traffic Forecasting')
plt.legend()
plt.show()
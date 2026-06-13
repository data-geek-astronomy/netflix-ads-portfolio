"""
Netflix Ad Inventory Forecasting Model
Uses Facebook Prophet for time series forecasting of ad inventory demand
"""

import pandas as pd
import numpy as np
from prophet import Prophet
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, r2_score
import pickle
import os
from datetime import datetime, timedelta

class InventoryForecaster:
    """Forecasts Netflix ad inventory using Prophet"""

    def __init__(self, data: pd.DataFrame, metric: str = 'available_inventory'):
        """
        Initialize forecaster

        Args:
            data: DataFrame with 'date' and metric columns
            metric: Column to forecast (default: available_inventory)
        """
        self.data = data.copy()
        self.metric = metric
        self.model = None
        self.forecast = None
        self.metrics = {}

        # Prepare data for Prophet
        self.prophet_data = pd.DataFrame({
            'ds': pd.to_datetime(data['date']),
            'y': data[metric].astype(float)
        })

    def train(self, growth: str = 'linear', yearly_seasonality: bool = True,
              weekly_seasonality: bool = True, daily_seasonality: bool = False):
        """
        Train Prophet model

        Args:
            growth: 'linear' or 'logistic'
            yearly_seasonality: Include yearly pattern
            weekly_seasonality: Include weekly pattern
            daily_seasonality: Include daily pattern
        """
        self.model = Prophet(
            growth=growth,
            yearly_seasonality=yearly_seasonality,
            weekly_seasonality=weekly_seasonality,
            daily_seasonality=daily_seasonality,
            interval_width=0.95,
            seasonality_mode='additive'
        )

        self.model.fit(self.prophet_data)
        print(f"✓ Model trained on {len(self.prophet_data)} days of data")

    def forecast_future(self, periods: int = 90) -> pd.DataFrame:
        """
        Forecast future inventory

        Args:
            periods: Number of days to forecast

        Returns:
            DataFrame with forecast
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")

        future = self.model.make_future_dataframe(periods=periods)
        self.forecast = self.model.predict(future)

        return self.forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(periods)

    def evaluate(self, test_size: float = 0.2):
        """
        Evaluate model on test set

        Args:
            test_size: Fraction of data to use for testing
        """
        split_point = int(len(self.prophet_data) * (1 - test_size))

        train = self.prophet_data.iloc[:split_point]
        test = self.prophet_data.iloc[split_point:]

        # Train on train set
        model = Prophet(
            growth='linear',
            yearly_seasonality=True,
            weekly_seasonality=True,
            interval_width=0.95
        )
        model.fit(train)

        # Predict on test set
        future = model.make_future_dataframe(periods=len(test))
        forecast = model.predict(future)

        # Compare predictions with actual
        pred_values = forecast['yhat'].iloc[split_point:].values
        actual_values = test['y'].values

        mae = mean_absolute_error(actual_values, pred_values)
        mape = mean_absolute_percentage_error(actual_values, pred_values)
        r2 = r2_score(actual_values, pred_values)

        self.metrics = {
            'mae': mae,
            'mape': mape,
            'r2': r2,
            'test_size': len(test)
        }

        print(f"\n📊 Model Evaluation (Test Set: {len(test)} days):")
        print(f"   MAE:  ${mae:,.0f}")
        print(f"   MAPE: {mape*100:.2f}%")
        print(f"   R²:   {r2:.3f}")

        return self.metrics

    def get_forecast_dataframe(self, include_actual: bool = True) -> pd.DataFrame:
        """
        Get forecast as clean DataFrame

        Args:
            include_actual: Include actual historical values

        Returns:
            DataFrame with forecast
        """
        if self.forecast is None:
            raise ValueError("No forecast available. Call forecast_future() first.")

        result = self.forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
        result.columns = ['date', 'forecast', 'lower_bound', 'upper_bound']

        if include_actual:
            result = result.merge(
                self.prophet_data.rename(columns={'ds': 'date', 'y': 'actual'}),
                on='date',
                how='left'
            )

        return result

    def save(self, filepath: str):
        """Save model to file"""
        if self.model is None:
            raise ValueError("No trained model to save")
        with open(filepath, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"✓ Model saved to {filepath}")

    def load(self, filepath: str):
        """Load model from file"""
        with open(filepath, 'rb') as f:
            self.model = pickle.load(f)
        print(f"✓ Model loaded from {filepath}")


def forecast_multiple_metrics(data: pd.DataFrame, metrics: list = None) -> dict:
    """
    Forecast multiple inventory metrics

    Args:
        data: Inventory DataFrame
        metrics: List of columns to forecast

    Returns:
        Dictionary of forecasters by metric
    """
    if metrics is None:
        metrics = ['available_inventory', 'sold_impressions', 'avg_cpm']

    forecasters = {}

    for metric in metrics:
        if metric not in data.columns:
            print(f"⚠ Skipping {metric}: not in data")
            continue

        forecaster = InventoryForecaster(data, metric=metric)
        forecaster.train()
        forecaster.evaluate()
        forecaster.forecast_future(periods=90)

        forecasters[metric] = forecaster
        print(f"✓ Forecast complete for {metric}\n")

    return forecasters


if __name__ == '__main__':
    # Example usage
    from data_generator import generate_netflix_inventory_data

    df = generate_netflix_inventory_data(days=365)

    forecaster = InventoryForecaster(df, metric='available_inventory')
    forecaster.train()
    forecaster.evaluate()
    forecast_df = forecaster.forecast_future(periods=90)

    print("\n📈 Next 7 days forecast:")
    print(forecast_df.head(7)[['ds', 'yhat', 'yhat_lower', 'yhat_upper']])

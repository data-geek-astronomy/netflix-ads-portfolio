"""
Netflix Ad Dynamic Pricing Optimizer
Optimizes CPM prices based on inventory forecasts and demand patterns
"""

import pandas as pd
import numpy as np
from scipy.optimize import minimize_scalar
from datetime import datetime, timedelta


class DynamicPricingOptimizer:
    """Optimizes ad pricing based on inventory and demand"""

    def __init__(self, base_cpm: float = 20.0, demand_elasticity: float = 0.8):
        """
        Initialize pricing optimizer

        Args:
            base_cpm: Base CPM price in dollars
            demand_elasticity: Price elasticity of demand (0-1)
        """
        self.base_cpm = base_cpm
        self.demand_elasticity = demand_elasticity

    def calculate_optimal_price(self, available_inventory: int, inventory_capacity: int,
                               demand_forecast: float, competitor_price: float = None) -> float:
        """
        Calculate optimal CPM price using inventory-based pricing

        Higher inventory relative to capacity = lower price
        Lower inventory relative to capacity = higher price

        Args:
            available_inventory: Current available inventory
            inventory_capacity: Total inventory capacity
            demand_forecast: Forecasted demand (0-1 scale)
            competitor_price: Competitor price for benchmarking

        Returns:
            Optimal CPM price
        """
        # Calculate inventory fill rate
        fill_rate = available_inventory / inventory_capacity if inventory_capacity > 0 else 0
        fill_rate = np.clip(fill_rate, 0.1, 0.9)  # Bound between 10-90%

        # Demand multiplier (higher demand = higher price)
        demand_multiplier = 0.7 + (demand_forecast * 0.5)  # Range: 0.7 - 1.2

        # Inventory multiplier (high inventory = lower price, low inventory = higher price)
        # Using inverse function: as fill_rate increases, multiplier decreases
        inventory_multiplier = 2.0 - (fill_rate * 1.5)  # Range: 0.5 - 2.0

        # Base price calculation
        optimal_cpm = self.base_cpm * demand_multiplier * inventory_multiplier

        # Competitor benchmarking (optional)
        if competitor_price:
            # Don't deviate too much from competitor
            optimal_cpm = 0.8 * optimal_cpm + 0.2 * competitor_price

        # Add safety bounds
        optimal_cpm = np.clip(optimal_cpm, self.base_cpm * 0.5, self.base_cpm * 3.0)

        return round(optimal_cpm, 2)

    def optimize_price_for_revenue(self, demand_curve: np.ndarray,
                                   inventory_available: int,
                                   current_price: float) -> dict:
        """
        Optimize price to maximize revenue given demand curve

        Revenue = Price × Quantity Sold
        Quantity = Demand × (1 - price_elasticity)

        Args:
            demand_curve: Array of demand values at different price points
            inventory_available: Available inventory
            current_price: Current price

        Returns:
            Dictionary with optimal price and revenue projection
        """
        price_range = np.linspace(self.base_cpm * 0.5, self.base_cpm * 3.0, 100)

        def revenue_function(price):
            # Estimate quantity sold at this price
            price_ratio = price / current_price
            quantity = inventory_available * (1.0 / (price_ratio ** self.demand_elasticity))
            quantity = np.clip(quantity, 0, inventory_available)
            revenue = price * quantity
            return -revenue  # Negative because we minimize

        result = minimize_scalar(revenue_function, bounds=(self.base_cpm * 0.5, self.base_cpm * 3.0),
                                method='bounded')

        optimal_price = round(result.x, 2)
        optimal_revenue = -result.fun

        return {
            'optimal_price': optimal_price,
            'projected_revenue': round(optimal_revenue, 0),
            'price_change_pct': round((optimal_price - current_price) / current_price * 100, 1)
        }

    def apply_seasonal_adjustment(self, base_price: float, month: int,
                                 day_of_week: int) -> float:
        """
        Apply seasonal adjustments to price

        Args:
            base_price: Base calculated price
            month: Month (1-12)
            day_of_week: Day of week (0-6, Monday-Sunday)

        Returns:
            Seasonally adjusted price
        """
        # Monthly seasonality (holidays, events)
        monthly_multiplier = {
            1: 0.9,   # January - post-holiday slump
            2: 1.0,
            3: 1.0,
            4: 1.0,
            5: 1.0,
            6: 1.05,  # Summer vacation planning
            7: 1.1,   # Peak summer
            8: 1.1,   # Back to school
            9: 1.0,
            10: 1.0,
            11: 1.3,  # Black Friday/Cyber Monday
            12: 1.5,  # Holiday season
        }

        # Day of week seasonality
        dow_multiplier = 1.2 if day_of_week >= 5 else 1.0  # Weekends higher

        adjusted_price = base_price * monthly_multiplier[month] * dow_multiplier
        return round(adjusted_price, 2)

    def generate_price_schedule(self, forecast_df: pd.DataFrame, current_cpm: float) -> pd.DataFrame:
        """
        Generate pricing schedule for next N days

        Args:
            forecast_df: DataFrame with forecast columns (date, forecast, lower_bound, upper_bound)
            current_cpm: Current CPM price

        Returns:
            DataFrame with recommended prices
        """
        pricing_schedule = forecast_df.copy()

        # Calculate inventory fill rate
        max_inventory = forecast_df['forecast'].max()
        pricing_schedule['inventory_fill_rate'] = (
            pricing_schedule['forecast'] / max_inventory
        ).clip(0.1, 0.9)

        # Calculate demand forecast (normalized)
        min_inventory = forecast_df['forecast'].min()
        pricing_schedule['demand_signal'] = (
            (max_inventory - pricing_schedule['forecast']) / (max_inventory - min_inventory)
        ).clip(0, 1)

        # Calculate base dynamic price
        pricing_schedule['dynamic_cpm'] = pricing_schedule.apply(
            lambda row: self.calculate_optimal_price(
                available_inventory=int(row['forecast']),
                inventory_capacity=int(max_inventory),
                demand_forecast=row['demand_signal']
            ),
            axis=1
        )

        # Apply seasonal adjustments
        pricing_schedule['date_obj'] = pd.to_datetime(pricing_schedule['date'])
        pricing_schedule['seasonally_adjusted_cpm'] = pricing_schedule.apply(
            lambda row: self.apply_seasonal_adjustment(
                base_price=row['dynamic_cpm'],
                month=row['date_obj'].month,
                day_of_week=row['date_obj'].weekday()
            ),
            axis=1
        )

        return pricing_schedule[[
            'date', 'forecast', 'dynamic_cpm', 'seasonally_adjusted_cpm',
            'inventory_fill_rate', 'demand_signal'
        ]]


class RevenueProjection:
    """Projects revenue under different pricing scenarios"""

    @staticmethod
    def project_revenue(pricing_schedule: pd.DataFrame, cpm_column: str = 'seasonally_adjusted_cpm') -> dict:
        """
        Project revenue for pricing schedule

        Args:
            pricing_schedule: DataFrame with forecast and CPM columns
            cpm_column: Column name for CPM prices

        Returns:
            Dictionary with revenue projections
        """
        # Calculate revenue
        pricing_schedule['revenue'] = (
            (pricing_schedule['forecast'] * pricing_schedule[cpm_column]) / 1000
        )

        total_revenue = pricing_schedule['revenue'].sum()
        avg_cpm = pricing_schedule[cpm_column].mean()
        total_impressions = pricing_schedule['forecast'].sum()

        # Group by week number
        pricing_schedule_copy = pricing_schedule.copy()
        pricing_schedule_copy['date'] = pd.to_datetime(pricing_schedule_copy['date'])
        pricing_schedule_copy['week'] = pricing_schedule_copy['date'].dt.isocalendar().week

        return {
            'total_revenue': round(total_revenue, 0),
            'avg_cpm': round(avg_cpm, 2),
            'total_impressions': int(total_impressions),
            'daily_avg_revenue': round(total_revenue / len(pricing_schedule), 0),
            'revenue_by_week': pricing_schedule_copy.groupby('week')['revenue'].sum().to_dict()
        }

    @staticmethod
    def compare_scenarios(base_cpm: float, dynamic_cpm: pd.Series, forecast: pd.Series) -> dict:
        """
        Compare revenue between static and dynamic pricing

        Args:
            base_cpm: Static price
            dynamic_cpm: Dynamic prices
            forecast: Forecast values

        Returns:
            Comparison metrics
        """
        revenue_static = (forecast * base_cpm / 1000).sum()
        revenue_dynamic = (forecast * dynamic_cpm / 1000).sum()

        revenue_lift = revenue_dynamic - revenue_static
        revenue_lift_pct = (revenue_lift / revenue_static * 100) if revenue_static > 0 else 0

        return {
            'static_pricing_revenue': round(revenue_static, 0),
            'dynamic_pricing_revenue': round(revenue_dynamic, 0),
            'revenue_lift': round(revenue_lift, 0),
            'revenue_lift_pct': round(revenue_lift_pct, 2),
            'break_even_days': len(forecast)
        }


if __name__ == '__main__':
    from forecasting_model import InventoryForecaster
    from data_generator import generate_netflix_inventory_data

    # Generate data and forecast
    df = generate_netflix_inventory_data(days=365)
    forecaster = InventoryForecaster(df, metric='available_inventory')
    forecaster.train()
    forecast_df = forecaster.forecast_future(periods=90)

    # Apply pricing optimization
    optimizer = DynamicPricingOptimizer(base_cpm=20.0)
    forecast_clean = forecaster.get_forecast_dataframe()

    pricing_schedule = optimizer.generate_price_schedule(forecast_clean, current_cpm=20.0)
    print("\n💰 Dynamic Pricing Schedule (Next 7 Days):")
    print(pricing_schedule.head(7).to_string())

    # Revenue projections
    projection = RevenueProjection.project_revenue(pricing_schedule)
    print(f"\n📊 Revenue Projection:")
    print(f"   Total Revenue: ${projection['total_revenue']:,.0f}")
    print(f"   Avg CPM: ${projection['avg_cpm']:.2f}")
    print(f"   Daily Avg Revenue: ${projection['daily_avg_revenue']:,.0f}")

    # Scenario comparison
    comparison = RevenueProjection.compare_scenarios(
        base_cpm=20.0,
        dynamic_cpm=pricing_schedule['seasonally_adjusted_cpm'],
        forecast=pricing_schedule['forecast']
    )
    print(f"\n📈 Static vs Dynamic Pricing:")
    print(f"   Static Pricing Revenue: ${comparison['static_pricing_revenue']:,.0f}")
    print(f"   Dynamic Pricing Revenue: ${comparison['dynamic_pricing_revenue']:,.0f}")
    print(f"   Revenue Lift: ${comparison['revenue_lift']:,.0f} ({comparison['revenue_lift_pct']:.1f}%)")

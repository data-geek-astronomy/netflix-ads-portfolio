"""
Synthetic Netflix Ad Inventory Data Generator
Generates realistic ad inventory demand data based on content patterns, seasonality, and user behavior
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

def generate_netflix_inventory_data(days=365, seed=42):
    """
    Generate synthetic Netflix ad inventory data

    Args:
        days: Number of days to generate data for
        seed: Random seed for reproducibility

    Returns:
        DataFrame with inventory metrics
    """
    np.random.seed(seed)

    # Base date
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(days)]

    data = {
        'date': dates,
        'day_of_week': [d.weekday() for d in dates],
        'month': [d.month for d in dates],
        'is_weekend': [d.weekday() >= 5 for d in dates],
    }

    # Seasonality factors (higher during holidays)
    seasonal_factor = np.array([
        1.3 if m in [11, 12] else  # Holiday season
        1.1 if m in [7, 8] else     # Summer
        1.0
        for m in data['month']
    ])

    # Day of week factor (weekends higher viewership)
    dow_factor = np.array([
        1.2 if dow >= 5 else 1.0
        for dow in data['day_of_week']
    ])

    # Base inventory (impressions available for sale)
    base_inventory = 1_000_000  # 1M impressions per day
    trend = np.linspace(1.0, 1.3, days)  # Growing trend
    noise = np.random.normal(1.0, 0.05, days)  # Random variation

    inventory = base_inventory * seasonal_factor * dow_factor * trend * noise
    inventory = np.maximum(inventory, base_inventory * 0.7)  # Floor

    data['total_inventory_impressions'] = inventory.astype(int)

    # Sold inventory (realistic sell-through rate: 70-90%)
    sell_through_rate = np.random.uniform(0.70, 0.90, days)
    data['sold_impressions'] = (inventory * sell_through_rate).astype(int)

    # Available inventory for forecast
    data['available_inventory'] = (inventory - data['sold_impressions']).astype(int)

    # CPM (Cost Per Mille) - varies by demand
    base_cpm = 20  # Base CPM in dollars
    demand_factor = (inventory / base_inventory) ** 0.3  # Diminishing returns
    seasonal_cpm = np.array([
        1.4 if m in [11, 12] else  # Higher during holidays
        1.2 if m in [7, 8] else
        1.0
        for m in data['month']
    ])

    cpm = base_cpm * demand_factor * seasonal_cpm + np.random.normal(0, 1.5, days)
    cpm = np.maximum(cpm, 10)  # Floor at $10

    data['avg_cpm'] = cpm

    # Revenue
    data['revenue'] = (data['sold_impressions'] * data['avg_cpm'] / 1000).astype(int)

    # Other metrics
    data['fill_rate'] = (data['sold_impressions'] / data['total_inventory_impressions'] * 100)
    data['content_views'] = (inventory * np.random.uniform(0.8, 1.2, days)).astype(int)

    df = pd.DataFrame(data)
    return df


def generate_content_demand_data(num_shows=50, days=365):
    """
    Generate content-specific demand patterns
    Different shows have different viewer engagement patterns
    """
    np.random.seed(42)

    shows = [
        'Stranger Things', 'The Crown', 'Bridgerton', 'The Witcher', 'Ozark',
        'Breaking Bad', 'Money Heist', 'Dark', 'Wednesday', 'Ginny & Georgia',
        'You', 'The Diplomat', 'Mindhunter', 'Godless', 'The Marvelous Mrs. Maisel',
        'Maniac', 'Lupin', 'Squid Game', 'All of Us Are Dead', 'Hellbound',
        'Sweet Magnolias', 'Virgin River', 'Grey\'s Anatomy', 'The Office', 'Friends',
        'FUBAR', 'Avatar', 'The Adam Project', 'Don\'t Look Up', 'Red Notice',
        'Glass Onion', 'The Midnight Club', 'The Imperfects', 'Echoes', 'Stay Close',
        'Midnight Club', 'Archive 81', 'Midnight Sky', 'Bird Box', 'Army of the Dead',
        'The Irishman', 'Uncut Gems', 'Mank', 'The Trial of the Chicago 7',
        'Murder Mystery', 'Extraction', 'The Old Guard', 'Bright', 'Spellheist'
    ]

    content_data = []
    start_date = datetime(2023, 1, 1)

    for show in shows[:num_shows]:
        # Random launch date within the year
        launch_day = np.random.randint(0, 200)

        for day in range(days):
            if day >= launch_day:
                # Viewership follows sigmoid curve (launch → peak → decline)
                days_since_launch = day - launch_day
                peak_day = np.random.randint(7, 30)
                decay = np.random.uniform(0.02, 0.08)

                # Sigmoid-like curve
                if days_since_launch < peak_day:
                    views = (days_since_launch / peak_day) ** 1.5
                else:
                    views = np.exp(-decay * (days_since_launch - peak_day))

                base_views = np.random.uniform(50000, 500000)
                views = base_views * views

                # Weekly pattern (weekends higher)
                date = start_date + timedelta(days=day)
                if date.weekday() >= 5:
                    views *= 1.3

                content_data.append({
                    'date': date,
                    'show': show,
                    'views': int(views),
                    'ad_inventory': int(views * np.random.uniform(0.3, 0.5))  # 30-50% of views see ads
                })

    return pd.DataFrame(content_data)


def get_advertiser_segments():
    """
    Define advertiser segments and their characteristics
    """
    segments = {
        'automotive': {
            'segment_name': 'Automotive',
            'avg_budget': 500000,
            'preferred_content': ['Action', 'Drama', 'Thriller'],
            'seasonality': [1.0, 1.0, 0.8, 0.8, 0.9, 1.0, 1.1, 1.1, 1.0, 1.2, 1.5, 1.6],  # monthly
        },
        'technology': {
            'segment_name': 'Technology',
            'avg_budget': 750000,
            'preferred_content': ['Sci-Fi', 'Drama', 'Documentary'],
            'seasonality': [1.0, 0.9, 0.8, 0.9, 1.0, 1.0, 1.0, 1.0, 1.2, 1.3, 1.4, 1.5],
        },
        'consumer_goods': {
            'segment_name': 'Consumer Goods',
            'avg_budget': 600000,
            'preferred_content': ['Comedy', 'Family', 'Drama'],
            'seasonality': [0.9, 0.9, 0.8, 1.0, 1.1, 1.2, 1.2, 1.2, 1.0, 1.0, 1.3, 1.5],
        },
        'finance': {
            'segment_name': 'Finance',
            'avg_budget': 400000,
            'preferred_content': ['Documentary', 'Drama', 'News'],
            'seasonality': [1.0, 1.0, 1.0, 1.0, 0.9, 0.8, 0.7, 0.8, 1.0, 1.2, 1.3, 1.2],
        },
        'ecommerce': {
            'segment_name': 'E-Commerce',
            'avg_budget': 800000,
            'preferred_content': ['All'],
            'seasonality': [0.8, 0.8, 0.9, 1.0, 1.0, 1.1, 1.2, 1.2, 1.1, 1.2, 1.5, 1.6],
        },
    }
    return segments


if __name__ == '__main__':
    import os

    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)

    # Generate and save data
    df = generate_netflix_inventory_data(days=365)
    df.to_csv('data/inventory_data.csv', index=False)
    print(f"Generated {len(df)} days of inventory data")

    content_df = generate_content_demand_data(num_shows=30, days=365)
    content_df.to_csv('data/content_demand.csv', index=False)
    print(f"Generated {len(content_df)} content demand records")

    print("\nData Summary:")
    print(df.describe())

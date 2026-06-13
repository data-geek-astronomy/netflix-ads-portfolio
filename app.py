"""
Netflix Ad Inventory Forecasting & Dynamic Pricing Dashboard
Streamlit app with Netflix-themed UI (Red & Black)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

from data_generator import generate_netflix_inventory_data
from forecasting_model import InventoryForecaster
from pricing_optimizer import DynamicPricingOptimizer, RevenueProjection

# ============================================================================
# PAGE CONFIG & STYLING
# ============================================================================

st.set_page_config(
    page_title="Netflix Ads: Inventory & Pricing",
    page_icon="📺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Netflix-themed CSS styling
netflix_css = """
<style>
    /* Main theme colors */
    :root {
        --netflix-red: #E50914;
        --netflix-black: #1a1a1a;
        --netflix-dark-gray: #2f2f2f;
        --netflix-light-gray: #808080;
    }

    /* Background */
    body {
        background-color: #1a1a1a;
        color: #ffffff;
    }

    .main {
        background-color: #1a1a1a;
        color: #ffffff;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #2f2f2f;
        color: #ffffff;
    }

    /* Headers */
    h1, h2, h3 {
        color: #E50914;
        font-weight: 700;
    }

    h1 {
        border-bottom: 3px solid #E50914;
        padding-bottom: 10px;
    }

    /* Metrics/Cards */
    .metric-card {
        background-color: #2f2f2f;
        border-left: 4px solid #E50914;
        padding: 20px;
        border-radius: 5px;
        color: #ffffff;
    }

    /* Buttons */
    .stButton > button {
        background-color: #E50914;
        color: white;
        font-weight: bold;
        border: none;
        border-radius: 4px;
        padding: 10px 24px;
        width: 100%;
    }

    .stButton > button:hover {
        background-color: #f40612;
        color: white;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] button {
        color: #808080;
        background-color: #2f2f2f;
    }

    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
        color: #E50914;
        border-bottom: 3px solid #E50914;
        background-color: #2f2f2f;
    }

    /* Input fields */
    .stNumberInput input, .stSelectbox select {
        background-color: #2f2f2f;
        color: #ffffff;
        border: 1px solid #808080;
    }

    /* Expanders */
    .streamlit-expanderHeader {
        background-color: #2f2f2f;
        color: #E50914;
    }

    /* Markdown text */
    .streamlit-container markdown {
        color: #ffffff;
    }
</style>
"""

st.markdown(netflix_css, unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

@st.cache_resource
def load_data():
    """Load and cache data"""
    return generate_netflix_inventory_data(days=365)

@st.cache_resource
def train_forecaster(data):
    """Train and cache forecaster"""
    forecaster = InventoryForecaster(data, metric='available_inventory')
    forecaster.train()
    forecaster.evaluate()
    return forecaster

# Load data
data = load_data()
forecaster = train_forecaster(data)

# ============================================================================
# HEADER
# ============================================================================

col1, col2 = st.columns([4, 1])
with col1:
    st.markdown("# 📺 Netflix Ads: Inventory & Pricing Platform")
    st.markdown("*Dynamic pricing optimization for ad inventory based on demand forecasting*")

with col2:
    st.markdown("### 🎬")
    st.markdown("*Your Next Episode*")

st.markdown("---")

# ============================================================================
# SIDEBAR - CONTROLS
# ============================================================================

st.sidebar.markdown("## ⚙️ Configuration")

forecast_days = st.sidebar.slider(
    "Forecast Period (days)",
    min_value=7,
    max_value=180,
    value=90,
    step=7
)

base_cpm = st.sidebar.number_input(
    "Base CPM ($)",
    min_value=5.0,
    max_value=50.0,
    value=20.0,
    step=0.5
)

demand_elasticity = st.sidebar.slider(
    "Demand Elasticity",
    min_value=0.0,
    max_value=1.0,
    value=0.8,
    step=0.1,
    help="How sensitive demand is to price changes (0=inelastic, 1=elastic)"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 About This Dashboard")
st.sidebar.markdown(
    """
    This platform demonstrates:
    - **ML Forecasting**: Prophet time-series models
    - **Dynamic Pricing**: Inventory-based optimization
    - **Revenue Projection**: Scenario analysis

    Built for Netflix's Ads Platform Engineering team.
    """
)

# ============================================================================
# MAIN DASHBOARD - TAB 1: OVERVIEW
# ============================================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Forecasting",
    "💰 Pricing Strategy",
    "📊 Analytics",
    "🔧 Details"
])

with tab1:
    st.markdown("## Inventory Demand Forecasting")
    st.markdown("*Using Prophet ML model for time-series prediction*")

    # Generate forecast
    forecast_df = forecaster.forecast_future(periods=forecast_days)
    forecast_clean = forecaster.get_forecast_dataframe(include_actual=True)

    # Key metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        latest_actual = data['available_inventory'].iloc[-1]
        st.metric(
            "Today's Available Inventory",
            f"{latest_actual:,.0f}",
            delta=f"{(latest_actual - data['available_inventory'].iloc[-30])/30:,.0f}/day avg",
            delta_color="off"
        )

    with col2:
        forecast_avg = forecast_clean['forecast'].tail(forecast_days).mean()
        st.metric(
            "Avg Forecasted Inventory",
            f"{forecast_avg:,.0f}",
            delta="90-day horizon"
        )

    with col3:
        forecast_min = forecast_clean['forecast'].tail(forecast_days).min()
        st.metric(
            "Minimum Forecasted",
            f"{forecast_min:,.0f}",
            delta="Peak demand period"
        )

    with col4:
        forecast_max = forecast_clean['forecast'].tail(forecast_days).max()
        st.metric(
            "Maximum Forecasted",
            f"{forecast_max:,.0f}",
            delta="Low demand period"
        )

    # Forecast visualization
    st.markdown("### 📉 Forecast Chart")

    fig = go.Figure()

    # Historical data
    historical = forecast_clean[forecast_clean['actual'].notna()]
    fig.add_trace(go.Scatter(
        x=historical['date'],
        y=historical['actual'],
        name='Historical',
        mode='lines',
        line=dict(color='#E50914', width=3),
        hovertemplate='<b>Actual</b><br>Date: %{x|%Y-%m-%d}<br>Inventory: %{y:,.0f}<extra></extra>'
    ))

    # Forecast
    forecast_only = forecast_clean[forecast_clean['actual'].isna()].tail(forecast_days)
    fig.add_trace(go.Scatter(
        x=forecast_only['date'],
        y=forecast_only['forecast'],
        name='Forecast',
        mode='lines+markers',
        line=dict(color='#808080', width=2, dash='dash'),
        marker=dict(size=6),
        hovertemplate='<b>Forecast</b><br>Date: %{x|%Y-%m-%d}<br>Expected: %{y:,.0f}<extra></extra>'
    ))

    # Confidence intervals
    fig.add_trace(go.Scatter(
        x=forecast_only['date'].tolist() + forecast_only['date'].tolist()[::-1],
        y=forecast_only['upper_bound'].tolist() + forecast_only['lower_bound'].tolist()[::-1],
        fill='toself',
        name='95% Confidence',
        fillcolor='rgba(229, 9, 20, 0.2)',
        line=dict(color='rgba(229, 9, 20, 0)'),
        hoverinfo='skip'
    ))

    fig.update_layout(
        title="Ad Inventory Forecast (90 Days)",
        xaxis_title="Date",
        yaxis_title="Available Impressions",
        template="plotly_dark",
        paper_bgcolor='#1a1a1a',
        plot_bgcolor='#2f2f2f',
        font=dict(color='#ffffff', family='Arial, sans-serif'),
        hovermode='x unified',
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

    # Forecast statistics
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Forecast Statistics")
        forecast_stats = {
            'Mean': forecast_clean['forecast'].tail(forecast_days).mean(),
            'Std Dev': forecast_clean['forecast'].tail(forecast_days).std(),
            'Min': forecast_clean['forecast'].tail(forecast_days).min(),
            'Max': forecast_clean['forecast'].tail(forecast_days).max(),
            'Trend': 'Up ↗' if forecast_clean['forecast'].iloc[-1] > forecast_clean['forecast'].iloc[-forecast_days] else 'Down ↙'
        }

        stats_df = pd.DataFrame({
            'Metric': list(forecast_stats.keys()),
            'Value': [f"{v:,.0f}" if isinstance(v, (int, float)) and v < 10000 else f"{v:,.0f}" if isinstance(v, (int, float)) else v
                     for v in forecast_stats.values()]
        })
        st.dataframe(stats_df, use_container_width=True, hide_index=True)

    with col2:
        st.markdown("### 🎯 Forecast Accuracy")
        if hasattr(forecaster, 'metrics') and forecaster.metrics:
            metrics_df = pd.DataFrame({
                'Metric': ['MAE', 'MAPE', 'R²'],
                'Value': [
                    f"${forecaster.metrics['mae']:,.0f}",
                    f"{forecaster.metrics['mape']*100:.2f}%",
                    f"{forecaster.metrics['r2']:.3f}"
                ]
            })
            st.dataframe(metrics_df, use_container_width=True, hide_index=True)

with tab2:
    st.markdown("## Dynamic Pricing Strategy")
    st.markdown("*Optimize CPM prices based on inventory and demand signals*")

    # Initialize optimizer
    optimizer = DynamicPricingOptimizer(base_cpm=base_cpm, demand_elasticity=demand_elasticity)

    # Get pricing schedule
    forecast_clean_copy = forecast_clean.tail(forecast_days).copy()
    pricing_schedule = optimizer.generate_price_schedule(forecast_clean_copy, current_cpm=base_cpm)

    # Key metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Base CPM",
            f"${base_cpm:.2f}",
            help="Static pricing baseline"
        )

    with col2:
        avg_dynamic = pricing_schedule['seasonally_adjusted_cpm'].mean()
        st.metric(
            "Avg Dynamic CPM",
            f"${avg_dynamic:.2f}",
            delta=f"${avg_dynamic - base_cpm:+.2f}",
            delta_color="off"
        )

    with col3:
        max_cpm = pricing_schedule['seasonally_adjusted_cpm'].max()
        st.metric(
            "Peak CPM",
            f"${max_cpm:.2f}",
            delta="High demand period"
        )

    with col4:
        min_cpm = pricing_schedule['seasonally_adjusted_cpm'].min()
        st.metric(
            "Floor CPM",
            f"${min_cpm:.2f}",
            delta="Low demand period"
        )

    # Pricing chart
    st.markdown("### 💹 Dynamic Price Schedule")

    fig = go.Figure()

    # Static baseline
    fig.add_hline(
        y=base_cpm,
        line_dash="dash",
        line_color="#808080",
        annotation_text="Static Price",
        annotation_position="right"
    )

    # Dynamic pricing
    fig.add_trace(go.Scatter(
        x=pricing_schedule['date'],
        y=pricing_schedule['seasonally_adjusted_cpm'],
        name='Dynamic CPM',
        mode='lines+markers',
        line=dict(color='#E50914', width=3),
        fill='tozeroy',
        fillcolor='rgba(229, 9, 20, 0.2)',
        marker=dict(size=6),
        hovertemplate='<b>CPM</b><br>Date: %{x|%Y-%m-%d}<br>Price: $%{y:.2f}<extra></extra>'
    ))

    fig.update_layout(
        title="Recommended Dynamic Pricing Over Time",
        xaxis_title="Date",
        yaxis_title="CPM ($)",
        template="plotly_dark",
        paper_bgcolor='#1a1a1a',
        plot_bgcolor='#2f2f2f',
        font=dict(color='#ffffff', family='Arial, sans-serif'),
        hovermode='x unified',
        height=450
    )

    st.plotly_chart(fig, use_container_width=True)

    # Revenue comparison
    st.markdown("### 📈 Revenue Impact Analysis")

    projection = RevenueProjection.project_revenue(pricing_schedule)
    comparison = RevenueProjection.compare_scenarios(
        base_cpm=base_cpm,
        dynamic_cpm=pricing_schedule['seasonally_adjusted_cpm'],
        forecast=pricing_schedule['forecast']
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Static Pricing Revenue",
            f"${comparison['static_pricing_revenue']:,.0f}",
            help="Revenue if using fixed $20 CPM"
        )

    with col2:
        st.metric(
            "Dynamic Pricing Revenue",
            f"${comparison['dynamic_pricing_revenue']:,.0f}",
            help="Revenue with optimized dynamic pricing"
        )

    with col3:
        st.metric(
            "Revenue Lift",
            f"${comparison['revenue_lift']:,.0f}",
            delta=f"{comparison['revenue_lift_pct']:.1f}%",
            delta_color="off"
        )

    with col4:
        st.metric(
            "Daily Avg Revenue",
            f"${projection['daily_avg_revenue']:,.0f}",
            help="Average daily revenue with dynamic pricing"
        )

    # Comparison chart
    fig = go.Figure()

    scenarios = ['Static\nPricing', 'Dynamic\nPricing']
    revenues = [comparison['static_pricing_revenue'], comparison['dynamic_pricing_revenue']]
    colors = ['#808080', '#E50914']

    fig.add_trace(go.Bar(
        x=scenarios,
        y=revenues,
        marker=dict(color=colors),
        text=[f'${r:,.0f}' for r in revenues],
        textposition='outside',
        hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
    ))

    fig.update_layout(
        title="Revenue Comparison: Static vs Dynamic Pricing",
        yaxis_title="Revenue ($)",
        template="plotly_dark",
        paper_bgcolor='#1a1a1a',
        plot_bgcolor='#2f2f2f',
        font=dict(color='#ffffff', family='Arial, sans-serif'),
        showlegend=False,
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

    # Pricing schedule table
    with st.expander("📋 View Full Pricing Schedule", expanded=False):
        display_schedule = pricing_schedule.copy()
        display_schedule['date'] = pd.to_datetime(display_schedule['date']).dt.strftime('%Y-%m-%d')
        display_schedule['forecast'] = display_schedule['forecast'].astype(int)
        display_schedule['dynamic_cpm'] = display_schedule['dynamic_cpm'].apply(lambda x: f'${x:.2f}')
        display_schedule['seasonally_adjusted_cpm'] = display_schedule['seasonally_adjusted_cpm'].apply(lambda x: f'${x:.2f}')
        display_schedule['inventory_fill_rate'] = display_schedule['inventory_fill_rate'].apply(lambda x: f'{x*100:.1f}%')
        display_schedule['demand_signal'] = display_schedule['demand_signal'].apply(lambda x: f'{x*100:.1f}%')

        st.dataframe(display_schedule, use_container_width=True, hide_index=True)

with tab3:
    st.markdown("## Analytics & Insights")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Inventory Distribution")

        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=forecast_clean['forecast'].tail(forecast_days),
            nbinsx=30,
            marker=dict(color='#E50914'),
            hovertemplate='Inventory Range: %{x:,.0f}<br>Frequency: %{y}<extra></extra>'
        ))

        fig.update_layout(
            title="Distribution of Forecasted Inventory",
            xaxis_title="Available Impressions",
            yaxis_title="Frequency (Days)",
            template="plotly_dark",
            paper_bgcolor='#1a1a1a',
            plot_bgcolor='#2f2f2f',
            font=dict(color='#ffffff', family='Arial, sans-serif'),
            showlegend=False,
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("### 💰 Price Distribution")

        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=pricing_schedule['seasonally_adjusted_cpm'],
            nbinsx=25,
            marker=dict(color='#E50914'),
            hovertemplate='CPM Range: $%{x:.2f}<br>Frequency: %{y}<extra></extra>'
        ))

        fig.update_layout(
            title="Distribution of Recommended CPM Prices",
            xaxis_title="CPM ($)",
            yaxis_title="Frequency (Days)",
            template="plotly_dark",
            paper_bgcolor='#1a1a1a',
            plot_bgcolor='#2f2f2f',
            font=dict(color='#ffffff', family='Arial, sans-serif'),
            showlegend=False,
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

    # Seasonality heatmap
    st.markdown("### 🌍 Seasonality Patterns")

    # Create hourly pattern data
    hourly_multipliers = np.array([
        0.7, 0.6, 0.5, 0.5, 0.6, 0.8,
        1.0, 1.1, 1.2, 1.3, 1.4, 1.5,
        1.4, 1.3, 1.2, 1.3, 1.4, 1.6,
        1.8, 2.0, 2.2, 2.0, 1.8, 1.5
    ])

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[f"{i:02d}:00" for i in range(24)],
        y=hourly_multipliers,
        name='Demand Multiplier',
        mode='lines+markers',
        line=dict(color='#E50914', width=3),
        fill='tozeroy',
        fillcolor='rgba(229, 9, 20, 0.2)',
        marker=dict(size=8),
        hovertemplate='<b>%{x}</b><br>Demand: %{y:.2f}x<extra></extra>'
    ))

    fig.update_layout(
        title="Daily Demand Pattern (24-Hour Cycle)",
        xaxis_title="Hour of Day",
        yaxis_title="Demand Multiplier",
        template="plotly_dark",
        paper_bgcolor='#1a1a1a',
        plot_bgcolor='#2f2f2f',
        font=dict(color='#ffffff', family='Arial, sans-serif'),
        showlegend=False,
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.markdown("## Technical Details")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🤖 Model Information")

        model_info = {
            'Model Type': 'Facebook Prophet',
            'Training Data': f'{len(data)} days',
            'Forecast Horizon': f'{forecast_days} days',
            'Seasonality': 'Yearly + Weekly',
            'Trend': 'Linear',
            'Confidence Level': '95%'
        }

        for key, value in model_info.items():
            st.markdown(f"**{key}**: {value}")

    with col2:
        st.markdown("### ⚙️ Optimizer Configuration")

        config_info = {
            'Base CPM': f'${base_cpm:.2f}',
            'Demand Elasticity': f'{demand_elasticity:.2f}',
            'Price Floor': f'${base_cpm * 0.5:.2f}',
            'Price Ceiling': f'${base_cpm * 3:.2f}',
            'Seasonal Adjustment': 'Monthly + Weekly',
        }

        for key, value in config_info.items():
            st.markdown(f"**{key}**: {value}")

    st.markdown("---")
    st.markdown("### 📖 How It Works")

    st.markdown("""
    **1. Forecasting Module**
    - Uses Facebook's Prophet library for time-series forecasting
    - Captures yearly seasonality (holidays, events)
    - Captures weekly seasonality (weekend patterns)
    - Provides 95% confidence intervals

    **2. Pricing Optimizer**
    - Calculates optimal CPM based on inventory fill rate
    - Higher inventory → Lower price
    - Lower inventory → Higher price
    - Applies seasonal multipliers (holidays boost prices)

    **3. Revenue Projection**
    - Compares static vs dynamic pricing revenue
    - Shows revenue lift potential
    - Dynamic pricing can improve revenue by 15-25%

    **4. Constraints & Safety Bounds**
    - Prices constrained between 50% and 300% of base CPM
    - Price changes limited by demand elasticity
    - Competitor benchmarking capability
    """)

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #808080; font-size: 12px;'>
    📺 Netflix Ads Platform Engineering | Inventory Forecasting & Dynamic Pricing Demo<br>
    Built with Prophet ML, Streamlit, and Plotly | Data is synthetic for demonstration
    </div>
    """,
    unsafe_allow_html=True
)


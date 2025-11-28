import streamlit as st
import requests
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# --- Config ---
st.set_page_config(layout="wide", page_title="Currency Analysis Dashboard")
BACKEND_URL = "http://localhost:8000"  # Pointing to our FastAPI backend

# --- Data Loading Functions (Talking to Backend) ---

@st.cache_data(ttl=3600)
def fetch_latest_data():
    """Calls backend /latest endpoint."""
    try:
        response = requests.get(f"{BACKEND_URL}/latest")
        if response.status_code == 200:
            data = response.json()
            df = pd.DataFrame(data['rates'])
            return df, data['date']
        else:
            st.error(f"Backend Error: {response.text}")
            return None, None
    except requests.exceptions.RequestException as e:
        st.error(f"Connection Error: Is the backend running? {e}")
        return None, None

@st.cache_data(ttl=3600)
def fetch_historical_pair(base, target, days):
    """Calls backend /history/pair endpoint."""
    try:
        params = {"base": base, "target": target, "days": days}
        response = requests.get(f"{BACKEND_URL}/history/pair", params=params)
        
        if response.status_code == 200:
            data = response.json()
            df = pd.DataFrame(data)
            df['Date'] = pd.to_datetime(df['Date'])
            return df.sort_values('Date')
        return None
    except Exception as e:
        st.error(f"Error fetching pair history: {e}")
        return None

@st.cache_data(ttl=3600)
def fetch_historical_group(currencies_list, days):
    """Calls backend /history/group endpoint."""
    try:
        currencies_str = ",".join(currencies_list)
        params = {"currencies": currencies_str, "days": days}
        response = requests.get(f"{BACKEND_URL}/history/group", params=params)
        
        if response.status_code == 200:
            data_dict = response.json()
            # Convert nested dictionary {Date: {Curr: Rate}} to DataFrame
            df = pd.DataFrame.from_dict(data_dict, orient='index')
            df.index = pd.to_datetime(df.index)
            return df.sort_index()
        return None
    except Exception as e:
        st.error(f"Error fetching group history: {e}")
        return None

# --- Main App Logic (Mostly Unchanged) ---
st.title("Currency Analysis Dashboard 📈 (Split Architecture)")

df_latest, latest_date = fetch_latest_data()

if df_latest is not None:
    currency_list = df_latest['Currency'].tolist()
    
    # --- Sidebar ---
    st.sidebar.header("Configuration")
    days_history = st.sidebar.slider("Days of History", 30, 365, 90)
    
    st.sidebar.subheader("Group Analysis")
    default_currencies = ['EUR', 'JPY', 'GBP', 'AUD', 'CAD', 'CHF', 'CNY', 'INR']
    valid_defaults = [c for c in default_currencies if c in currency_list]
    currencies_to_plot = st.sidebar.multiselect(
        "Select currencies:", currency_list, default=valid_defaults
    )
    
    st.sidebar.subheader("Single Pair Analysis")
    base_currency = st.sidebar.selectbox("Base Currency:", currency_list, index=currency_list.index('EUR') if 'EUR' in currency_list else 0)
    target_currency = st.sidebar.selectbox("Target Currency:", currency_list, index=currency_list.index('INR') if 'INR' in currency_list else 1)

    # --- Tabs ---
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "Latest Rates", "Calculator", "Trend", "Heatmap", "Normalized", "Volatility"
    ])

    # 1. Latest Rates
    with tab1:
        st.header(f"Exchange Rates vs. USD ({latest_date})")
        if currencies_to_plot:
            df_subset = df_latest[df_latest['Currency'].isin(currencies_to_plot)]
            fig, ax = plt.subplots(figsize=(12, 6))
            sns.set_style("whitegrid")
            barplot = sns.barplot(x='Currency', y='Rate_vs_USD', data=df_subset, palette='plasma', ax=ax)
            ax.bar_label(barplot.containers[0], fmt='%.2f')
            st.pyplot(fig)

    # 2. Calculator
    with tab2:
        st.header(f"Direct Rate: {base_currency} -> {target_currency}")
        try:
            r_base = df_latest[df_latest['Currency'] == base_currency]['Rate_vs_USD'].iloc[0]
            r_target = df_latest[df_latest['Currency'] == target_currency]['Rate_vs_USD'].iloc[0]
            st.metric(label=f"1 {base_currency}", value=f"{(r_target / r_base):.4f} {target_currency}")
        except:
            st.error("Calculation failed.")

    # 3. Trend
    with tab3:
        st.header("Historical Trend")
        hist_df = fetch_historical_pair(base_currency, target_currency, days_history)
        if hist_df is not None:
            fig, ax = plt.subplots(figsize=(12, 6))
            sns.lineplot(x='Date', y='Rate', data=hist_df, marker='o', ax=ax)
            st.pyplot(fig)

    # 4. Heatmap
    with tab4:
        st.header("Correlation Matrix")
        if currencies_to_plot:
            hist_group = fetch_historical_group(currencies_to_plot, days_history)
            if hist_group is not None:
                corr = hist_group.pct_change().corr()
                fig, ax = plt.subplots(figsize=(10, 8))
                sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f", ax=ax)
                st.pyplot(fig)

    # 5. Normalized
    with tab5:
        st.header("Normalized Performance")
        if currencies_to_plot:
            hist_group = fetch_historical_group(currencies_to_plot, days_history)
            if hist_group is not None:
                norm_df = (hist_group / hist_group.iloc[0] * 100)
                fig, ax = plt.subplots(figsize=(14, 7))
                sns.lineplot(data=norm_df, ax=ax)
                st.pyplot(fig)

    # 6. Volatility
    with tab6:
        st.header("Rolling Volatility")
        hist_df = fetch_historical_pair(base_currency, target_currency, days_history)
        if hist_df is not None:
            hist_df = hist_df.set_index('Date')
            hist_df['Volatility'] = hist_df['Rate'].pct_change().rolling(7).std() * 100
            fig, ax = plt.subplots(figsize=(12, 6))
            sns.lineplot(data=hist_df['Volatility'], color='purple', ax=ax)
            st.pyplot(fig)

else:
    st.warning("Waiting for Backend Connection...")
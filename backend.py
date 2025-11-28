from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
from datetime import date, timedelta
from typing import List, Dict, Any, Optional

app = FastAPI(title="Currency API Middleware")

# --- CORS Configuration ---
# This is required so Streamlit (port 8501) can talk to FastAPI (port 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the Streamlit URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRANKFURTER_BASE = "https://api.frankfurter.app"

@app.get("/latest")
def get_latest_rates(base: str = "USD"):
    """Fetches latest rates and formats them for the frontend."""
    try:
        response = requests.get(f"{FRANKFURTER_BASE}/latest?from={base}")
        response.raise_for_status()
        data = response.json()
        
        # Flatten data structure for easier DataFrame conversion in frontend
        rates = [{"Currency": k, "Rate_vs_USD": v} for k, v in data['rates'].items()]
        # Add base currency manually
        rates.append({"Currency": base, "Rate_vs_USD": 1.0})
        
        # Sort by Currency
        rates = sorted(rates, key=lambda x: x['Currency'])
        
        return {
            "date": data['date'],
            "rates": rates
        }
    except requests.RequestException as e:
        raise HTTPException(status_code=503, detail=f"External API Error: {str(e)}")

@app.get("/history/pair")
def get_historical_pair(base: str, target: str, days: int):
    """Fetches historical data for a specific pair."""
    try:
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        url = f"{FRANKFURTER_BASE}/{start_date}..{end_date}?from={base}&to={target}"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        # Format for frontend: List of {Date: 'YYYY-MM-DD', Rate: 1.23}
        formatted_data = []
        for d, rates in data['rates'].items():
            formatted_data.append({
                "Date": d,
                "Rate": rates.get(target)
            })
            
        return formatted_data
    except requests.RequestException as e:
        raise HTTPException(status_code=503, detail=f"External API Error: {str(e)}")

@app.get("/history/group")
def get_historical_group(currencies: str, days: int):
    """
    Fetches historical data for a group. 
    'currencies' should be a comma-separated string (e.g., 'EUR,GBP').
    """
    try:
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        url = f"{FRANKFURTER_BASE}/{start_date}..{end_date}?to={currencies}&from=USD"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        # Return the 'rates' dictionary directly. 
        # Structure: { "2023-01-01": {"EUR": 0.9, "GBP": 0.8}, ... }
        return data['rates']
        
    except requests.RequestException as e:
        raise HTTPException(status_code=503, detail=f"External API Error: {str(e)}")
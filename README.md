# **Currency Analysis Dashboard (Split Architecture)**

This project is a Currency Analysis Dashboard that utilizes a split architecture. It features a **FastAPI** backend that acts as a middleware to fetch and format data from the Frankfurter API, and a **Streamlit** frontend for interactive data visualization and analysis.

## **Architecture Overview**

* **Backend (FastAPI):** Handles external API requests (Frankfurter API), data formatting, and serves as an intermediary. This prevents the frontend from directly making numerous external API calls and allows for centralized data processing.  
* **Frontend (Streamlit):** Provides the user interface. It requests data from the FastAPI backend and uses Pandas, Seaborn, and Matplotlib to create interactive charts, heatmaps, and calculators.

## **Features**

* **Latest Rates:** View the latest currency exchange rates against the USD in a bar chart.  
* **Currency Calculator:** Calculate direct exchange rates between any two selected currencies based on the latest data.  
* **Historical Trend:** Visualize the historical exchange rate trend between a base and target currency over a selectable time period.  
* **Correlation Heatmap:** Analyze the correlation of daily percentage changes between a custom group of currencies.  
* **Normalized Performance:** Compare the relative performance of multiple currencies over time by normalizing their starting values to 100\.  
* **Rolling Volatility:** View the 7-day rolling volatility (standard deviation of daily returns) for a specific currency pair.

## **Prerequisites**

Ensure you have Python 3.7+ installed. You will need the following libraries:

pip install fastapi uvicorn requests streamlit pandas seaborn matplotlib

## **Running the Application**

Because this is a split architecture, you need to run the backend and the frontend simultaneously in separate terminal windows.

### **1\. Start the FastAPI Backend**

1. Save the FastAPI code (the top portion of the provided script) into a file named backend.py.  
2. Open a terminal and navigate to the directory containing backend.py.  
3. Run the server using Uvicorn:

uvicorn backend:app \--reload \--port 8000

The backend API will now be running at http://localhost:8000.

### **2\. Start the Streamlit Frontend**

1. Save the Streamlit code (the bottom portion of the provided script) into a file named frontend.py.  
2. Ensure that BACKEND\_URL in frontend.py is correctly pointing to http://localhost:8000.  
3. Open a *new* terminal window and navigate to the directory containing frontend.py.  
4. Run the Streamlit app:

streamlit run frontend.py

The Streamlit dashboard will typically open automatically in your browser at http://localhost:8501.

## **API Endpoints (Backend)**

The FastAPI backend exposes the following endpoints:

* GET /latest?base={currency}: Returns the latest exchange rates against the specified base currency (defaults to USD).  
* GET /history/pair?base={curr1}\&target={curr2}\&days={int}: Returns historical rate data for a specific currency pair over the last X days.  
* GET /history/group?currencies={curr1,curr2,...}\&days={int}: Returns historical rate data for a comma-separated list of currencies against the USD over the last X days.

## **Notes on CORS**

The FastAPI backend includes CORS (Cross-Origin Resource Sharing) middleware configured with allow\_origins=\["\*"\]. This allows the Streamlit app (running on a different port) to successfully make requests to it during development. **For production deployments, you should restrict allow\_origins to the specific URL where your Streamlit app is hosted.**
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta

def predict_demand(stock_history_records):
    """
    A simple demand forecasting model using Linear Regression.
    It takes the past 'STOCK_OUT' records for a product, calculates daily consumption,
    and tries to predict how much will be needed for the next 7 days.
    
    Args:
        stock_history_records: List of dictionaries or objects with 'timestamp' and 'quantity_changed'.
        Expected to only include 'STOCK_OUT' (sales/usage) records.
        
    Returns:
        Predicted quantity needed for the next 7 days.
    """
    if not stock_history_records or len(stock_history_records) < 3:
        # Not enough data for prediction
        return "Not enough data"
        
    try:
        # Prepare data for Simple Linear Regression
        # X will be the "day index" (e.g., day 1, day 2, day 3...)
        # y will be the quantity consumed on that day
        
        # 1. Organize data by day
        daily_usage = {}
        first_date = min([r.timestamp for r in stock_history_records]).date()
        
        for record in stock_history_records:
            day_index = (record.timestamp.date() - first_date).days
            # quantity_changed for STOCK_OUT might be negative or positive depending on implementation,
            # we want the absolute usage quantity.
            usage = abs(record.quantity_changed)
            
            if day_index in daily_usage:
                daily_usage[day_index] += usage
            else:
                daily_usage[day_index] = usage
                
        # Fill missing days with 0 usage
        max_day = max(daily_usage.keys())
        for d in range(max_day + 1):
            if d not in daily_usage:
                daily_usage[d] = 0
                
        X = np.array(list(daily_usage.keys())).reshape(-1, 1) # Feature (Days)
        y = np.array(list(daily_usage.values()))             # Target (Quantity Consumed)
        
        # 2. Train Linear Regression Model
        model = LinearRegression()
        model.fit(X, y)
        
        # 3. Predict average daily demand based on the trend line at the end of the period
        # We can predict the trend value at current day, or take an average of predicted next 7 days.
        next_7_days_indices = np.array([max_day + i for i in range(1, 8)]).reshape(-1, 1)
        predictions = model.predict(next_7_days_indices)
        
        # We ensure predicts are not negative
        predicted_total = max(0, sum(predictions))
        
        # Return suggested reorder quantity with some buffer
        return int(predicted_total * 1.2) # 20% safety buffer
        
    except Exception as e:
        print(f"ML Prediction Error: {e}")
        return "Error in prediction"

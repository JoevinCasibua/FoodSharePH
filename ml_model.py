import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import pickle
import os

def create_model():
    print("Generating synthetic historical sales data...")
    # Simulate 365 days of bakery sales data for 'Bread'
    np.random.seed(42)
    
    # Features: Day of week (0-6), Is Holiday (0/1), Weather index (0-bad, 1-good)
    days = 365
    dates = pd.date_range(start='2022-01-01', periods=days)
    day_of_week = dates.dayofweek
    is_holiday = np.random.choice([0, 1], size=days, p=[0.95, 0.05])
    weather_idx = np.random.uniform(0.5, 1.0, size=days)
    
    # Base demand varies by day of week (weekend higher)
    base_demand = [100, 90, 85, 95, 110, 150, 140] 
    demand = np.array([base_demand[d] for d in day_of_week])
    
    # Apply variance
    demand = demand * weather_idx + (is_holiday * 40)
    demand = demand + np.random.normal(0, 10, days)
    demand = np.clip(demand, 50, 250).astype(int)
    
    df = pd.DataFrame({
        'day_of_week': day_of_week,
        'is_holiday': is_holiday,
        'weather_index': weather_idx,
        'demand': demand
    })
    
    X = df[['day_of_week', 'is_holiday', 'weather_index']]
    y = df['demand']
    
    print("Training Random Forest Regressor...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    score = model.score(X_test, y_test)
    print(f"Model R^2 Score: {score:.2f}")
    
    # Save the model
    model_path = os.path.join(os.path.dirname(__file__), 'model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    print(f"Model saved to {model_path}")

def predict_demand(day_of_week, is_holiday, weather_index):
    model_path = os.path.join(os.path.dirname(__file__), 'model.pkl')
    if not os.path.exists(model_path):
        create_model()
        
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
        
    prediction = model.predict([[day_of_week, is_holiday, weather_index]])
    return int(prediction[0])

if __name__ == '__main__':
    create_model()

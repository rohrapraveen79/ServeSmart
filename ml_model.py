import sqlite3
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
from datetime import date, timedelta

def get_prediction(food_item):
    # Step 1 - Get data from database
    conn = sqlite3.connect('servesmart.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT quantity, date FROM sales WHERE food_item = ? ORDER BY date ASC',
        (food_item,)
    )
    rows = cursor.fetchall()
    conn.close()

    # Step 2 - Need at least 2 entries to predict
    if len(rows) < 2:
        return None, "Not enough data to predict. Add at least 2 entries."

    # Step 3 - Convert to pandas dataframe
    df = pd.DataFrame(rows, columns=['quantity', 'date'])

    # Step 4 - Convert date to day number (0,1,2,3...)
    df['day_number'] = range(len(df))

    # Step 5 - Prepare data for ML
    X = df[['day_number']]  # Input  (day numbers)
    y = df['quantity']       # Output (quantities sold)

    # Step 6 - Train the model
    model = LinearRegression()
    model.fit(X, y)

    # Step 7 - Predict next day
    next_day = len(df)
    prediction = model.predict([[next_day]])
    predicted_quantity = max(0, round(prediction[0]))

    # Step 8 - Calculate trend
    if len(df) >= 2:
        last = df['quantity'].iloc[-1]
        second_last = df['quantity'].iloc[-2]
        if last > second_last:
            trend = "increasing"
        elif last < second_last:
            trend = "decreasing"
        else:
            trend = "stable"
    else:
        trend = "stable"

    return predicted_quantity, trend


def get_best_worst_seller():
    conn = sqlite3.connect('servesmart.db')
    cursor = conn.cursor()

    # Get today's date
    today = str(date.today())

    # Best seller today
    cursor.execute('''
        SELECT food_item, SUM(quantity) as total
        FROM sales
        WHERE date = ?
        GROUP BY food_item
        ORDER BY total DESC
        LIMIT 1
    ''', (today,))
    best = cursor.fetchone()

    # Worst seller today
    cursor.execute('''
        SELECT food_item, SUM(quantity) as total
        FROM sales
        WHERE date = ?
        GROUP BY food_item
        ORDER BY total ASC
        LIMIT 1
    ''', (today,))
    worst = cursor.fetchone()

    conn.close()

    return best, worst
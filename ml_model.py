import psycopg2
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import numpy as np
from datetime import date, timedelta
from config import Config


def get_db():
    return psycopg2.connect(Config.DATABASE_URL)


def get_prediction(food_item, user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT quantity, date FROM sales WHERE food_item = %s AND user_id = %s ORDER BY date ASC',
        (food_item, user_id)
    )
    rows = cursor.fetchall()

    cursor.execute(
        'SELECT event_date, event_type FROM events WHERE user_id = %s',
        (user_id,)
    )
    events = cursor.fetchall()
    conn.close()

    if len(rows) < 3:
        return None, None, None, "Need at least 3 entries to predict."

    df = pd.DataFrame(rows, columns=['quantity', 'date'])
    df['date'] = pd.to_datetime(df['date'])
    df['day_number'] = range(len(df))
    df['day_of_week'] = df['date'].dt.dayofweek
    df['is_weekend'] = df['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)

    event_dates = [str(e[0]) for e in events]
    event_types = {str(e[0]): e[1] for e in events}
    df['is_event'] = df['date'].astype(str).apply(
        lambda x: 1 if x in event_dates else 0
    )
    df['is_exam'] = df['date'].astype(str).apply(
        lambda x: 1 if event_types.get(x) == 'exam' else 0
    )

    X = df[['day_number', 'day_of_week', 'is_weekend', 'is_event', 'is_exam']]
    y = df['quantity']

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)

    tomorrow = date.today() + timedelta(days=1)
    tomorrow_str = str(tomorrow)
    next_features = [[
        len(df),
        tomorrow.weekday(),
        1 if tomorrow.weekday() >= 5 else 0,
        1 if tomorrow_str in event_dates else 0,
        1 if event_types.get(tomorrow_str) == 'exam' else 0
    ]]

    prediction = max(0, round(model.predict(next_features)[0]))

    all_preds = []
    for i in range(10):
        m = RandomForestRegressor(n_estimators=100, random_state=i)
        m.fit(X, y)
        all_preds.append(max(0, round(m.predict(next_features)[0])))
    pred_range = (min(all_preds), max(all_preds))

    recent = df['quantity'].tail(3).tolist()
    if recent[-1] > recent[0]:
        trend = "increasing"
    elif recent[-1] < recent[0]:
        trend = "decreasing"
    else:
        trend = "stable"

    return prediction, trend, pred_range, None


def get_best_worst_seller(user_id):
    conn = get_db()
    cursor = conn.cursor()
    today = str(date.today())

    cursor.execute('''
        SELECT food_item, SUM(quantity) as total FROM sales
        WHERE date = %s AND user_id = %s
        GROUP BY food_item ORDER BY total DESC LIMIT 1
    ''', (today, user_id))
    best = cursor.fetchone()

    cursor.execute('''
        SELECT food_item, SUM(quantity) as total FROM sales
        WHERE date = %s AND user_id = %s
        GROUP BY food_item ORDER BY total ASC LIMIT 1
    ''', (today, user_id))
    worst = cursor.fetchone()
    conn.close()
    return best, worst


def get_graph_data(food_item, view_type, user_id):
    conn = get_db()
    cursor = conn.cursor()

    if view_type == 'today':
        cursor.execute('''
            SELECT date, SUM(quantity) FROM sales
            WHERE food_item = %s AND date = %s AND user_id = %s
            GROUP BY date
        ''', (food_item, str(date.today()), user_id))
    elif view_type == 'weekly':
        week_ago = str(date.today() - timedelta(days=7))
        cursor.execute('''
            SELECT date, SUM(quantity) FROM sales
            WHERE food_item = %s AND date >= %s AND user_id = %s
            GROUP BY date ORDER BY date ASC
        ''', (food_item, week_ago, user_id))
    elif view_type == 'monthly':
        month_ago = str(date.today() - timedelta(days=30))
        cursor.execute('''
            SELECT date, SUM(quantity) FROM sales
            WHERE food_item = %s AND date >= %s AND user_id = %s
            GROUP BY date ORDER BY date ASC
        ''', (food_item, month_ago, user_id))

    rows = cursor.fetchall()
    conn.close()
    return [str(r[0]) for r in rows], [r[1] for r in rows]


def get_all_food_items(user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT DISTINCT food_item FROM sales WHERE user_id = %s',
        (user_id,)
    )
    items = [row[0] for row in cursor.fetchall()]
    conn.close()
    return items
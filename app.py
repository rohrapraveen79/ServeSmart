from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import date
from ml_model import get_prediction, get_best_worst_seller

app = Flask(__name__)

# Database setup
def init_db():
    conn = sqlite3.connect('servesmart.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food_item TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            date TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Home route
@app.route('/')
def home():
    return render_template('index.html')

# Save sales data
@app.route('/add_sale', methods=['POST'])
def add_sale():
    food_item = request.form['food_item']
    quantity = request.form['quantity']
    today = str(date.today())

    conn = sqlite3.connect('servesmart.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO sales (food_item, quantity, date) VALUES (?, ?, ?)',
                   (food_item, quantity, today))
    conn.commit()
    conn.close()

    return redirect(url_for('home'))

# View all sales
@app.route('/sales')
def view_sales():
    conn = sqlite3.connect('servesmart.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM sales ORDER BY date DESC')
    sales = cursor.fetchall()
    conn.close()
    return render_template('sales.html', sales=sales)


    # Prediction route
@app.route('/predict', methods=['GET', 'POST'])
def predict():
    prediction = None
    trend = None
    food_item = None
    best, worst = get_best_worst_seller()

    if request.method == 'POST':
        food_item = request.form['food_item']
        prediction, trend = get_prediction(food_item)

    return render_template('predict.html',
                           prediction=prediction,
                           trend=trend,
                           food_item=food_item,
                           best=best,
                           worst=worst)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
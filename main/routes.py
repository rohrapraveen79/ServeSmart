from flask import render_template, request, redirect, url_for, jsonify, flash
from flask_login import login_required, current_user
from main import main_bp
from extensions import cache
from ml_model import get_prediction, get_best_worst_seller, get_graph_data, get_all_food_items
import psycopg2
from config import Config
from datetime import date


def get_db():
    return psycopg2.connect(Config.DATABASE_URL)


@main_bp.route('/')
@login_required
def home():
    return render_template('index.html')


@main_bp.route('/add_sale', methods=['POST'])
@login_required
def add_sale():
    food_item = request.form['food_item']
    quantity = request.form['quantity']
    today = str(date.today())

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO sales (food_item, quantity, date, user_id) VALUES (%s, %s, %s, %s)',
        (food_item, quantity, today, current_user.id)
    )
    conn.commit()
    conn.close()
    cache.clear()
    flash(f'Sale saved: {food_item} — {quantity} units', 'success')
    return redirect(url_for('main.home'))


@main_bp.route('/sales')
@login_required
def view_sales():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT * FROM sales WHERE user_id = %s ORDER BY date DESC',
        (current_user.id,)
    )
    sales = cursor.fetchall()
    conn.close()
    return render_template('sales.html', sales=sales)


@main_bp.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    prediction = None
    trend = None
    pred_range = None
    food_item = None
    error = None
    best, worst = get_best_worst_seller(current_user.id)

    if request.method == 'POST':
        food_item = request.form['food_item']
        cache_key = f'prediction_{current_user.id}_{food_item}'
        cached = cache.get(cache_key)
        if cached:
            prediction, trend, pred_range, error = cached
        else:
            prediction, trend, pred_range, error = get_prediction(
                food_item, current_user.id
            )
            if prediction is not None:
                cache.set(cache_key, (prediction, trend, pred_range, error))

    return render_template('predict.html',
                           prediction=prediction,
                           trend=trend,
                           pred_range=pred_range,
                           food_item=food_item,
                           error=error,
                           best=best,
                           worst=worst)


@main_bp.route('/dashboard')
@login_required
def dashboard():
    food_items = get_all_food_items(current_user.id)
    return render_template('dashboard.html', food_items=food_items)


@main_bp.route('/graph_data')
@login_required
def graph_data():
    food_item = request.args.get('food_item')
    view_type = request.args.get('view_type', 'weekly')
    cache_key = f'graph_{current_user.id}_{food_item}_{view_type}'
    cached = cache.get(cache_key)
    if cached:
        return jsonify(cached)
    labels, values = get_graph_data(food_item, view_type, current_user.id)
    result = {'labels': labels, 'values': values}
    cache.set(cache_key, result)
    return jsonify(result)


@main_bp.route('/calendar', methods=['GET', 'POST'])
@login_required
def calendar():
    if request.method == 'POST':
        event_date = request.form['event_date']
        event_name = request.form['event_name']
        event_type = request.form['event_type']
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO events (event_date, event_name, event_type, user_id) VALUES (%s, %s, %s, %s)',
            (event_date, event_name, event_type, current_user.id)
        )
        conn.commit()
        conn.close()
        cache.clear()
        flash('Event added!', 'success')
        return redirect(url_for('main.calendar'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT * FROM events WHERE user_id = %s ORDER BY event_date ASC',
        (current_user.id,)
    )
    events = cursor.fetchall()
    conn.close()
    return render_template('calendar.html', events=events)


@main_bp.route('/delete_event/<int:event_id>')
@login_required
def delete_event(event_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'DELETE FROM events WHERE id = %s AND user_id = %s',
        (event_id, current_user.id)
    )
    conn.commit()
    conn.close()
    cache.clear()
    return redirect(url_for('main.calendar'))
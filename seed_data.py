import psycopg2
from config import Config
from datetime import date, timedelta
import random

def seed():
    conn = psycopg2.connect(Config.DATABASE_URL)
    cursor = conn.cursor()

    cursor.execute('SELECT id FROM users LIMIT 1')
    user = cursor.fetchone()
    if not user:
        print("No user found! Please register first.")
        conn.close()
        return

    user_id = user[0]
    print(f"Seeding data for user_id: {user_id}")

    # Clear old data first
    cursor.execute('DELETE FROM sales WHERE user_id = %s', (user_id,))
    print("Cleared old data...")

    # Full canteen menu with realistic quantities
    food_items = {
        # Breakfast items
        'Vada Pav':          {'base': 150, 'variance': 40, 'peak': 'morning'},
        'Poha':              {'base': 120, 'variance': 35, 'peak': 'morning'},
        'Idli':              {'base': 100, 'variance': 30, 'peak': 'morning'},
        'Dosa':              {'base': 85,  'variance': 25, 'peak': 'morning'},
        'Upma':              {'base': 70,  'variance': 20, 'peak': 'morning'},
        'Bread Omelette':    {'base': 60,  'variance': 20, 'peak': 'morning'},
        'Puri Bhaji':        {'base': 90,  'variance': 28, 'peak': 'morning'},
        'Medu Vada':         {'base': 75,  'variance': 22, 'peak': 'morning'},
        'Uttapam':           {'base': 65,  'variance': 20, 'peak': 'morning'},
        'Paratha':           {'base': 80,  'variance': 25, 'peak': 'morning'},

        # Lunch - Veg
        'Veg Thali':         {'base': 180, 'variance': 50, 'peak': 'lunch'},
        'Dal Rice':          {'base': 140, 'variance': 40, 'peak': 'lunch'},
        'Rajma Rice':        {'base': 110, 'variance': 35, 'peak': 'lunch'},
        'Chole Rice':        {'base': 100, 'variance': 30, 'peak': 'lunch'},
        'Paneer Butter Masala': {'base': 95, 'variance': 30, 'peak': 'lunch'},
        'Palak Paneer':      {'base': 85,  'variance': 25, 'peak': 'lunch'},
        'Veg Pulao':         {'base': 90,  'variance': 28, 'peak': 'lunch'},
        'Jeera Rice':        {'base': 75,  'variance': 22, 'peak': 'lunch'},
        'Mix Veg Curry':     {'base': 80,  'variance': 25, 'peak': 'lunch'},
        'Kadhi Chawal':      {'base': 70,  'variance': 20, 'peak': 'lunch'},
        'Sambar Rice':       {'base': 85,  'variance': 25, 'peak': 'lunch'},
        'Baingan Bharta':    {'base': 60,  'variance': 18, 'peak': 'lunch'},
        'Aloo Gobi':         {'base': 65,  'variance': 20, 'peak': 'lunch'},
        'Veg Biryani':       {'base': 130, 'variance': 38, 'peak': 'lunch'},

        # Lunch - Non Veg
        'Non Veg Thali':     {'base': 160, 'variance': 45, 'peak': 'lunch'},
        'Chicken Curry Rice':{'base': 140, 'variance': 40, 'peak': 'lunch'},
        'Egg Rice':          {'base': 110, 'variance': 32, 'peak': 'lunch'},
        'Chicken Biryani':   {'base': 150, 'variance': 45, 'peak': 'lunch'},
        'Mutton Curry':      {'base': 80,  'variance': 25, 'peak': 'lunch'},
        'Fish Curry Rice':   {'base': 90,  'variance': 28, 'peak': 'lunch'},
        'Egg Curry':         {'base': 100, 'variance': 30, 'peak': 'lunch'},
        'Chicken Masala':    {'base': 95,  'variance': 30, 'peak': 'lunch'},
        'Keema Rice':        {'base': 85,  'variance': 25, 'peak': 'lunch'},
        'Egg Bhurji':        {'base': 75,  'variance': 22, 'peak': 'lunch'},

        # Snacks
        'Samosa':            {'base': 80,  'variance': 25, 'peak': 'snack'},
        'Kachori':           {'base': 60,  'variance': 18, 'peak': 'snack'},
        'Bread Pakoda':      {'base': 70,  'variance': 22, 'peak': 'snack'},
        'Veg Puff':          {'base': 65,  'variance': 20, 'peak': 'snack'},
        'Paneer Puff':       {'base': 55,  'variance': 18, 'peak': 'snack'},
        'Egg Puff':          {'base': 60,  'variance': 20, 'peak': 'snack'},
        'Misal Pav':         {'base': 95,  'variance': 30, 'peak': 'snack'},
        'Pav Bhaji':         {'base': 110, 'variance': 32, 'peak': 'snack'},
        'Bhel Puri':         {'base': 75,  'variance': 22, 'peak': 'snack'},
        'Sev Puri':          {'base': 65,  'variance': 20, 'peak': 'snack'},
        'Pani Puri':         {'base': 85,  'variance': 25, 'peak': 'snack'},
        'Dabeli':            {'base': 70,  'variance': 22, 'peak': 'snack'},
        'Spring Roll':       {'base': 50,  'variance': 15, 'peak': 'snack'},
        'Frankie':           {'base': 80,  'variance': 25, 'peak': 'snack'},
        'Sandwich':          {'base': 90,  'variance': 28, 'peak': 'snack'},

        # Beverages
        'Tea':               {'base': 200, 'variance': 50, 'peak': 'morning'},
        'Coffee':            {'base': 90,  'variance': 30, 'peak': 'morning'},
        'Cold Coffee':       {'base': 60,  'variance': 20, 'peak': 'snack'},
        'Lassi':             {'base': 70,  'variance': 22, 'peak': 'lunch'},
        'Buttermilk':        {'base': 80,  'variance': 25, 'peak': 'lunch'},
        'Lemonade':          {'base': 75,  'variance': 22, 'peak': 'snack'},
        'Mango Shake':       {'base': 55,  'variance': 18, 'peak': 'snack'},
        'Sugarcane Juice':   {'base': 65,  'variance': 20, 'peak': 'snack'},

        # Desserts
        'Gulab Jamun':       {'base': 70,  'variance': 22, 'peak': 'lunch'},
        'Kheer':             {'base': 60,  'variance': 18, 'peak': 'lunch'},
        'Halwa':             {'base': 55,  'variance': 16, 'peak': 'lunch'},
        'Ice Cream':         {'base': 80,  'variance': 25, 'peak': 'snack'},
        'Rasgulla':          {'base': 50,  'variance': 15, 'peak': 'lunch'},
    }

    # Generate 180 days of data
    today = date.today()
    start_date = today - timedelta(days=180)

    entries = []
    current_date = start_date

    while current_date <= today:
        day_of_week = current_date.weekday()

        # Skip Sundays
        if day_of_week == 6:
            current_date += timedelta(days=1)
            continue

        # Day multiplier
        if day_of_week == 0:   day_mult = 1.2   # Monday busy
        elif day_of_week == 4: day_mult = 1.15  # Friday busy
        elif day_of_week == 5: day_mult = 0.5   # Saturday slow
        else:                  day_mult = 1.0

        # Month multiplier
        month = current_date.month
        if month in [10, 11]:   month_mult = 0.75  # Exam season
        elif month in [12]:     month_mult = 0.6   # Winter break
        elif month in [1, 2]:   month_mult = 1.15  # New semester
        elif month in [3]:      month_mult = 0.8   # End sem exams
        else:                   month_mult = 1.0

        for food, config in food_items.items():
            base     = config['base']
            variance = config['variance']

            quantity = int(
                base
                * day_mult
                * month_mult
                + random.randint(-variance, variance)
                + random.gauss(0, variance * 0.3)
            )
            quantity = max(5, quantity)
            entries.append((food, quantity, str(current_date), user_id))

        current_date += timedelta(days=1)

    # Insert in batches
    batch_size = 500
    for i in range(0, len(entries), batch_size):
        batch = entries[i:i+batch_size]
        cursor.executemany(
            'INSERT INTO sales (food_item, quantity, date, user_id) VALUES (%s, %s, %s, %s)',
            batch
        )
        print(f"Inserted {min(i+batch_size, len(entries))}/{len(entries)} entries...")

    conn.commit()
    conn.close()

    print(f"\n✅ Successfully inserted {len(entries)} sales entries!")
    print(f"📊 Data spans from {start_date} to {today}")
    print(f"🍽️  Total food items: {len(food_items)}")
    print(f"\n📋 Categories:")
    print(f"   🌅 Breakfast: 10 items")
    print(f"   🥗 Veg Lunch: 14 items")
    print(f"   🍗 Non-Veg Lunch: 10 items")
    print(f"   🍟 Snacks: 15 items")
    print(f"   ☕ Beverages: 8 items")
    print(f"   🍮 Desserts: 5 items")
    print(f"\nNow visit http://127.0.0.1:5000 to see your data!")

if __name__ == '__main__':
    seed()
from flask import Flask
from config import Config
from extensions import login_manager, cache
import psycopg2


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    login_manager.init_app(app)
    cache.init_app(app)

    from auth import auth_bp
    from main import main_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp)

    with app.app_context():
        init_db()
        # Make enumerate available in templates
    app.jinja_env.globals.update(enumerate=enumerate)

    return app


def init_db():
    conn = psycopg2.connect(Config.DATABASE_URL)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(80) UNIQUE NOT NULL,
            email VARCHAR(120) UNIQUE NOT NULL,
            password_hash VARCHAR(256) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id SERIAL PRIMARY KEY,
            food_item VARCHAR(100) NOT NULL,
            quantity INTEGER NOT NULL,
            date DATE NOT NULL,
            user_id INTEGER REFERENCES users(id),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id SERIAL PRIMARY KEY,
            event_date DATE NOT NULL,
            event_name VARCHAR(100) NOT NULL,
            event_type VARCHAR(50) NOT NULL,
            user_id INTEGER REFERENCES users(id)
        )
    ''')

    conn.commit()
    conn.close()


app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
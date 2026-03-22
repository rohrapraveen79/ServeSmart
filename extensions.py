from flask_login import LoginManager
from flask_caching import Cache

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please login to access ServeSmart'
login_manager.login_message_category = 'warning'

cache = Cache()
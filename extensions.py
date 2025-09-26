from flask_login import LoginManager

# Create a login manager instance
login_manager = LoginManager()
login_manager.login_view = "users.login"  # default login page

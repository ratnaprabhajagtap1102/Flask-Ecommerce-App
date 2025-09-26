from flask import Flask, render_template, request, redirect, url_for
from extensions import login_manager  

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Step 2: initialize login manager
login_manager.init_app(app)

# Step 3: import blueprints AFTER login_manager is initialized
from routes.users.users import users_bp
from routes.products.products import products_bp
from routes.orders.orders import orders_bp

# Step 4: register blueprints
app.register_blueprint(users_bp, url_prefix="/users")
app.register_blueprint(products_bp, url_prefix="/products")
app.register_blueprint(orders_bp, url_prefix="/orders")

@app.route("/")
def home():
    return render_template("users/home.html")


if __name__ == "__main__":
    app.run(debug=True)

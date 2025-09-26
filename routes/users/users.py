import pandas as pd
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from excel_utils import read_excel, write_excel
from extensions import login_manager  


users_bp = Blueprint("users", __name__, template_folder='../../templates/users')

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, id, username, password, email, role):
        self.id = id
        self.username = username
        self.password = password
        self.email = email
        self.role = role

# Login loader
@login_manager.user_loader
def load_user(user_id):
    df = read_excel("Users")
    user_row = df[df["UserID"]==int(user_id)]
    if not user_row.empty:
        row = user_row.iloc[0]
        return User(row.UserID, row.Username, row.Password, row.Email, row.Role)
    return None

# Register
@users_bp.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        email = request.form["email"]
        role = request.form["role"].strip().title()  # -> "Customer", "Seller", or "Admin"

        df = read_excel("Users")
        if username in df["Username"].values:
            flash("Username already exists", "danger")
            return redirect(url_for("users.register"))

        new_user = {
            "UserID": len(df)+1,
            "Username": username,
            "Password": password,
            "Email": email,
            "Role": role
        }
        df = pd.concat([df, pd.DataFrame([new_user])], ignore_index=True)
        write_excel(df, "Users")
        flash("Registration successful", "success")
        return redirect(url_for("users.login"))
    return render_template("register.html")

# Login
@users_bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        df = read_excel("Users")
        user_row = df[df["Username"]==username]
        if not user_row.empty:
            row = user_row.iloc[0]
            if check_password_hash(row["Password"], password):
                user_obj = User(row.UserID, row.Username, row.Password, row.Email, row.Role)
                login_user(user_obj)
                session["user_id"] = int(row.UserID)
                session["username"] = row.Username
                session["role"] = row.Role.strip().title()

                return redirect(url_for("users.dashboard"))
        flash("Invalid credentials", "danger")
    return render_template("login.html")

@users_bp.route("/manage", methods=["GET"])
def manage_users():
    # Only allow admin
    if session.get("role") != "Admin":
        flash("Access denied!", "error")
        return redirect(url_for("users.login"))

    df = read_excel("Users")  # Read Excel sheet for users
    users = df.to_dict(orient="records")
    
    return render_template("users/manage_users.html", users=users)


# Dashboard
@users_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=current_user)

# Logout
@users_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("users.login"))

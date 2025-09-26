from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_required, current_user
from excel_utils import read_excel, write_excel
import pandas as pd

products_bp = Blueprint("products", __name__, template_folder='../../templates/products')

# Show all products
@products_bp.route("/")
def view_products():
    df = read_excel("Products")
    products = df.to_dict(orient="records")
    return render_template('products/products.html', products=products)

# Add product (Seller only)
@products_bp.route("/add", methods=["POST"])
def add_product():
    # Read form data
    name = request.form["name"]
    price = float(request.form["price"])
    stock = int(request.form["stock"])
    seller_id = session["user_id"]

    # Save to Excel
    df = read_excel("Products")
    new_id = df["ProductID"].max() + 1 if not df.empty else 1
    new_product = {"ProductID": new_id, "Name": name, "Price": price, "Stock": stock, "SellerID": seller_id}
    df = pd.concat([df, pd.DataFrame([new_product])], ignore_index=True)
    write_excel(df, "Products")

    flash("Product added successfully!", "success")
    return redirect(url_for('products.view_products'))  # ✅ Correct endpoint

@products_bp.route("/update/<int:product_id>", methods=["GET", "POST"])
def update_product(product_id):
    df = read_excel("Products")

    product = df[df["ProductID"] == product_id]
    if product.empty:
        flash("Product not found.", "error")
        return redirect(url_for("products.view_products"))

    if request.method == "POST":
        # Get new values from form
        new_price = float(request.form["price"])
        new_stock = int(request.form["stock"])

        # Update DataFrame
        df.loc[df["ProductID"] == product_id, "Price"] = new_price
        df.loc[df["ProductID"] == product_id, "Stock"] = new_stock

        # Save back to Excel
        write_excel(df, "Products")

        flash("Product updated successfully!", "success")
        return redirect(url_for("products.view_products"))

    # Render edit form
    product = product.iloc[0].to_dict()
    return render_template("products/update_product.html", product=product)


@products_bp.route("/delete/<int:product_id>", methods=["POST"])
def delete_product(product_id):
    # Only Admin can delete products
    if session.get("role") != "Admin":
        flash("Access denied!", "error")
        return redirect(url_for("users.dashboard"))

    df = read_excel("Products")
    # Check if product exists
    idx = df.index[df["ProductID"] == product_id].tolist()
    if not idx:
        flash("Product not found!", "error")
        return redirect(url_for("products.view_products"))

    # Drop the product
    df = df.drop(idx[0]).reset_index(drop=True)
    write_excel(df, "Products")

    flash("Product deleted successfully!", "success")
    return redirect(url_for("products.view_products"))

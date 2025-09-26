from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_required, current_user
from excel_utils import read_excel, write_excel
import pandas as pd
from datetime import datetime

orders_bp = Blueprint("orders", __name__, template_folder='../../templates/orders')

# Place order
@orders_bp.route("/place/<int:product_id>", methods=["POST"])
@login_required
def place_order(product_id):
    if current_user.role != "Customer":
        flash("Only customers can place orders.", "danger")
        return redirect(url_for("products.all_products"))

    quantity = int(request.form["quantity"])
    df_products = read_excel("Products")
    product = df_products[df_products["ProductID"]==product_id].iloc[0]

    if quantity > product["Stock"]:
        flash("Not enough stock", "danger")
    else:
        df_products.loc[df_products["ProductID"]==product_id, "Stock"] -= quantity
        write_excel(df_products, "Products")

        df_orders = read_excel("Orders")
        new_order = {
            "OrderID": len(df_orders)+1,
            "UserID": current_user.id,
            "ProductID": product_id,
            "Quantity": quantity,
            "OrderDate": datetime.now()
        }
        df_orders = pd.concat([df_orders, pd.DataFrame([new_order])], ignore_index=True)
        write_excel(df_orders, "Orders")
        flash("Order placed successfully", "success")
    return redirect(url_for("orders.my_orders"))


@orders_bp.route("/all", methods=["GET"])
def all_orders():
    # Only admin can access
    if session.get("role") != "Admin":
        flash("Access denied!", "error")
        return redirect(url_for("users.login"))

    df_orders = read_excel("Orders")
    df_users = read_excel("Users")
    df_products = read_excel("Products")

    # Merge data for display
    orders = []
    for _, row in df_orders.iterrows():
        customer = df_users[df_users["UserID"] == row["UserID"]]["Username"].values[0]
        product = df_products[df_products["ProductID"] == row["ProductID"]]["Name"].values[0]
        seller = df_users[df_users["UserID"] == df_products[df_products["ProductID"] == row["ProductID"]]["SellerID"].values[0]]["Username"].values[0]

        orders.append({
            "OrderID": row["OrderID"],
            "ProductName": product,
            "Quantity": row["Quantity"],
            "OrderDate": row["OrderDate"],
            "CustomerName": customer,
            "SellerName": seller
        })

    return render_template("orders/orders.html", orders=orders)

@orders_bp.route("/my")
def my_orders():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please log in to view your orders.", "error")
        return redirect(url_for("users.login"))

    df_orders = read_excel("Orders")
    df_products = read_excel("Products")

    # Filter only this user's orders
    my_orders = df_orders[df_orders["UserID"] == user_id]

    # Join with product details
    merged = my_orders.merge(df_products, on="ProductID", how="left")

    return render_template("orders/my_orders.html", orders=merged.to_dict(orient="records"))

@orders_bp.route("/cancel/<int:order_id>", methods=["POST"])
def cancel_order(order_id):
    user_id = session.get("user_id")

    if not user_id:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    df = read_excel("Orders")

    # Check if order belongs to this user
    order = df[(df["OrderID"] == order_id) & (df["UserID"] == user_id)]

    if order.empty:
        flash("Order not found or not yours.", "error")
        return redirect(url_for("orders.my_orders"))

    # Remove the order
    df = df[df["OrderID"] != order_id]
    write_excel(df, "Orders")

    flash("Order canceled successfully!", "success")
    return redirect(url_for("orders.my_orders"))

@orders_bp.route("/history")
def order_history():
    user_id = session.get("user_id")

    if not user_id:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    # Load orders from Excel
    orders_df = read_excel("Orders")
    products_df = read_excel("Products")

    # Filter only this customer's orders
    user_orders = orders_df[orders_df["UserID"] == user_id]

    # Merge with products to get names
    merged = user_orders.merge(products_df, on="ProductID", how="left")

    orders = merged.to_dict(orient="records")

    return render_template("orders/history.html", orders=orders)




# View orders
@orders_bp.route("/")
@login_required
def view_orders():
    df_orders = read_excel("Orders")
    df_products = read_excel("Products")

    if current_user.role == "Admin":
        orders = df_orders.to_dict(orient="records")
    else:
        orders = df_orders[df_orders["UserID"]==current_user.id].to_dict(orient="records")

    # Add product names
    for o in orders:
        product = df_products[df_products["ProductID"]==o["ProductID"]]
        if not product.empty:
            o["ProductName"] = product.iloc[0]["Name"]
    return render_template('orders/orders.html', orders=orders)

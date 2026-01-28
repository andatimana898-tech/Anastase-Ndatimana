from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = "secret123"

PRODUCTS = [
    {"id": 1, "name": "Apple", "price": 2},
    {"id": 2, "name": "Banana", "price": 1},
    {"id": 3, "name": "Orange", "price": 3},
]


@app.route("/")
def index():
    return render_template("index.html", products=PRODUCTS)


@app.route("/add/<int:product_id>")
def add_to_cart(product_id):
    cart = session.get("cart", [])

    for p in PRODUCTS:
        if p["id"] == product_id:
            cart.append(p)

    session["cart"] = cart
    return redirect("/")


@app.route("/cart")
def cart():
    cart = session.get("cart", [])
    total = sum(item["price"] for item in cart)
    return render_template("cart.html", cart=cart, total=total)


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = session.get("cart", [])
    total = sum(item["price"] for item in cart)

    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]
        address = request.form["address"]

        conn = sqlite3.connect("store.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO orders (name, phone, address, products, total, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name,
            phone,
            address,
            json.dumps(cart),
            total,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()
        conn.close()

        session["cart"] = []
        return "✅ Order placed successfully!"

    return render_template("checkout.html", total=total)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)


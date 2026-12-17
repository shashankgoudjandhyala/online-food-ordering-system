from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3, os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
DB = os.path.join(os.path.dirname(__file__), "foodie.db")

MENU = [
    (1, "Classic Cheese Burger", "Juicy grilled patty, cheddar, lettuce & house sauce.", 189, "🍔", "Burgers", "Popular"),
    (2, "Margherita Pizza", "Fresh mozzarella, basil and rich tomato sauce.", 249, "🍕", "Pizza", "Bestseller"),
    (3, "Crispy Peri Peri Fries", "Golden fries tossed in our signature peri peri spice.", 119, "🍟", "Sides", "Spicy"),
    (4, "Creamy White Sauce Pasta", "Penne pasta in a silky parmesan cream sauce.", 229, "🍝", "Pasta", "Chef's pick"),
    (5, "Chocolate Lava Cake", "Warm chocolate cake with a gooey centre.", 139, "🍫", "Desserts", "Sweet"),
    (6, "Mango Smoothie", "A chilled blend of ripe mango and creamy yogurt.", 99, "🥭", "Drinks", "Fresh"),
    (7, "Paneer Tikka Wrap", "Smoky paneer, crunchy veggies and mint mayo.", 179, "🌯", "Wraps", "Veg"),
    (8, "Loaded Nachos", "Crunchy nachos with cheese, salsa and jalapeños.", 159, "🧀", "Sides", "Shareable"),
]

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT DEFAULT 'customer')""")
        con.execute("""CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            items TEXT NOT NULL, total REAL NOT NULL, status TEXT DEFAULT 'Order received',
            address TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id))""")
        admin = con.execute("SELECT id FROM users WHERE email=?", ("admin@foodie.com",)).fetchone()
        if not admin:
            con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                        ("Foodie Admin", "admin@foodie.com", generate_password_hash("Admin123!"), "admin"))

@app.context_processor
def inject_globals():
    return {"cart_count": sum(session.get("cart", {}).values()), "current_user": session.get("user")}

@app.route("/")
def index():
    return render_template("index.html", menu=MENU)

@app.route("/menu")
def menu():
    category = request.args.get("category", "All")
    q = request.args.get("q", "").lower()
    categories = ["All"] + sorted(set(item[5] for item in MENU))
    items = [m for m in MENU if (category == "All" or m[5] == category) and (q in m[1].lower() or q in m[2].lower())]
    return render_template("menu.html", menu=items, categories=categories, active=category, q=q)

@app.post("/add/<int:item_id>")
def add(item_id):
    if not any(m[0] == item_id for m in MENU):
        flash("That menu item is unavailable.", "error")
        return redirect(url_for("menu"))
    cart = session.get("cart", {})
    key = str(item_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    flash("Added to your cart!", "success")
    return redirect(request.referrer or url_for("menu"))

@app.route("/cart")
def cart():
    cart_data = []
    total = 0
    for m in MENU:
        qty = session.get("cart", {}).get(str(m[0]), 0)
        if qty:
            subtotal = m[3] * qty
            total += subtotal
            cart_data.append({"id":m[0],"name":m[1],"price":m[3],"emoji":m[4],"qty":qty,"subtotal":subtotal})
    return render_template("cart.html", items=cart_data, total=total)

@app.post("/cart/update/<int:item_id>")
def update_cart(item_id):
    qty = int(request.form.get("qty", 1))
    cart = session.get("cart", {})
    if qty <= 0: cart.pop(str(item_id), None)
    else: cart[str(item_id)] = min(qty, 20)
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name, email, password = request.form["name"].strip(), request.form["email"].strip().lower(), request.form["password"]
        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "error")
        else:
            try:
                with connect() as con:
                    con.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                                (name,email,generate_password_hash(password)))
                flash("Account created. Please log in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("An account with that email already exists.", "error")
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        with connect() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password"], request.form["password"]):
            session["user"] = {"id":user["id"],"name":user["name"],"email":user["email"],"role":user["role"]}
            flash("Welcome back!", "success")
            return redirect(url_for("admin") if user["role"] == "admin" else url_for("index"))
        flash("Invalid email or password.", "error")
    return render_template("auth.html", mode="login")

@app.get("/logout")
def logout():
    session.pop("user", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

@app.route("/checkout", methods=["GET","POST"])
def checkout():
    if not session.get("user"):
        flash("Please log in before checkout.", "error")
        return redirect(url_for("login"))
    cart = session.get("cart", {})
    selected = [m for m in MENU if cart.get(str(m[0]), 0)]
    total = sum(m[3] * cart[str(m[0])] for m in selected)
    if not selected:
        return redirect(url_for("cart"))
    if request.method == "POST":
        address = request.form.get("address", "").strip()
        if len(address) < 10:
            flash("Please enter a complete delivery address.", "error")
        else:
            summary = "; ".join(f"{m[1]} x{cart[str(m[0])]}" for m in selected)
            with connect() as con:
                con.execute("INSERT INTO orders(user_id,items,total,address) VALUES(?,?,?,?)",
                            (session["user"]["id"],summary,total,address))
            session["cart"] = {}
            flash("Your order has been placed successfully!", "success")
            return redirect(url_for("orders"))
    return render_template("checkout.html", total=total, selected=selected, cart=cart)

@app.get("/orders")
def orders():
    if not session.get("user"):
        return redirect(url_for("login"))
    with connect() as con:
        rows = con.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC",
                            (session["user"]["id"],)).fetchall()
    return render_template("orders.html", orders=rows)

@app.route("/admin")
def admin():
    if not session.get("user") or session["user"]["role"] != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("login"))
    with connect() as con:
        orders = con.execute("""SELECT orders.*, users.name, users.email FROM orders
                              JOIN users ON users.id=orders.user_id ORDER BY orders.id DESC""").fetchall()
        stats = con.execute("SELECT COUNT(*), COALESCE(SUM(total),0) FROM orders").fetchone()
    return render_template("admin.html", orders=orders, stats=stats)

@app.post("/admin/status/<int:order_id>")
def update_status(order_id):
    if not session.get("user") or session["user"]["role"] != "admin":
        return redirect(url_for("login"))
    status = request.form.get("status")
    allowed = ["Order received","Preparing","Out for delivery","Delivered","Cancelled"]
    if status in allowed:
        with connect() as con:
            con.execute("UPDATE orders SET status=? WHERE id=?", (status,order_id))
    return redirect(url_for("admin"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

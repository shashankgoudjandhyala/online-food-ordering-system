# Foodie — Online Food Ordering System

A responsive Flask food-ordering demo with a premium animated UI, customer accounts, cart, checkout, order history and admin order management.

## Features
- Responsive restaurant landing page and searchable/categorized menu
- Animated hero, floating food art, hover interactions, scroll reveals and marquee
- Registration/login with hashed passwords
- Session-based shopping cart
- Checkout with delivery address (demo only; no real payment gateway)
- Customer order history
- Admin dashboard and order status updates

## Requirements
- Python 3.9+
- pip

## Run on Windows
```powershell
cd Foodie-Online-Food-Ordering-System
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py app.py
```
Open http://127.0.0.1:5000

## Demo admin
- Email: `admin@foodie.com`
- Password: `Admin123!`

Change the default admin password and `SECRET_KEY` before any real deployment.

## Database
SQLite database (`foodie.db`) is created automatically on first run. It is ideal for a simple local college demonstration. To use MySQL for a submission/deployment, replace the connection helper and adapt the schema to your MySQL server.

## Important
This is an educational demo. Checkout does not process payments, and delivery status is updated manually by the admin. Do not deploy with the development server or default secret key.

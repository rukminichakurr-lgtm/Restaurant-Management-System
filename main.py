"""
Restaurant Management System
Python + MySQL | Beginner-friendly academic project
"""

from decimal import Decimal
import os
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "restaurant_db"),
}

def connect():
    return mysql.connector.connect(**DB_CONFIG)

def setup_database():
    """Create tables if they do not already exist."""
    connection = connect()
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu_items (
            item_id INT AUTO_INCREMENT PRIMARY KEY,
            item_name VARCHAR(100) NOT NULL UNIQUE,
            category VARCHAR(50) NOT NULL,
            price DECIMAL(10,2) NOT NULL,
            available BOOLEAN NOT NULL DEFAULT TRUE
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INT AUTO_INCREMENT PRIMARY KEY,
            customer_name VARCHAR(100) NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_amount DECIMAL(10,2) NOT NULL DEFAULT 0
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INT AUTO_INCREMENT PRIMARY KEY,
            order_id INT NOT NULL,
            item_id INT NOT NULL,
            quantity INT NOT NULL,
            unit_price DECIMAL(10,2) NOT NULL,
            line_total DECIMAL(10,2) NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (item_id) REFERENCES menu_items(item_id)
        )
    """)
    connection.commit()
    cursor.close()
    connection.close()

def show_menu():
    connection = connect()
    cursor = connection.cursor()
    cursor.execute("SELECT item_id, item_name, category, price FROM menu_items WHERE available=TRUE ORDER BY category, item_name")
    rows = cursor.fetchall()
    print("\n--- RESTAURANT MENU ---")
    if not rows:
        print("No menu items yet. Add an item first.")
    for item_id, name, category, price in rows:
        print(f"{item_id:>3} | {name:<25} | {category:<15} | ₹{price}")
    cursor.close()
    connection.close()

def add_menu_item():
    name = input("Item name: ").strip()
    category = input("Category: ").strip()
    try:
        price = Decimal(input("Price (₹): ").strip())
        if not name or not category or price <= 0:
            raise ValueError
    except Exception:
        print("Please enter a name, category, and positive price.")
        return
    connection = connect()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "INSERT INTO menu_items (item_name, category, price) VALUES (%s, %s, %s)",
            (name, category, price)
        )
        connection.commit()
        print("Menu item added successfully.")
    except Error as error:
        print(f"Could not add item: {error}")
    finally:
        cursor.close()
        connection.close()

def place_order():
    customer = input("Customer name: ").strip()
    if not customer:
        print("Customer name is required.")
        return
    show_menu()
    basket = {}
    while True:
        raw_id = input("Enter item ID (or 0 to finish): ").strip()
        if raw_id == "0":
            break
        try:
            item_id = int(raw_id)
            quantity = int(input("Quantity: ").strip())
            if quantity <= 0:
                raise ValueError
        except ValueError:
            print("Enter a valid item ID and positive quantity.")
            continue
        basket[item_id] = basket.get(item_id, 0) + quantity

    if not basket:
        print("No items selected; order cancelled.")
        return

    connection = connect()
    cursor = connection.cursor()
    try:
        prices = {}
        for item_id in basket:
            cursor.execute(
                "SELECT item_name, price FROM menu_items WHERE item_id=%s AND available=TRUE",
                (item_id,)
            )
            row = cursor.fetchone()
            if not row:
                print(f"Item {item_id} is unavailable. Order cancelled.")
                connection.rollback()
                return
            prices[item_id] = (row[0], Decimal(str(row[1])))

        total = sum(prices[item_id][1] * qty for item_id, qty in basket.items())
        cursor.execute(
            "INSERT INTO orders (customer_name, total_amount) VALUES (%s, %s)",
            (customer, total)
        )
        order_id = cursor.lastrowid
        for item_id, quantity in basket.items():
            unit_price = prices[item_id][1]
            line_total = unit_price * quantity
            cursor.execute("""
                INSERT INTO order_items
                (order_id, item_id, quantity, unit_price, line_total)
                VALUES (%s, %s, %s, %s, %s)
            """, (order_id, item_id, quantity, unit_price, line_total))
        connection.commit()
        print_bill(cursor, order_id, customer, basket, prices, total)
    except Error as error:
        connection.rollback()
        print(f"Order could not be saved: {error}")
    finally:
        cursor.close()
        connection.close()

def print_bill(cursor, order_id, customer, basket, prices, total):
    print("\n" + "=" * 42)
    print("           RESTAURANT BILL")
    print("=" * 42)
    print(f"Order ID: {order_id}\nCustomer: {customer}")
    print("-" * 42)
    for item_id, quantity in basket.items():
        name, price = prices[item_id]
        print(f"{name[:20]:<20} x{quantity:<3} ₹{price * quantity:>9.2f}")
    print("-" * 42)
    print(f"{'TOTAL':<25} ₹{total:>9.2f}")
    print("=" * 42)

def order_history():
    connection = connect()
    cursor = connection.cursor()
    cursor.execute("SELECT order_id, customer_name, order_date, total_amount FROM orders ORDER BY order_id DESC")
    rows = cursor.fetchall()
    print("\n--- ORDER HISTORY ---")
    if not rows:
        print("No orders recorded.")
    for row in rows:
        print(f"#{row[0]} | {row[1]} | {row[2]} | ₹{row[3]}")
    cursor.close()
    connection.close()

def main():
    try:
        setup_database()
    except Error as error:
        print("Database connection failed.")
        print("Check MySQL is running and DB_CONFIG / environment variables are correct.")
        print(f"Details: {error}")
        return

    while True:
        print("""
========== RESTAURANT MANAGEMENT SYSTEM ==========
1. View menu
2. Add menu item
3. Place customer order / Generate bill
4. View order history
5. Exit
""")
        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                show_menu()
            elif choice == "2":
                add_menu_item()
            elif choice == "3":
                place_order()
            elif choice == "4":
                order_history()
            elif choice == "5":
                print("Thank you for using the Restaurant Management System.")
                break
            else:
                print("Choose a number from 1 to 5.")
        except Error as error:
            print(f"Database error: {error}")

if __name__ == "__main__":
    main()

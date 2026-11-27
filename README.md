# Restaurant Management System

A console-based restaurant operations project built with **Python** and **MySQL**. It helps manage menu items, record customer orders, calculate bills, and view order history.

## Features
- View available food items and prices
- Add new menu items
- Place customer orders with quantities
- Calculate and print an itemized bill
- Save orders and order details in MySQL
- View previous orders
- Uses parameterized SQL queries for database operations

## Technology
- Python 3.10+
- MySQL 8+
- `mysql-connector-python`

## Setup

1. Install Python and MySQL.
2. Open MySQL Workbench or the MySQL command line.
3. Run `database.sql` to create the database, tables, and sample menu.
4. Install the dependency:

   ```bash
   pip install -r requirements.txt
   ```

5. Configure database credentials. You may edit `DB_CONFIG` in `main.py`, or set environment variables:

   **Windows PowerShell**
   ```powershell
   $env:DB_HOST="localhost"
   $env:DB_USER="root"
   $env:DB_PASSWORD="your_mysql_password"
   $env:DB_NAME="restaurant_db"
   ```

   **Linux / macOS**
   ```bash
   export DB_HOST=localhost
   export DB_USER=root
   export DB_PASSWORD='your_mysql_password'
   export DB_NAME=restaurant_db
   ```

6. Run:

   ```bash
   python main.py
   ```

## Database design
- `menu_items`: menu name, category, price, availability
- `orders`: customer, date, total
- `order_items`: items and quantities belonging to each order

The `orders` and `order_items` tables have a one-to-many relationship. Item prices are stored with each order line so that the bill remains accurate even if the menu price changes later.

## Project flow
1. The user selects an operation from the menu.
2. Python sends parameterized SQL queries to MySQL.
3. The order total is calculated using `Decimal` for money values.
4. The order and its line items are saved in a database transaction.
5. An itemized bill is displayed.

## Limitations / future enhancements
This is an educational prototype. It currently uses a command-line interface and does not include user authentication, tax configuration, or a graphical interface. Future improvements could include staff login, table management, inventory tracking, a GUI/web interface, and sales reports.

## Author
Student project — Python and MySQL

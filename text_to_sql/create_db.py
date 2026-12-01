import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).with_name("sales.db")


def main():
    with sqlite3.connect(DB_PATH) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
                name TEXT,
                email TEXT,
                city TEXT
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                product TEXT,
                amount REAL,
                order_date TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            );

            INSERT OR REPLACE INTO customers (id, name, email, city) VALUES
                (1, 'Aarav Sharma', 'aarav.sharma@example.com', 'Mumbai'),
                (2, 'Diya Patel', 'diya.patel@example.com', 'Delhi'),
                (3, 'Arjun Rao', 'arjun.rao@example.com', 'Bangalore'),
                (4, 'Ananya Iyer', 'ananya.iyer@example.com', 'Chennai'),
                (5, 'Vivaan Reddy', 'vivaan.reddy@example.com', 'Hyderabad');

            INSERT OR REPLACE INTO orders (id, customer_id, product, amount, order_date) VALUES
                (1, 1, 'Laptop', 74999.00, '2025-01-15'),
                (2, 1, 'Phone', 32999.00, '2025-02-02'),
                (3, 2, 'Tablet', 24999.00, '2025-02-20'),
                (4, 2, 'Laptop', 89999.00, '2025-03-11'),
                (5, 3, 'Phone', 45999.00, '2025-03-25'),
                (6, 3, 'Tablet', 32999.00, '2025-04-04'),
                (7, 4, 'Laptop', 65999.00, '2025-04-16'),
                (8, 4, 'Phone', 27999.00, '2025-05-01'),
                (9, 5, 'Tablet', 18999.00, '2025-05-12'),
                (10, 5, 'Laptop', 104999.00, '2025-06-08');
            """
        )
    print("Database initialized:", DB_PATH)


if __name__ == "__main__":
    main()

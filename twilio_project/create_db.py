import sqlite3

conn = sqlite3.connect("orders.db")
cursor = conn.cursor()

# reset table
cursor.execute("DROP TABLE IF EXISTS orders")

# create table
cursor.execute("""
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    product_name TEXT,
    status TEXT,
    price INTEGER,
    image_url TEXT
)
""")

# insert real products
cursor.execute("INSERT INTO orders VALUES (101, 'iPhone 14', 'delivered', 70000, 'https://m.media-amazon.com/images/I/61bK6PMOC3L._SL1500_.jpg')")
cursor.execute("INSERT INTO orders VALUES (102, 'Nike Shoes', 'shipped', 5000, 'https://static.nike.com/a/images/t_default/5710f9c6-3b7e-4c0e-b92b-6d9d1a1c1eab/air-force-1-07-shoes.png')")
cursor.execute("INSERT INTO orders VALUES (103, 'Laptop', 'processing', 80000, 'https://m.media-amazon.com/images/I/71TPda7cwUL._SL1500_.jpg')")
cursor.execute("INSERT INTO orders VALUES (104, 'Headphones', 'out for delivery', 2000, 'https://m.media-amazon.com/images/I/61CGHv6kmWL._SL1500_.jpg')")
cursor.execute("INSERT INTO orders VALUES (105, 'Smart Watch', 'cancelled', 3000, 'https://m.media-amazon.com/images/I/61y2VVWcGBL._SL1500_.jpg')")

conn.commit()
conn.close()

print("Database created with real images ✅")
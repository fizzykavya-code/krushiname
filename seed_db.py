import mysql.connector
from mysql.connector import Error
import os

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
}

def seed():
    try:
        # Use absolute path for schema.sql relative to this script
        base_dir = os.path.dirname(os.path.abspath(__file__))
        schema_path = os.path.join(base_dir, 'schema.sql')
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # 1. Create Database and Tables
        if os.path.exists(schema_path):
            with open(schema_path, 'r') as f:
                original_sql = f.read()
                commands = original_sql.split(';')
                for command in commands:
                    if command.strip():
                        cursor.execute(command)
        else:
            print(f"Error: {schema_path} not found.")
            return
        
        # 2. Use Database
        cursor.execute("USE krushi_byapar")
        
        # 3. Insert Demo Users (Farmer and Retailer)
        # Use simple passwords for demo. 
        # (In production, passwords should ALWAYS be hashed!)
        users = [
            ('farmer1', 'pass123', 'farmer', 'Address: Ward 5, Green Hill, +91-1234567890'),
            ('farmer2', 'pass123', 'farmer', 'Address: Sunaulo Basti, +91-9876543210'),
            ('retailer1', 'pass123', 'retailer', 'Shop: Bazzar Line, Kathmandu')
        ]
        cursor.executemany("INSERT IGNORE INTO users (username, password, role, contact_info) VALUES (%s, %s, %s, %s)", users)
        
        # 4. Insert Demo Products
        # Fruits: 1, Vegetables: 2, Grains: 3, Spices: 4
        products = [
            ('Green Apples', 1, 1, 5.00, 'piece'),
            ('Red Apples', 1, 2, 6.00, 'piece'),
            ('Brown Rice', 3, 1, 45.00, 'kg'),
            ('Black Pepper', 4, 1, 120.00, '100g'),
            ('Fresh Broccoli', 2, 2, 12.00, 'piece')
        ]
        cursor.executemany("INSERT IGNORE INTO products (name, category_id, farmer_id, price, unit) VALUES (%s, %s, %s, %s, %s)", products)
        
        conn.commit()
        print("Database seeded successfully!")
        conn.close()
    except Error as e:
        print(f"Error seeding DB: {e}")

if __name__ == '__main__':
    seed()

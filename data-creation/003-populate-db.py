import pandas as pd
import psycopg2
from psycopg2 import Error
from faker import Faker
import random
from datetime import datetime, timedelta

# Initialize Faker
fake = Faker()

# Read CSVs
products_df = pd.read_csv('products.csv')
stores_df = pd.read_csv('stores.csv')

# Extract IDs
product_ids = products_df['product_id'].tolist()
store_ids = stores_df['store_id'].tolist()

try:
    # Connect to PostgreSQL
    connection = psycopg2.connect(
        user="admin",
        password="admin123",
        host="localhost",
        port="5433",
        database="retail_db"
    )
    cursor = connection.cursor()

    # Generate and insert sales data
    sales_data = []
    sales_details_data = []
    payments_data = []
    start_date = datetime(2025, 8, 1)
    
    for i in range(1, 1001):  # 1000 sales
        sale_id = f"{1000 + i}"
        customer_id = f"C{random.randint(1, 500):03d}"
        store_id = random.choice(store_ids)
        timestamp = start_date + timedelta(days=random.randint(0, 24), hours=random.randint(8, 20), minutes=random.randint(0, 59))
        
        # Generate 1-5 products per sale
        num_items = random.randint(1, 5)
        total_amount = 0.0
        for j in range(num_items):
            product_id = random.choice(product_ids)
            quantity = random.randint(1, 3)
            unit_price = float(products_df[products_df['product_id'] == product_id]['unit_price'].iloc[0])
            vat = round(unit_price * quantity * 0.2, 2)  # 20% VAT
            total_amount += round(unit_price * quantity + vat, 2)
            sales_details_data.append((sale_id, product_id, quantity, unit_price, vat))
        
        # Generate 1-2 payments per sale
        num_payments = random.randint(1, 2)
        payment_amounts = [round(total_amount / num_payments, 2) for _ in range(num_payments)]
        if num_payments > 1:  # Adjust last payment to match total
            payment_amounts[-1] = round(total_amount - sum(payment_amounts[:-1]), 2)
        for k, amount in enumerate(payment_amounts):
            payment_id = f"9{i:03d}{k+1}"
            method = random.choice(['Cash', 'Card', 'Mobile'])
            payments_data.append((payment_id, sale_id, method, amount))
        
        sales_data.append((sale_id, customer_id, store_id, timestamp, total_amount))

    # Insert into sales
    cursor.executemany("""
        INSERT INTO sales (sale_id, customer_id, store_id, timestamp, total_amount)
        VALUES (%s, %s, %s, %s, %s)
    """, sales_data)

    # Insert into sales_details
    cursor.executemany("""
        INSERT INTO sales_details (sale_id, product_id, quantity, unit_price, VAT)
        VALUES (%s, %s, %s, %s, %s)
    """, sales_details_data)

    # Insert into payments
    cursor.executemany("""
        INSERT INTO payments (payment_id, sale_id, method, amount)
        VALUES (%s, %s, %s, %s)
    """, payments_data)

    # Commit changes
    connection.commit()
    print(f"Inserted {len(sales_data)} sales, {len(sales_details_data)} sales_details, {len(payments_data)} payments successfully!")

except (Exception, Error) as error:
    print("Error while connecting to PostgreSQL:", error)

finally:
    if connection:
        cursor.close()
        connection.close()
        print("PostgreSQL connection closed.")
import pandas as pd
import psycopg2
from psycopg2 import Error
from faker import Faker
import random
from datetime import datetime, timedelta

# Initialize Faker
fake = Faker()

# Read CSVs
products_df = pd.read_csv('csv_data/products.csv')
stores_df = pd.read_csv('csv_data/stores.csv')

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

    # Generate data for last 24 hours with issues
    sales_data = []
    sales_details_data = []
    payments_data = []
    start_time = datetime.now() - timedelta(hours=24)  # Last 24 hours
    end_time = datetime.now()

    for i in range(1000):  # 1000 new sales
        sale_id = f"{6000 + i}"  # New sale IDs (6000-6999)
        customer_id = f"C{random.randint(2701, 3700):03d}"  # New customer IDs
        store_id = random.choice(store_ids)
        timestamp = start_time + timedelta(seconds=random.randint(0, 24*60*60))

        # Generate 1-5 items for sales_details first
        num_items = random.randint(1, 5)
        calculated_total = 0.0
        sale_details_for_this_sale = []

        for j in range(num_items):
            product_id = random.choice(product_ids)
            quantity = random.randint(-2, 3) if random.random() < 0.05 else random.randint(1, 5)  # 5% negative/invalid
            base_price = float(products_df[products_df['product_id'] == product_id]['unit_price'].iloc[0])
            # Replace 10% null unit_price with 0
            if random.random() < 0.1:  # 10% zero prices
                unit_price = 0.0
            elif random.random() < 0.05:  # 5% outliers
                unit_price = base_price * random.uniform(5, 20)
            else:
                unit_price = base_price

            if quantity > 0 and unit_price > 0:
                line_subtotal = unit_price * quantity
                vat = round(line_subtotal * 0.2, 2)
                line_total = round(line_subtotal + vat, 2)
                calculated_total += line_total
            else:
                vat = 0.0
                line_total = 0.0

            sale_details_for_this_sale.append((sale_id, product_id, quantity, unit_price, vat))

        # total_amount (replace 10% nulls with 0)
        total_amount = 0.0 if random.random() < 0.1 else max(calculated_total, 0.01)  # Ensure non-zero for NOT NULL

        # Add all sales (no skipping to avoid foreign key issues)
        sales_data.append((sale_id, customer_id, store_id, timestamp, total_amount))
        sales_details_data.extend(sale_details_for_this_sale)

        # Payments
        payment_base = total_amount
        if payment_base > 0:
            num_payments = random.randint(1, 3)
            remaining_amount = payment_base
            for k in range(num_payments):
                payment_id = f"9{sale_id}{k+1}"
                if k == num_payments - 1:
                    amount = remaining_amount
                else:
                    amount = round(random.uniform(0.1, 0.7) * remaining_amount, 2)
                    remaining_amount -= amount
                # Payment issues
                if random.random() < 0.08:  # 8% zero amounts
                    amount = 0.0
                elif random.random() < 0.03:  # 3% wrong amounts
                    amount = amount * random.uniform(0.5, 2.0) if amount > 0 else 0.0
                method = "Unknown" if random.random() < 0.05 else random.choice(['Cash', 'Card', 'Mobile'])  # 5% invalid
                payments_data.append((payment_id, sale_id, method, amount))

    print(f"Generated {len(sales_data)} sales, {len(sales_details_data)} sales_details, {len(payments_data)} payments")

    # Insert into sales first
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
    print(f"Inserted {len(sales_data)} sales, {len(sales_details_data)} sales_details, {len(payments_data)} payments with issues!")

except (Exception, Error) as error:
    print("Error while connecting to PostgreSQL:", error)

finally:
    if connection:
        cursor.close()
        connection.close()
        print("PostgreSQL connection closed.")
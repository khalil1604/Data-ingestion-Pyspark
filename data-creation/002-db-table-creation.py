import psycopg2
from psycopg2 import Error

try:
    # Connect to PostgreSQL database (adjust parameters as needed)
    connection = psycopg2.connect(
        user="admin",
        password="admin123",
        host="localhost",
        port="5433",
        database="retail_db"
    )
    cursor = connection.cursor()

    # Create sales table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            sale_id VARCHAR(10) PRIMARY KEY,
            customer_id VARCHAR(10) NOT NULL,
            store_id VARCHAR(10) NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            total_amount DECIMAL(10,2) NOT NULL
        );
    """)

    # Create sales_details table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales_details (
            detail_id SERIAL PRIMARY KEY,
            sale_id VARCHAR(10) NOT NULL,
            product_id VARCHAR(10) NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price DECIMAL(10,2) NOT NULL,
            VAT DECIMAL(10,2) NOT NULL,
            FOREIGN KEY (sale_id) REFERENCES sales(sale_id)
        );
    """)

    # Create payments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            payment_id VARCHAR(10) PRIMARY KEY,
            sale_id VARCHAR(10) NOT NULL,
            method VARCHAR(20) NOT NULL,
            amount DECIMAL(10,2) NOT NULL,
            FOREIGN KEY (sale_id) REFERENCES sales(sale_id)
        );
    """)

    # Commit changes
    connection.commit()
    print("Tables created successfully!")

except (Exception, Error) as error:
    print("Error while connecting to PostgreSQL:", error)

finally:
    # Close database connection
    if connection:
        cursor.close()
        connection.close()
        print("PostgreSQL connection closed.")
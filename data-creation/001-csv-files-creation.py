import pandas as pd
from faker import Faker
import random

# Initialize Faker
fake = Faker()

# Generate products.csv
def generate_products(n=150):
    categories = ['Clothing', 'Footwear', 'Accessories', 'Electronics']
    products = []
    for i in range(1, n+1):
        product_id = f"P{i:03d}"
        category = random.choice(categories)
        if category == 'Clothing':
            name = random.choice(['T-Shirt', 'Jeans', 'Jacket', 'Sweater', 'Shirt'])
            description = f"{random.choice(['Cotton', 'Denim', 'Wool', 'Polyester'])} {name}"
        elif category == 'Footwear':
            name = random.choice(['Sneakers', 'Boots', 'Sandals', 'Loafers'])
            description = f"{random.choice(['Leather', 'Canvas', 'Synthetic'])} {name}"
        elif category == 'Accessories':
            name = random.choice(['Hat', 'Belt', 'Scarf', 'Gloves'])
            description = f"{random.choice(['Wool', 'Leather', 'Cotton'])} {name}"
        else:  # Electronics
            name = random.choice(['Headphones', 'Charger', 'Smartwatch', 'Speaker'])
            description = f"Wireless {name}"
        unit_price = round(random.uniform(10, 100), 2)
        products.append({
            'product_id': product_id,
            'name': name,
            'description': description,
            'category': category,
            'unit_price': unit_price
        })
    return pd.DataFrame(products)

# Generate stores.csv
def generate_stores(n=20):
    towns = ['Tunis', 'Sfax', 'Sousse', 'Bizerte', 'Gabes', 'Kairouan', 'Monastir']
    stores = []
    for i in range(1, n+1):
        store_id = f"S{i:03d}"
        name = f"Store {fake.company()}"
        address = fake.street_address()
        town = random.choice(towns)
        number_of_employees = random.randint(5, 20)
        stores.append({
            'store_id': store_id,
            'name': name,
            'address': address,
            'town': town,
            'number_of_employees': number_of_employees
        })
    return pd.DataFrame(stores)

# Generate and save CSVs
products_df = generate_products(150)
stores_df = generate_stores(20)

products_df.to_csv('products.csv', index=False)
stores_df.to_csv('stores.csv', index=False)

print("Generated products.csv and stores.csv successfully!")
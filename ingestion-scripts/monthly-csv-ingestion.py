from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date
from datetime import datetime
import os 
from dotenv import load_dotenv

load_dotenv()
# Initialize SparkSession with necessary packages for PostgreSQL and ADLS Gen2
spark = SparkSession.builder \
    .appName("MonthlyDataIngestion") \
    .config("spark.jars.packages", 
            "org.postgresql:postgresql:42.7.4,"
            "org.apache.hadoop:hadoop-azure:3.3.6,"
            "org.apache.hadoop:hadoop-azure-datalake:3.3.6") \
    .getOrCreate()

# ADLS Gen2 configuration (your provided details)
storage_account_name = "rawdatafirstproj"
storage_account_key = os.getenv("AZURE_STORAGE_KEY")
container_name = "rawdata"

# Set Hadoop configuration for ADLS Gen2
spark.conf.set(
    f"fs.azure.account.key.{storage_account_name}.dfs.core.windows.net",
    storage_account_key
)

# Base ADLS path
adls_base_path = f"abfss://{container_name}@{storage_account_name}.dfs.core.windows.net/raw/"


# Get current year-month for versioning (e.g., 2025-09)
current_version = datetime.now().strftime("%Y-%m-%d") 

# Step 1: Read CSVs (full reference data)
products_df = spark.read.csv("products.csv", header=True, inferSchema=True)
stores_df = spark.read.csv("stores.csv", header=True, inferSchema=True)

# Step 2: Write to new version folder (no overwrite of past versions)
products_df.write.mode("errorifexists").parquet(adls_base_path + f"reference/products/version={current_version}/")
stores_df.write.mode("errorifexists").parquet(adls_base_path + f"reference/stores/version={current_version}/")

# Step 3: Verify counts for learning
print("Products count:", products_df.count())
print("Stores count:", stores_df.count())
print(f"Successfully wrote reference data to ADLS Gen2: version={current_version}")

# Stop SparkSession
spark.stop()
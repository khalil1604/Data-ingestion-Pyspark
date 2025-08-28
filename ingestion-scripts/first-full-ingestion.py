from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date
import os 
from dotenv import load_dotenv

load_dotenv()
# Initialize SparkSession with necessary packages for PostgreSQL and ADLS Gen2
spark = SparkSession.builder \
    .appName("FirstDataIngestion") \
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

# Step 1: Read CSVs (reference data)
products_df = spark.read.csv("csv_data/products.csv", header=True, inferSchema=True)
stores_df = spark.read.csv("csv_data/stores.csv", header=True, inferSchema=True)

# Step 2: Read PostgreSQL tables (transactional data)

jdbc_url = "jdbc:postgresql://localhost:5433/retail_db"
connection_properties = {
    "user": "admin",
    "password": "admin123",
    "driver": "org.postgresql.Driver"
}
sales_df = spark.read.jdbc(url=jdbc_url, table="sales", properties=connection_properties)
sales_details_df = spark.read.jdbc(url=jdbc_url, table="sales_details", properties=connection_properties)
payments_df = spark.read.jdbc(url=jdbc_url, table="payments", properties=connection_properties)

# Step 3: Add date column to sales for partitioning
sales_df = sales_df.withColumn("date", to_date(col("timestamp")))


# Step 4: Join sales_details and payments with sales to get date
sales_details_df = sales_details_df.join(sales_df.select("sale_id", "date"), "sale_id", "inner")
payments_df = payments_df.join(sales_df.select("sale_id", "date"), "sale_id", "inner")

# Step 5: Write reference data to monthly version folders
products_df.write.mode("overwrite").parquet(adls_base_path + "reference/products/version=2025-07-15/")
stores_df.write.mode("overwrite").parquet(adls_base_path + "reference/stores/version=2025-07-15/")

# Step 6: Write transactional data to daily partitions
sales_df.write.partitionBy("date").mode("overwrite").parquet(adls_base_path + "transactions/sales/")
sales_details_df.write.partitionBy("date").mode("overwrite").parquet(adls_base_path + "transactions/sales_details/")
payments_df.write.partitionBy("date").mode("overwrite").parquet(adls_base_path + "transactions/payments/")


print("Successfully wrote all data to ADLS Gen2")


spark.stop()
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date
import os 
from dotenv import load_dotenv

load_dotenv()
# Initialize SparkSession with necessary packages for PostgreSQL and ADLS Gen2
spark = SparkSession.builder \
    .appName("DailyDataIngestion") \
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


# Step 2: Read PostgreSQL tables (transactional data)

jdbc_url = "jdbc:postgresql://localhost:5433/retail_db"
connection_properties = {
    "user": "admin",
    "password": "admin123",
    "driver": "org.postgresql.Driver"
}

# Step 2: Read sales with incremental filter (new rows since yesterday)
sales_df = spark.read.jdbc(
    url=jdbc_url,
    table="(SELECT * FROM sales WHERE timestamp >= CURRENT_DATE - INTERVAL '1 day') AS sales",
    properties=connection_properties
)

# Read sales_details and payments (no filter, join later to get relevant rows)
sales_details_df = spark.read.jdbc(url=jdbc_url, table="sales_details", properties=connection_properties)
payments_df = spark.read.jdbc(url=jdbc_url, table="payments", properties=connection_properties)


# Step 3: Add date column to sales for partitioning
sales_df = sales_df.withColumn("date", to_date(col("timestamp")))

# Step 4: Join sales_details and payments with sales to get only new rows and date
sales_details_df = sales_details_df.join(sales_df.select("sale_id", "date"), "sale_id", "inner")
payments_df = payments_df.join(sales_df.select("sale_id", "date"), "sale_id", "inner")

# Step 5: Write to daily partitions (only new data)
sales_df.write.partitionBy("date").mode("append").parquet(adls_base_path + "transactions/sales/")
sales_details_df.write.partitionBy("date").mode("append").parquet(adls_base_path + "transactions/sales_details/")
payments_df.write.partitionBy("date").mode("append").parquet(adls_base_path + "transactions/payments/")


print("Successfully wrote new transactional data to ADLS Gen2 with daily partitions")

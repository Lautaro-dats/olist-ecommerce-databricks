# Databricks notebook source
df_orders = spark.table("bronze_orders")

df_orders.printSchema()

# COMMAND ----------

from pyspark.sql.functions import col, sum as spark_sum

# Contar nulls por columna
nulls = df_orders.select([
    spark_sum(col(c).isNull().cast("int")).alias(c)
    for c in df_orders.columns
])

nulls.show()

# COMMAND ----------

from pyspark.sql.functions import col, datediff, when

df_silver_orders = df_orders \
    .filter(col("order_status") == "delivered") \
    .withColumn(
        "dias_entrega",
        datediff(
            col("order_delivered_customer_date"),
            col("order_purchase_timestamp")
        )
    ) \
    .withColumn(
        "entrego_a_tiempo",
        when(
            col("order_delivered_customer_date") <= col("order_estimated_delivery_date"),
            1
        ).otherwise(0)
    )

df_silver_orders.select(
    "order_id", "order_status", "dias_entrega", "entrego_a_tiempo"
).show(5)

# COMMAND ----------

df_silver_orders.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("silver_orders")

print(f"✅ silver_orders → {df_silver_orders.count():,} filas")

# COMMAND ----------

# CUSTOMERS — sin transformaciones, solo renombrar para claridad
df_silver_customers = spark.table("bronze_customers") \
    .select(
        "customer_id",
        "customer_unique_id",
        "customer_city",
        "customer_state"
    )

df_silver_customers.write.format("delta").mode("overwrite").saveAsTable("silver_customers")
print(f"✅ silver_customers → {df_silver_customers.count():,} filas")

# ITEMS — calcular precio total por item
from pyspark.sql.functions import round as spark_round

df_silver_items = spark.table("bronze_items") \
    .withColumn(
        "precio_total",
        spark_round(col("price") + col("freight_value"), 2)
    )

df_silver_items.write.format("delta").mode("overwrite").saveAsTable("silver_items")
print(f"✅ silver_items → {df_silver_items.count():,} filas")

# PAYMENTS — directo, ya está limpia
df_silver_payments = spark.table("bronze_payments")
df_silver_payments.write.format("delta").mode("overwrite").saveAsTable("silver_payments")
print(f"✅ silver_payments → {df_silver_payments.count():,} filas")

# PRODUCTS — unir con traducción de categorías
df_silver_products = spark.table("bronze_products") \
    .join(
        spark.table("bronze_translation"),
        on="product_category_name",
        how="left"
    ) \
    .drop("product_category_name") \
    .withColumnRenamed("product_category_name_english", "categoria")

df_silver_products.write.format("delta").mode("overwrite").saveAsTable("silver_products")
print(f"✅ silver_products → {df_silver_products.count():,} filas")

# REVIEWS — solo las columnas útiles
df_silver_reviews = spark.table("bronze_reviews") \
    .select(
        "order_id",
        "review_score",
        "review_creation_date"
    )

# COMMAND ----------

df_silver_reviews = spark.table("bronze_reviews") \
    .select(
        "order_id",
        "review_score",
        "review_creation_date"
    )

df_silver_reviews.write.format("delta").mode("overwrite").saveAsTable("silver_reviews")
print(f"✅ silver_reviews → {df_silver_reviews.count():,} filas")
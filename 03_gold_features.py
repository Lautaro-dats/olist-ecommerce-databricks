# Databricks notebook source
df_orders    = spark.table("silver_orders")
df_customers = spark.table("silver_customers")
df_items     = spark.table("silver_items")
df_payments  = spark.table("silver_payments")
df_products  = spark.table("silver_products")
df_reviews   = spark.table("silver_reviews")

print("✅ Tablas cargadas")

# COMMAND ----------

from pyspark.sql.functions import sum as spark_sum, avg, count

# Una orden puede tener múltiples pagos (cuotas, distintos métodos)
# Necesitamos UN registro por orden
df_payments_agg = df_payments.groupBy("order_id").agg(
    spark_sum("payment_value").alias("total_pagado"),
    count("payment_sequential").alias("cant_pagos"),
    avg("payment_installments").alias("promedio_cuotas")
)

df_payments_agg.show(3)

# COMMAND ----------

# Una orden puede tener múltiples productos
df_items_agg = df_items.groupBy("order_id").agg(
    spark_sum("precio_total").alias("valor_total_orden"),
    count("order_item_id").alias("cant_productos")
)

df_items_agg.show(3)

# COMMAND ----------

df_gold = df_orders \
    .join(df_customers,   on="customer_id",  how="left") \
    .join(df_items_agg,   on="order_id",     how="left") \
    .join(df_payments_agg,on="order_id",     how="left") \
    .join(df_reviews,     on="order_id",     how="left") \
    .select(
        "order_id",
        "customer_state",
        "dias_entrega",
        "entrego_a_tiempo",
        "valor_total_orden",
        "cant_productos",
        "total_pagado",
        "cant_pagos",
        "promedio_cuotas",
        "review_score"
    )

df_gold.show(5)
print(f"\nTotal filas: {df_gold.count():,}")
print(f"Total columnas: {len(df_gold.columns)}")

# COMMAND ----------

df_gold.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("gold_features")

print("✅ gold_features guardada correctamente")
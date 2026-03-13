# Databricks notebook source
# DBTITLE 1,Define archivos dictionary (Python)
archivos = {
    "orders":      "olist_orders_dataset.csv",
    "customers":   "olist_customers_dataset.csv",
    "items":       "olist_order_items_dataset.csv",
    "payments":    "olist_order_payments_dataset.csv",
    "reviews":     "olist_order_reviews_dataset.csv",
    "products":    "olist_products_dataset.csv",
    "sellers":     "olist_sellers_dataset.csv",
    "geo":         "olist_geolocation_dataset.csv",
    "translation": "product_category_name_translation.csv"
}

# COMMAND ----------

BATH_PATH = "/Volumes/Workspace/olist/olist_raw/"

# COMMAND ----------

display(dbutils.fs.ls("/Volumes/workspace/olist/olist_raw"))

# COMMAND ----------

BASE_PATH = "/Volumes/workspace/olist/olist_raw/"

archivos = {
    "orders":      "olist_orders_dataset.csv",
    "customers":   "olist_customers_dataset.csv",
    "items":       "olist_order_items_dataset.csv",
    "payments":    "olist_order_payments_dataset.csv",
    "reviews":     "olist_order_reviews_dataset.csv",
    "products":    "olist_products_dataset.csv",
    "sellers":     "olist_sellers_dataset.csv",
    "geo":         "olist_geolocation_dataset.csv",
    "translation": "product_category_name_translation.csv"
}

# COMMAND ----------

for nombre, archivo in archivos.items():
    
    ruta_csv = BASE_PATH + archivo
    
    df = (spark.read
               .option("header", "true")
               .option("inferSchema", "true")
               .csv(ruta_csv))
    
    (df.write
       .format("delta")
       .mode("overwrite")
       .saveAsTable(f"bronze_{nombre}"))
    
    print(f"✅ bronze_{nombre} → {df.count():,} filas | {len(df.columns)} columnas")

# COMMAND ----------

spark.table("bronze_orders").show(5)
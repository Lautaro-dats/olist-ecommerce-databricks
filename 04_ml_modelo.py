# Databricks notebook source
from pyspark.sql.functions import col, when

df = spark.table("gold_features")

# Crear variable target: satisfecho (1) o no (0)
df = df.withColumn(
    "satisfecho",
    when(col("review_score") >= 4, 1).otherwise(0)
)

# Ver distribución de clases
df.groupBy("satisfecho").count().orderBy("satisfecho").show()

# COMMAND ----------

from pyspark.ml.feature import VectorAssembler, StringIndexer
from pyspark.ml import Pipeline

# Convertir customer_state (string) a número
indexer = StringIndexer(
    inputCol="customer_state",
    outputCol="state_index"
)

# Definir las features que va a usar el modelo
feature_cols = [
    "state_index",
    "dias_entrega",
    "entrego_a_tiempo",
    "valor_total_orden",
    "cant_productos",
    "total_pagado",
    "cant_pagos",
    "promedio_cuotas"
]

# VectorAssembler: junta todas las features en un solo vector
# Así lo requiere Spark ML — todo en una columna llamada "features"
assembler = VectorAssembler(
    inputCols=feature_cols,
    outputCol="features",
    handleInvalid="skip"  # si hay nulls, saltea esa fila
)

# Pipeline: encadena transformaciones en orden
pipeline = Pipeline(stages=[indexer, assembler])

df_preparado = pipeline.fit(df).transform(df)

df_preparado.select("features", "satisfecho").show(3, truncate=False)

# COMMAND ----------

from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator

# Dividir en train (80%) y test (20%)
# seed=42 para que sea reproducible — siempre el mismo split
train, test = df_preparado.randomSplit([0.8, 0.2], seed=42)

print(f"Train: {train.count():,} filas")
print(f"Test:  {test.count():,} filas")

# Entrenar Random Forest
rf = RandomForestClassifier(
    featuresCol="features",
    labelCol="satisfecho",
    numTrees=100,        # cantidad de árboles
    maxDepth=5,          # profundidad máxima de cada árbol
    seed=42
)

modelo = rf.fit(train)
print("✅ Modelo entrenado")

# COMMAND ----------

# Predecir sobre el set de test
predicciones = modelo.transform(test)

# Métrica 1: AUC-ROC (qué tan bien separa las clases)
evaluator_auc = BinaryClassificationEvaluator(
    labelCol="satisfecho",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC"
)

# Métrica 2: Accuracy (% de predicciones correctas)
evaluator_acc = MulticlassClassificationEvaluator(
    labelCol="satisfecho",
    predictionCol="prediction",
    metricName="accuracy"
)

auc = evaluator_auc.evaluate(predicciones)
acc = evaluator_acc.evaluate(predicciones)

print(f"AUC-ROC:  {auc:.4f}")
print(f"Accuracy: {acc:.4f}")

# COMMAND ----------

import pandas as pd

# Ver qué features son más importantes para el modelo
feature_names = [
    "customer_state", "dias_entrega", "entrego_a_tiempo",
    "valor_total_orden", "cant_productos", "total_pagado",
    "cant_pagos", "promedio_cuotas"
]

importancias = modelo.featureImportances
fi_df = pd.DataFrame({
    "feature": feature_names,
    "importancia": importancias.toArray()
}).sort_values("importancia", ascending=False)

print(fi_df.to_string(index=False))
# 🛒 Olist E-Commerce — Customer Satisfaction Prediction

> Proyecto de Data Engineering + Machine Learning sobre datos reales de e-commerce brasileño, construido con arquitectura Medallion en Databricks.

---

## 📌 Objetivo

Predecir si un cliente quedará **satisfecho o insatisfecho** con su compra, e identificar qué factores del negocio tienen mayor impacto en esa satisfacción.

**Insight principal descubierto:**
> El **89% de la satisfacción del cliente** está determinada por la logística — si el pedido llegó a tiempo y cuántos días tardó. El precio y el método de pago son prácticamente irrelevantes.

---

## 🏗️ Arquitectura — Medallion

```
Bronze  →  Silver  →  Gold  →  ML Model
  ↓           ↓          ↓         ↓
9 CSV     Limpieza   Tabla     Random
crudos    + Joins   analítica  Forest
```

| Capa | Notebook | Descripción |
|------|----------|-------------|
| 🥉 Bronze | `01_bronze_ingesta` | Ingesta de 9 CSV como Delta Tables sin transformaciones |
| 🥈 Silver | `02_silver_limpieza` | Limpieza, tipado, cálculo de métricas de entrega y joins |
| 🥇 Gold | `03_gold_features` | Tabla analítica de 97k órdenes lista para ML |
| 🤖 ML | `04_ml_modelo` | Clasificación binaria con Random Forest + Feature Importance |

---

## 📊 Dataset

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) — Kaggle

| Tabla | Filas | Descripción |
|-------|-------|-------------|
| orders | 99,441 | Órdenes con estados y fechas |
| customers | 99,441 | Datos de clientes por región |
| order_items | 112,650 | Productos y precios por orden |
| payments | 103,886 | Métodos y montos de pago |
| reviews | 104,162 | Scores y reseñas de clientes |
| products | 32,951 | Categorías y dimensiones |
| sellers | 3,095 | Datos de vendedores |
| geolocation | 1,000,163 | Coordenadas por zip code |

---

## 🤖 Modelo

**Algoritmo:** Random Forest Classifier (Spark MLlib)  
**Problema:** Clasificación binaria — Satisfecho (score ≥ 4) vs Insatisfecho (score ≤ 3)  
**Split:** 80% train / 20% test

| Métrica | Resultado |
|---------|-----------|
| Accuracy | 81.25% |
| AUC-ROC | 0.6786 |

### Feature Importance

| Feature | Importancia |
|---------|-------------|
| ✅ entrego_a_tiempo | 50.7% |
| 📦 dias_entrega | 38.6% |
| 🛍️ cant_productos | 8.6% |
| 📍 customer_state | 1.2% |
| 💰 total_pagado | 0.4% |

---

## 🛠️ Stack Tecnológico

- **Plataforma:** Databricks (Unity Catalog)
- **Lenguaje:** Python + PySpark
- **Storage:** Delta Lake
- **ML:** Spark MLlib (RandomForestClassifier, Pipeline, VectorAssembler)
- **Arquitectura:** Medallion (Bronze / Silver / Gold)

---

## 📁 Estructura del Proyecto

```
├── 01_bronze_ingesta.py      # Ingesta de CSV a Delta Tables
├── 02_silver_limpieza.py     # Limpieza y transformaciones
├── 03_gold_features.py       # Feature engineering y tabla analítica
├── 04_ml_modelo.py           # Modelo ML y evaluación
└── README.md
```

---

## 🚀 Cómo reproducir el proyecto

1. Descargar el dataset desde [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
2. Subir los 9 CSV a un Volume en Databricks Unity Catalog
3. Actualizar `BASE_PATH` en `01_bronze_ingesta.py` con tu ruta
4. Ejecutar los notebooks en orden del 01 al 04

---

## 👤 Autor

**Lautaro Caravario**  
Data Engineering · Databricks · PySpark  
[GitHub](https://github.com/Lautaro-dats)

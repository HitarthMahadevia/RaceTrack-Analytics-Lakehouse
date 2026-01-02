# Databricks notebook source
# MAGIC %md
# MAGIC # F1 Race Predictions - Feature Engineering
# MAGIC 
# MAGIC Creates ML-ready features for race prediction models

# COMMAND ----------

import sys
sys.path.append('/Workspace/ml_pipeline/src')

from pyspark.sql.functions import *
from pyspark.sql.window import Window
import pandas as pd

# COMMAND ----------

# MAGIC %md
# MAGIC ## Load Data

# COMMAND ----------

# Load processed data
circuits = spark.table("f1_processed.circuits")
races = spark.table("f1_processed.races")
drivers = spark.table("f1_processed.drivers")
constructors = spark.table("f1_processed.constructors")
results = spark.table("f1_processed.results")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Driver Features

# COMMAND ----------

# Calculate cumulative driver statistics up to each race
driver_window = Window.partitionBy("driver_id").orderBy("race_timestamp").rowsBetween(Window.unboundedPreceding, -1)

driver_features = results.join(races, "race_id") \
    .select(
        "result_id",
        "race_id",
        "driver_id",
        "constructor_id",
        "race_timestamp",
        "position",
        "points",
        "grid"
    ) \
    .withColumn("cumulative_wins", sum(when(col("position") == 1, 1).otherwise(0)).over(driver_window)) \
    .withColumn("cumulative_podiums", sum(when(col("position") <= 3, 1).otherwise(0)).over(driver_window)) \
    .withColumn("cumulative_points", sum("points").over(driver_window)) \
    .withColumn("cumulative_races", count("*").over(driver_window)) \
    .withColumn("win_rate", col("cumulative_wins") / col("cumulative_races")) \
    .withColumn("podium_rate", col("cumulative_podiums") / col("cumulative_races")) \
    .fillna(0)

display(driver_features.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Team Features

# COMMAND ----------

# Calculate cumulative team statistics
team_window = Window.partitionBy("constructor_id").orderBy("race_timestamp").rowsBetween(Window.unboundedPreceding, -1)

team_features = results.join(races, "race_id") \
    .select(
        "result_id",
        "constructor_id",
        "race_timestamp",
        "position",
        "points"
    ) \
    .withColumn("team_cumulative_wins", sum(when(col("position") == 1, 1).otherwise(0)).over(team_window)) \
    .withColumn("team_cumulative_points", sum("points").over(team_window)) \
    .withColumn("team_cumulative_races", count("*").over(team_window)) \
    .withColumn("team_win_rate", col("team_cumulative_wins") / col("team_cumulative_races")) \
    .fillna(0)

display(team_features.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Recent Form (Last 5 Races)

# COMMAND ----------

# Calculate recent form for drivers
recent_window = Window.partitionBy("driver_id").orderBy("race_timestamp").rowsBetween(-5, -1)

recent_form = results.join(races, "race_id") \
    .select(
        "result_id",
        "driver_id",
        "race_timestamp",
        "position",
        "points"
    ) \
    .withColumn("recent_avg_position", avg("position").over(recent_window)) \
    .withColumn("recent_total_points", sum("points").over(recent_window)) \
    .fillna(20)  # Default to 20th position if no recent races

display(recent_form.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Combine All Features

# COMMAND ----------

# Join all features together
ml_dataset = driver_features \
    .join(team_features.select("result_id", "team_win_rate", "team_cumulative_points"), "result_id") \
    .join(recent_form.select("result_id", "recent_avg_position", "recent_total_points"), "result_id") \
    .join(results.select("result_id", "position", "points", "grid"), "result_id") \
    .withColumn("is_winner", (col("position") == 1).cast("int")) \
    .withColumn("is_podium", (col("position") <= 3).cast("int"))

# Select final features
ml_features = ml_dataset.select(
    "result_id",
    "grid",
    "win_rate",
    "podium_rate",
    "cumulative_points",
    "team_win_rate",
    "team_cumulative_points",
    "recent_avg_position",
    "recent_total_points",
    "is_winner",
    "is_podium",
    "points"
)

display(ml_features.limit(20))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Feature Statistics

# COMMAND ----------

print("Feature Engineering Summary:")
print(f"Total records: {ml_features.count()}")
print(f"Features created: {len(ml_features.columns) - 3}")  # Exclude target variables
print(f"Winners: {ml_features.filter('is_winner = 1').count()}")
print(f"Non-winners: {ml_features.filter('is_winner = 0').count()}")

# COMMAND ----------

# Show feature distributions
ml_features.describe().show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Save Features for Training

# COMMAND ----------

# Save to Delta table for model training
ml_features.write.mode("overwrite").saveAsTable("f1_ml.race_prediction_features")

print("✅ Features saved to f1_ml.race_prediction_features")

# COMMAND ----------

dbutils.notebook.exit("Feature Engineering Complete")

# Databricks notebook source
# MAGIC %md
# MAGIC # F1 Race Predictions - Exploratory Data Analysis
# MAGIC 
# MAGIC This notebook performs EDA on F1 data to understand patterns for ML modeling

# COMMAND ----------

# MAGIC %pip install matplotlib seaborn

# COMMAND ----------

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pyspark.sql.functions import *

# COMMAND ----------

# MAGIC %md
# MAGIC ## Load Data

# COMMAND ----------

# Load race results from dbt mart
race_results = spark.table("f1_presentation.race_results")
driver_standings = spark.table("f1_presentation.driver_standings")
constructor_standings = spark.table("f1_presentation.constructor_standings")

print(f"Race Results: {race_results.count()} rows")
print(f"Driver Standings: {driver_standings.count()} rows")
print(f"Constructor Standings: {constructor_standings.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Data Overview

# COMMAND ----------

# Display sample data
display(race_results.limit(10))

# COMMAND ----------

# Check data schema
race_results.printSchema()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Win Distribution Analysis

# COMMAND ----------

# Who are the most successful drivers?
wins_by_driver = race_results.filter("position = 1") \
    .groupBy("driver_name") \
    .count() \
    .orderBy(desc("count")) \
    .limit(15)

display(wins_by_driver)

# COMMAND ----------

# Convert to Pandas for visualization
wins_pd = wins_by_driver.toPandas()

plt.figure(figsize=(12, 6))
plt.barh(wins_pd['driver_name'], wins_pd['count'])
plt.xlabel('Number of Wins')
plt.title('Top 15 Drivers by Race Wins')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Grid Position vs Finishing Position

# COMMAND ----------

# Analyze relationship between starting position and finishing position
grid_vs_finish = race_results.filter("grid <= 20 AND position <= 20") \
    .select("grid", "position") \
    .toPandas()

plt.figure(figsize=(10, 8))
plt.hexbin(grid_vs_finish['grid'], grid_vs_finish['position'], gridsize=20, cmap='YlOrRd')
plt.colorbar(label='Count')
plt.xlabel('Grid Position (Start)')
plt.ylabel('Finish Position')
plt.title('Grid Position vs Finish Position')
plt.plot([0, 20], [0, 20], 'b--', alpha=0.5, label='Grid = Finish')
plt.legend()
plt.tight_layout()
plt.show()

# COMMAND ----------

# Calculate correlation
correlation = grid_vs_finish[['grid', 'position']].corr()
print(f"Correlation between grid and finish position: {correlation.iloc[0, 1]:.3f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Team Performance Over Time

# COMMAND ----------

# Team wins by year
team_wins_by_year = race_results.filter("position = 1") \
    .groupBy("race_year", "team") \
    .count() \
    .orderBy("race_year", desc("count"))

# Get top teams
top_teams = race_results.filter("position = 1") \
    .groupBy("team") \
    .count() \
    .orderBy(desc("count")) \
    .limit(5) \
    .select("team") \
    .rdd.flatMap(lambda x: x).collect()

# Filter for top teams
team_performance = team_wins_by_year.filter(col("team").isin(top_teams)) \
    .toPandas()

# Plot
plt.figure(figsize=(14, 6))
for team in top_teams:
    team_data = team_performance[team_performance['team'] == team]
    plt.plot(team_data['race_year'], team_data['count'], marker='o', label=team)

plt.xlabel('Year')
plt.ylabel('Number of Wins')
plt.title('Top 5 Teams - Wins by Year')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Points Distribution

# COMMAND ----------

# Points distribution
points_dist = race_results.select("points").toPandas()

plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.hist(points_dist['points'], bins=30, edgecolor='black')
plt.xlabel('Points')
plt.ylabel('Frequency')
plt.title('Points Distribution')

plt.subplot(1, 2, 2)
plt.boxplot(points_dist['points'])
plt.ylabel('Points')
plt.title('Points Boxplot')

plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Key Insights for ML Modeling

# COMMAND ----------

# Calculate win rate by grid position
win_rate_by_grid = race_results.groupBy("grid") \
    .agg(
        (sum(when(col("position") == 1, 1).otherwise(0)) / count("*")).alias("win_rate"),
        count("*").alias("races")
    ) \
    .filter("grid <= 20") \
    .orderBy("grid")

display(win_rate_by_grid)

# COMMAND ----------

# Visualize
win_rate_pd = win_rate_by_grid.toPandas()

plt.figure(figsize=(12, 6))
plt.bar(win_rate_pd['grid'], win_rate_pd['win_rate'])
plt.xlabel('Grid Position')
plt.ylabel('Win Rate')
plt.title('Win Rate by Starting Grid Position')
plt.xticks(range(1, 21))
plt.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary Statistics

# COMMAND ----------

# Key statistics
print("=" * 50)
print("F1 RACE PREDICTIONS - EDA SUMMARY")
print("=" * 50)
print(f"\nTotal Races Analyzed: {race_results.count()}")
print(f"Unique Drivers: {race_results.select('driver_name').distinct().count()}")
print(f"Unique Teams: {race_results.select('team').distinct().count()}")
print(f"Year Range: {race_results.agg(min('race_year')).collect()[0][0]} - {race_results.agg(max('race_year')).collect()[0][0]}")

# Win statistics
print(f"\nPole position (P1) win rate: {win_rate_pd[win_rate_pd['grid'] == 1]['win_rate'].values[0]:.1%}")
print(f"Grid-Finish correlation: {correlation.iloc[0, 1]:.3f}")

print("\n" + "=" * 50)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Next Steps
# MAGIC 
# MAGIC Based on EDA findings:
# MAGIC 1. **Grid position** is highly predictive of race outcome
# MAGIC 2. **Driver history** (wins, podiums) is important
# MAGIC 3. **Team performance** varies significantly
# MAGIC 4. Create features around these key factors for ML models

# COMMAND ----------

dbutils.notebook.exit("EDA Complete")

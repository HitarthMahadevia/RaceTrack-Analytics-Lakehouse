# Databricks notebook source
# MAGIC %md
# MAGIC # F1 Race Predictions - Model Deployment
# MAGIC 
# MAGIC Deploys the best model and creates prediction pipeline

# COMMAND ----------

import mlflow
import mlflow.pyfunc
import pandas as pd
from pyspark.sql.functions import *

# COMMAND ----------

# MAGIC %md
# MAGIC ## Load Best Model from MLflow

# COMMAND ----------

# Load the latest version of registered model
model_name = "f1_race_winner_predictor"
model_version = 1  # Use latest version

model_uri = f"models:/{model_name}/{model_version}"
loaded_model = mlflow.pyfunc.load_model(model_uri)

print(f"✅ Loaded model: {model_name} version {model_version}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Prediction Function

# COMMAND ----------

def predict_race_winner(race_id, grid_position, driver_stats, team_stats):
    '''
    Predict if a driver will win the race
    
    Args:
        race_id: Race identifier
        grid_position: Starting grid position
        driver_stats: Dictionary with driver statistics
        team_stats: Dictionary with team statistics
    
    Returns:
        Prediction probability
    '''
    
    # Prepare features
    features = pd.DataFrame([{
        'grid': grid_position,
        'win_rate': driver_stats.get('win_rate', 0),
        'podium_rate': driver_stats.get('podium_rate', 0),
        'cumulative_points': driver_stats.get('cumulative_points', 0),
        'team_win_rate': team_stats.get('team_win_rate', 0),
        'team_cumulative_points': team_stats.get('team_cumulative_points', 0),
        'recent_avg_position': driver_stats.get('recent_avg_position', 15),
        'recent_total_points': driver_stats.get('recent_total_points', 0)
    }])
    
    # Make prediction
    prediction_proba = loaded_model.predict(features)[0]
    
    return prediction_proba

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test Predictions

# COMMAND ----------

# Example: Predict for a top driver from pole position
test_prediction = predict_race_winner(
    race_id=1000,
    grid_position=1,
    driver_stats={
        'win_rate': 0.35,
        'podium_rate': 0.65,
        'cumulative_points': 3000,
        'recent_avg_position': 2.5,
        'recent_total_points': 100
    },
    team_stats={
        'team_win_rate': 0.40,
        'team_cumulative_points': 5000
    }
)

print(f"Win Probability (Pole + Top Driver): {test_prediction:.2%}")

# COMMAND ----------

# Example: Predict for midfield driver from P10
test_prediction_2 = predict_race_winner(
    race_id=1000,
    grid_position=10,
    driver_stats={
        'win_rate': 0.05,
        'podium_rate': 0.15,
        'cumulative_points': 500,
        'recent_avg_position': 12,
        'recent_total_points': 15
    },
    team_stats={
        'team_win_rate': 0.10,
        'team_cumulative_points': 1000
    }
)

print(f"Win Probability (P10 + Midfield): {test_prediction_2:.2%}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Batch Predictions for Upcoming Race

# COMMAND ----------

# Load features for all drivers in upcoming race
features_df = spark.table("f1_ml.race_prediction_features")

# Select latest race features (simulate upcoming race)
latest_features = features_df.orderBy(desc("result_id")).limit(20).toPandas()

# Feature columns
feature_columns = ['grid', 'win_rate', 'podium_rate', 'cumulative_points', 
                   'team_win_rate', 'team_cumulative_points', 
                   'recent_avg_position', 'recent_total_points']

X_predict = latest_features[feature_columns].fillna(0)

# Make predictions
predictions = loaded_model.predict(X_predict)

# Add predictions to dataframe
latest_features['win_probability'] = predictions
latest_features['predicted_winner'] = (predictions > 0.5).astype(int)

# Display predictions sorted by probability
prediction_results = latest_features[['grid', 'win_rate', 'team_win_rate', 'win_probability', 'predicted_winner']] \
    .sort_values('win_probability', ascending=False)

print("\nRace Winner Predictions:")
print(prediction_results.head(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Save Predictions

# COMMAND ----------

# Convert to Spark DataFrame and save
predictions_spark = spark.createDataFrame(latest_features)

# Save predictions
predictions_spark.write.mode("overwrite").saveAsTable("f1_ml.race_predictions")

print("✅ Predictions saved to f1_ml.race_predictions")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Deployment Summary

# COMMAND ----------

print("=" * 60)
print("MODEL DEPLOYMENT COMPLETE")
print("=" * 60)
print(f"\nModel: {model_name} v{model_version}")
print(f"Predictions generated for {len(latest_features)} drivers")
print(f"Top predicted winner: Grid {prediction_results.iloc[0]['grid']} with {prediction_results.iloc[0]['win_probability']:.1%} probability")
print("\nModel is ready for production use!")
print("=" * 60)

# COMMAND ----------

dbutils.notebook.exit("Deployment Complete")

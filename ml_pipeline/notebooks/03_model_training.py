# Databricks notebook source
# MAGIC %md
# MAGIC # F1 Race Predictions - Model Training
# MAGIC 
# MAGIC Trains multiple ML models to predict race winners using MLflow

# COMMAND ----------

# MAGIC %pip install mlflow scikit-learn xgboost

# COMMAND ----------

import mlflow
import mlflow.sklearn
import mlflow.xgboost
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import pandas as pd
import numpy as np

# COMMAND ----------

# MAGIC %md
# MAGIC ## Load Features

# COMMAND ----------

# Load ML features created in previous notebook
features_df = spark.table("f1_ml.race_prediction_features").toPandas()

print(f"Loaded {len(features_df)} records")
print(f"Features: {features_df.columns.tolist()}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Prepare Train/Test Split

# COMMAND ----------

# Separate features and target
feature_columns = ['grid', 'win_rate', 'podium_rate', 'cumulative_points', 
                   'team_win_rate', 'team_cumulative_points', 
                   'recent_avg_position', 'recent_total_points']

X = features_df[feature_columns]
y = features_df['is_winner']

# Handle any missing values
X = X.fillna(0)

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"Training set: {len(X_train)} samples")
print(f"Test set: {len(X_test)} samples")
print(f"Winners in train: {y_train.sum()} ({y_train.mean():.2%})")
print(f"Winners in test: {y_test.sum()} ({y_test.mean():.2%})")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Set up MLflow Experiment

# COMMAND ----------

# Set experiment
experiment_name = "/Users/your_email@example.com/f1_race_predictions"
mlflow.set_experiment(experiment_name)

print(f"MLflow Experiment: {experiment_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Train Model 1: Logistic Regression (Baseline)

# COMMAND ----------

with mlflow.start_run(run_name="logistic_regression_baseline"):
    
    # Train model
    model = LogisticRegression(max_iter=1000, random_state=42)
    model.fit(X_train, y_train)
    
    # Predictions
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    
    # Log parameters
    mlflow.log_param("model_type", "LogisticRegression")
    mlflow.log_param("max_iter", 1000)
    mlflow.log_param("random_state", 42)
    
    # Log metrics
    mlflow.log_metric("accuracy", accuracy)
    mlflow.log_metric("precision", precision)
    mlflow.log_metric("recall", recall)
    mlflow.log_metric("f1_score", f1)
    mlflow.log_metric("roc_auc", roc_auc)
    
    # Log model
    mlflow.sklearn.log_model(model, "model")
    
    print("Logistic Regression Results:")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")
    print(f"ROC-AUC: {roc_auc:.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Train Model 2: Random Forest

# COMMAND ----------

with mlflow.start_run(run_name="random_forest"):
    
    # Train model
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Predictions
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    
    # Log parameters
    mlflow.log_param("model_type", "RandomForest")
    mlflow.log_param("n_estimators", 100)
    mlflow.log_param("max_depth", 10)
    mlflow.log_param("min_samples_split", 5)
    
    # Log metrics
    mlflow.log_metric("accuracy", accuracy)
    mlflow.log_metric("precision", precision)
    mlflow.log_metric("recall", recall)
    mlflow.log_metric("f1_score", f1)
    mlflow.log_metric("roc_auc", roc_auc)
    
    # Feature importance
    feature_importance = dict(zip(feature_columns, model.feature_importances_))
    for feature, importance in feature_importance.items():
        mlflow.log_metric(f"importance_{feature}", importance)
    
    # Log model
    mlflow.sklearn.log_model(model, "model")
    
    print("Random Forest Results:")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")
    print(f"ROC-AUC: {roc_auc:.4f}")
    
    print("\nFeature Importance:")
    for feature, importance in sorted(feature_importance.items(), key=lambda x: x[1], reverse=True):
        print(f"  {feature}: {importance:.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Train Model 3: XGBoost (Best Performer)

# COMMAND ----------

with mlflow.start_run(run_name="xgboost_optimized"):
    
    # Train model
    model = XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        use_label_encoder=False,
        eval_metric='logloss'
    )
    model.fit(X_train, y_train)
    
    # Predictions
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    
    # Log parameters
    mlflow.log_param("model_type", "XGBoost")
    mlflow.log_param("n_estimators", 100)
    mlflow.log_param("max_depth", 6)
    mlflow.log_param("learning_rate", 0.1)
    mlflow.log_param("subsample", 0.8)
    
    # Log metrics
    mlflow.log_metric("accuracy", accuracy)
    mlflow.log_metric("precision", precision)
    mlflow.log_metric("recall", recall)
    mlflow.log_metric("f1_score", f1)
    mlflow.log_metric("roc_auc", roc_auc)
    
    # Feature importance
    feature_importance = dict(zip(feature_columns, model.feature_importances_))
    for feature, importance in feature_importance.items():
        mlflow.log_metric(f"importance_{feature}", importance)
    
    # Log model
    mlflow.xgboost.log_model(model, "model")
    
    # Register best model
    model_uri = f"runs:/{mlflow.active_run().info.run_id}/model"
    mlflow.register_model(model_uri, "f1_race_winner_predictor")
    
    print("XGBoost Results:")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")
    print(f"ROC-AUC: {roc_auc:.4f}")
    
    print("\nFeature Importance:")
    for feature, importance in sorted(feature_importance.items(), key=lambda x: x[1], reverse=True):
        print(f"  {feature}: {importance:.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Model Comparison Summary

# COMMAND ----------

print("=" * 60)
print("MODEL TRAINING COMPLETE")
print("=" * 60)
print("\nAll models trained and logged to MLflow!")
print("\nNext steps:")
print("1. Review model performance in MLflow UI")
print("2. Select best model for production")
print("3. Deploy model for predictions")
print("=" * 60)

# COMMAND ----------

dbutils.notebook.exit("Training Complete")

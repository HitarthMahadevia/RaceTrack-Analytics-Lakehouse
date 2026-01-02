# Databricks notebook source
# MAGIC %md
# MAGIC # Great Expectations Setup
# MAGIC This notebook initializes Great Expectations for F1 data validation

# COMMAND ----------

# MAGIC %pip install great-expectations==0.18.0

# COMMAND ----------

import great_expectations as ge
from great_expectations.core.batch import RuntimeBatchRequest
from great_expectations.data_context import BaseDataContext
from great_expectations.data_context.types.base import DataContextConfig
import json

print(f"Great Expectations version: {ge.__version__}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Data Context Configuration

# COMMAND ----------

# Define the configuration
config = DataContextConfig(
    datasources={
        "f1_databricks_datasource": {
            "class_name": "Datasource",
            "execution_engine": {
                "class_name": "SparkDFExecutionEngine"
            },
            "data_connectors": {
                "default_runtime_data_connector": {
                    "class_name": "RuntimeDataConnector",
                    "batch_identifiers": ["default_identifier_name"]
                }
            }
        }
    },
    store_backend_defaults={
        "default_store_backend_class": "InMemoryStoreBackend"
    }
)

# Create data context
context = ge.get_context(project_config=config)
print("✅ Great Expectations context created successfully!")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Verify Setup

# COMMAND ----------

# List available datasources
print("Available datasources:")
print(context.list_datasources())

# COMMAND ----------

dbutils.notebook.exit("Great Expectations setup completed successfully!")

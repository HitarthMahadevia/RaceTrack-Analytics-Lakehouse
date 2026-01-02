# Databricks notebook source
# MAGIC %md
# MAGIC # F1 Data Quality Validation
# MAGIC This notebook validates F1 data using Great Expectations

# COMMAND ----------

# MAGIC %run ./01_setup_great_expectations

# COMMAND ----------

import great_expectations as ge
from great_expectations.core.batch import RuntimeBatchRequest
import json
from pyspark.sql.functions import *

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

# Import configuration
# MAGIC %run ../../includes/configuration

# COMMAND ----------

# MAGIC %md
# MAGIC ## Helper Function to Validate Data

# COMMAND ----------

def validate_dataframe(df, expectation_suite_name, suite_file_path):
    """
    Validate a Spark DataFrame using Great Expectations
    
    Args:
        df: Spark DataFrame to validate
        expectation_suite_name: Name of the expectation suite
        suite_file_path: Path to the expectation suite JSON file
    
    Returns:
        validation_result: Great Expectations validation result
    """
    # Load expectation suite from file
    with open(suite_file_path, 'r') as f:
        suite_json = json.load(f)
    
    # Create expectation suite
    suite = context.add_expectation_suite(
        expectation_suite_name=expectation_suite_name,
        overwrite_existing=True
    )
    
    # Add expectations from JSON
    for expectation_config in suite_json.get("expectations", []):
        suite.add_expectation(expectation_configuration=expectation_config)
    
    # Create batch request
    batch_request = RuntimeBatchRequest(
        datasource_name="f1_databricks_datasource",
        data_connector_name="default_runtime_data_connector",
        data_asset_name=expectation_suite_name,
        runtime_parameters={"batch_data": df},
        batch_identifiers={"default_identifier_name": "default_identifier"}
    )
    
    # Get validator
    validator = context.get_validator(
        batch_request=batch_request,
        expectation_suite=suite
    )
    
    # Run validation
    results = validator.validate()
    
    return results

# COMMAND ----------

# MAGIC %md
# MAGIC ## Validate Circuits Data

# COMMAND ----------

# Read circuits data
circuits_df = spark.read.parquet(f"{processed_folder_path}/circuits")

# Validate
circuits_results = validate_dataframe(
    df=circuits_df,
    expectation_suite_name="circuits_suite",
    suite_file_path="/dbfs/FileStore/great_expectations/circuits_suite.json"
)

# Display results
print(f"Circuits Validation - Success: {circuits_results.success}")
print(f"Total Expectations: {len(circuits_results.results)}")
print(f"Successful: {sum([r.success for r in circuits_results.results])}")
print(f"Failed: {sum([not r.success for r in circuits_results.results])}")

if not circuits_results.success:
    print("\n❌ Failed Validations:")
    for result in circuits_results.results:
        if not result.success:
            print(f"  - {result.expectation_config.expectation_type}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Validate Races Data

# COMMAND ----------

# Read races data
races_df = spark.read.parquet(f"{processed_folder_path}/races")

# Validate
races_results = validate_dataframe(
    df=races_df,
    expectation_suite_name="races_suite",
    suite_file_path="/dbfs/FileStore/great_expectations/races_suite.json"
)

# Display results
print(f"Races Validation - Success: {races_results.success}")
print(f"Total Expectations: {len(races_results.results)}")
print(f"Successful: {sum([r.success for r in races_results.results])}")
print(f"Failed: {sum([not r.success for r in races_results.results])}")

if not races_results.success:
    print("\n❌ Failed Validations:")
    for result in races_results.results:
        if not result.success:
            print(f"  - {result.expectation_config.expectation_type}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Validate Drivers Data

# COMMAND ----------

# Read drivers data
drivers_df = spark.read.parquet(f"{processed_folder_path}/drivers")

# Validate
drivers_results = validate_dataframe(
    df=drivers_df,
    expectation_suite_name="drivers_suite",
    suite_file_path="/dbfs/FileStore/great_expectations/drivers_suite.json"
)

# Display results
print(f"Drivers Validation - Success: {drivers_results.success}")
print(f"Total Expectations: {len(drivers_results.results)}")
print(f"Successful: {sum([r.success for r in drivers_results.results])}")
print(f"Failed: {sum([not r.success for r in drivers_results.results])}")

if not drivers_results.success:
    print("\n❌ Failed Validations:")
    for result in drivers_results.results:
        if not result.success:
            print(f"  - {result.expectation_config.expectation_type}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Validate Constructors Data

# COMMAND ----------

# Read constructors data
constructors_df = spark.read.parquet(f"{processed_folder_path}/constructors")

# Validate
constructors_results = validate_dataframe(
    df=constructors_df,
    expectation_suite_name="constructors_suite",
    suite_file_path="/dbfs/FileStore/great_expectations/constructors_suite.json"
)

# Display results
print(f"Constructors Validation - Success: {constructors_results.success}")
print(f"Total Expectations: {len(constructors_results.results)}")
print(f"Successful: {sum([r.success for r in constructors_results.results])}")
print(f"Failed: {sum([not r.success for r in constructors_results.results])}")

if not constructors_results.success:
    print("\n❌ Failed Validations:")
    for result in constructors_results.results:
        if not result.success:
            print(f"  - {result.expectation_config.expectation_type}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Validate Results Data

# COMMAND ----------

# Read results data
results_df = spark.read.parquet(f"{processed_folder_path}/results")

# Validate
results_validation = validate_dataframe(
    df=results_df,
    expectation_suite_name="results_suite",
    suite_file_path="/dbfs/FileStore/great_expectations/results_suite.json"
)

# Display results
print(f"Results Validation - Success: {results_validation.success}")
print(f"Total Expectations: {len(results_validation.results)}")
print(f"Successful: {sum([r.success for r in results_validation.results])}")
print(f"Failed: {sum([not r.success for r in results_validation.results])}")

if not results_validation.success:
    print("\n❌ Failed Validations:")
    for result in results_validation.results:
        if not result.success:
            print(f"  - {result.expectation_config.expectation_type}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary Report

# COMMAND ----------

# Create summary
validation_summary = {
    "circuits": circuits_results.success,
    "races": races_results.success,
    "drivers": drivers_results.success,
    "constructors": constructors_results.success,
    "results": results_validation.success
}

print("=" * 50)
print("DATA QUALITY VALIDATION SUMMARY")
print("=" * 50)
for dataset, success in validation_summary.items():
    status = "✅ PASSED" if success else "❌ FAILED"
    print(f"{dataset.upper()}: {status}")
print("=" * 50)

# Overall status
all_passed = all(validation_summary.values())
if all_passed:
    print("\n🎉 ALL DATA QUALITY CHECKS PASSED!")
    dbutils.notebook.exit("Success")
else:
    print("\n⚠️ SOME DATA QUALITY CHECKS FAILED - REVIEW ABOVE")
    dbutils.notebook.exit("Failed")

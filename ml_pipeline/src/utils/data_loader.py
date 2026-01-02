# Data Loading Utilities for ML Pipeline

from pyspark.sql import SparkSession
import pandas as pd

class F1DataLoader:
    '''
    Utility class to load F1 data for ML training
    '''
    
    def __init__(self, spark=None):
        self.spark = spark or SparkSession.builder.getOrCreate()
    
    def load_race_results(self, path=None):
        '''
        Load race results data
        
        Args:
            path: Optional custom path
        
        Returns:
            Spark DataFrame
        '''
        if path:
            return self.spark.read.parquet(path)
        else:
            # Load from dbt mart
            return self.spark.table("f1_presentation.race_results")
    
    def load_driver_standings(self, path=None):
        '''Load driver standings data'''
        if path:
            return self.spark.read.parquet(path)
        else:
            return self.spark.table("f1_presentation.driver_standings")
    
    def load_processed_data(self, table_name):
        '''
        Load data from processed layer
        
        Args:
            table_name: Name of the table (circuits, drivers, etc.)
        
        Returns:
            Spark DataFrame
        '''
        return self.spark.table(f"f1_processed.{table_name}")
    
    def prepare_training_data(self, min_year=2010):
        '''
        Prepare complete training dataset with features
        
        Args:
            min_year: Minimum year to include (for recent data)
        
        Returns:
            Pandas DataFrame ready for sklearn
        '''
        
        # Load race results
        results_df = self.load_race_results()
        
        # Filter by year
        results_df = results_df.filter(f"race_year >= {min_year}")
        
        # Create target variable (is_winner)
        results_df = results_df.withColumn(
            'is_winner',
            (results_df.position == 1).cast('int')
        )
        
        # Select features for training
        feature_columns = [
            'race_year',
            'grid',
            'driver_number',
            'points',
            'is_winner'
        ]
        
        # Convert to Pandas for sklearn
        pandas_df = results_df.select(feature_columns).toPandas()
        
        return pandas_df
    
    def create_feature_matrix(self, df, target_col='is_winner'):
        '''
        Create X (features) and y (target) matrices
        
        Args:
            df: Pandas DataFrame
            target_col: Name of target column
        
        Returns:
            X, y for training
        '''
        
        # Separate features and target
        X = df.drop(columns=[target_col])
        y = df[target_col]
        
        # Handle missing values
        X = X.fillna(0)
        
        return X, y

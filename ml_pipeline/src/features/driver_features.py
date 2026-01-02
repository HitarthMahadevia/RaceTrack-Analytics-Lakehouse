# Driver Feature Engineering
# Calculates historical performance metrics for drivers

from pyspark.sql import DataFrame
from pyspark.sql.functions import *
from pyspark.sql.window import Window

def calculate_driver_features(results_df: DataFrame, drivers_df: DataFrame) -> DataFrame:
    '''
    Calculate driver performance features
    
    Args:
        results_df: Race results dataframe
        drivers_df: Drivers dataframe
    
    Returns:
        DataFrame with driver features
    '''
    
    # Window for rolling calculations
    driver_window = Window.partitionBy('driver_id').orderBy('race_date')
    
    # Calculate cumulative stats
    driver_stats = results_df.groupBy('driver_id').agg(
        # Win rate
        (sum(when(col('position') == 1, 1).otherwise(0)) / count('*')).alias('win_rate'),
        
        # Podium rate
        (sum(when(col('position') <= 3, 1).otherwise(0)) / count('*')).alias('podium_rate'),
        
        # Average finish position
        avg('position').alias('avg_finish_position'),
        
        # DNF rate (Did Not Finish)
        (sum(when(col('position').isNull(), 1).otherwise(0)) / count('*')).alias('dnf_rate'),
        
        # Career points
        sum('points').alias('career_points'),
        
        # Total races
        count('*').alias('total_races'),
        
        # Wins
        sum(when(col('position') == 1, 1).otherwise(0)).alias('career_wins'),
        
        # Podiums
        sum(when(col('position') <= 3, 1).otherwise(0)).alias('career_podiums')
    )
    
    # Join with driver info
    driver_features = drivers_df.join(driver_stats, 'driver_id', 'left')
    
    # Fill nulls for new drivers
    driver_features = driver_features.fillna({
        'win_rate': 0.0,
        'podium_rate': 0.0,
        'avg_finish_position': 20.0,
        'dnf_rate': 0.0,
        'career_points': 0,
        'total_races': 0,
        'career_wins': 0,
        'career_podiums': 0
    })
    
    return driver_features

def calculate_recent_form(results_df: DataFrame, n_races: int = 5) -> DataFrame:
    '''
    Calculate driver form based on last N races
    
    Args:
        results_df: Race results dataframe
        n_races: Number of recent races to consider
    
    Returns:
        DataFrame with recent form features
    '''
    
    # Window for last N races per driver
    recent_window = Window.partitionBy('driver_id').orderBy(desc('race_date')).rowsBetween(0, n_races - 1)
    
    recent_form = results_df.withColumn(
        'recent_avg_position',
        avg('position').over(recent_window)
    ).withColumn(
        'recent_wins',
        sum(when(col('position') == 1, 1).otherwise(0)).over(recent_window)
    ).withColumn(
        'recent_podiums',
        sum(when(col('position') <= 3, 1).otherwise(0)).over(recent_window)
    ).withColumn(
        'recent_points',
        sum('points').over(recent_window)
    )
    
    return recent_form

def calculate_circuit_driver_performance(results_df: DataFrame) -> DataFrame:
    '''
    Calculate driver performance at specific circuits
    
    Args:
        results_df: Race results dataframe
    
    Returns:
        DataFrame with circuit-specific driver stats
    '''
    
    circuit_driver_stats = results_df.groupBy('driver_id', 'circuit_id').agg(
        avg('position').alias('circuit_avg_position'),
        sum(when(col('position') == 1, 1).otherwise(0)).alias('circuit_wins'),
        count('*').alias('circuit_races')
    )
    
    return circuit_driver_stats

# Circuit Feature Engineering
# Calculates circuit characteristics and statistics

from pyspark.sql import DataFrame
from pyspark.sql.functions import *

def calculate_circuit_features(circuits_df: DataFrame, results_df: DataFrame) -> DataFrame:
    '''
    Calculate circuit characteristics
    
    Args:
        circuits_df: Circuits dataframe
        results_df: Race results dataframe
    
    Returns:
        DataFrame with circuit features
    '''
    
    # Calculate circuit stats from historical data
    circuit_stats = results_df.groupBy('circuit_id').agg(
        # Average number of overtakes (estimated by position changes)
        avg('grid' - 'position').alias('avg_position_changes'),
        
        # Winner's average grid position (pole advantage)
        avg(when(col('position') == 1, col('grid'))).alias('winner_avg_grid'),
        
        # Safety car likelihood (estimate from DNF rate)
        (sum(when(col('position').isNull(), 1).otherwise(0)) / count('*')).alias('dnf_rate'),
        
        # Total races at circuit
        count('*').alias('circuit_total_races')
    )
    
    # Join with circuit info
    circuit_features = circuits_df.join(circuit_stats, 'circuit_id', 'left')
    
    # Add derived features
    circuit_features = circuit_features.withColumn(
        'overtaking_difficulty',
        when(col('avg_position_changes') < -1, 'high')
        .when(col('avg_position_changes') > 1, 'low')
        .otherwise('medium')
    ).withColumn(
        'pole_advantage',
        when(col('winner_avg_grid') <= 2, 'high')
        .when(col('winner_avg_grid') <= 5, 'medium')
        .otherwise('low')
    )
    
    return circuit_features

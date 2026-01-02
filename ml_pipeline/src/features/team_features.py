# Team/Constructor Feature Engineering
# Calculates historical performance metrics for teams

from pyspark.sql import DataFrame
from pyspark.sql.functions import *

def calculate_team_features(results_df: DataFrame, constructors_df: DataFrame) -> DataFrame:
    '''
    Calculate constructor/team performance features
    
    Args:
        results_df: Race results dataframe
        constructors_df: Constructors dataframe
    
    Returns:
        DataFrame with team features
    '''
    
    # Calculate team stats
    team_stats = results_df.groupBy('constructor_id').agg(
        # Win rate
        (sum(when(col('position') == 1, 1).otherwise(0)) / count('*')).alias('team_win_rate'),
        
        # Podium rate
        (sum(when(col('position') <= 3, 1).otherwise(0)) / count('*')).alias('team_podium_rate'),
        
        # Reliability (% of races finished)
        (sum(when(col('position').isNotNull(), 1).otherwise(0)) / count('*')).alias('team_reliability'),
        
        # Average finish position
        avg('position').alias('team_avg_position'),
        
        # Total points
        sum('points').alias('team_total_points'),
        
        # Total races
        count('*').alias('team_total_races')
    )
    
    # Join with constructor info
    team_features = constructors_df.join(team_stats, 'constructor_id', 'left')
    
    # Fill nulls
    team_features = team_features.fillna({
        'team_win_rate': 0.0,
        'team_podium_rate': 0.0,
        'team_reliability': 0.5,
        'team_avg_position': 15.0,
        'team_total_points': 0,
        'team_total_races': 0
    })
    
    return team_features

def calculate_team_circuit_performance(results_df: DataFrame) -> DataFrame:
    '''
    Calculate team performance at specific circuits
    
    Args:
        results_df: Race results dataframe
    
    Returns:
        DataFrame with circuit-specific team stats
    '''
    
    team_circuit_stats = results_df.groupBy('constructor_id', 'circuit_id').agg(
        avg('position').alias('team_circuit_avg_position'),
        sum(when(col('position') == 1, 1).otherwise(0)).alias('team_circuit_wins')
    )
    
    return team_circuit_stats

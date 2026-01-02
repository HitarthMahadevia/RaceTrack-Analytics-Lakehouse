-- Mart model: Dominant drivers analysis
-- Identifies the most successful drivers across all seasons
-- NEW MODEL - not in original project!

{{ config(
    materialized='table',
    tags=['marts', 'analysis']
) }}

with driver_standings as (
    select * from {{ ref('driver_standings') }}
),

driver_career_stats as (
    select
        driver_name,
        driver_nationality,
        count(distinct race_year) as seasons_competed,
        sum(total_points) as career_points,
        sum(wins) as career_wins,
        sum(podiums) as career_podiums,
        sum(total_races) as career_races,
        count(case when championship_position = 1 then 1 end) as championships_won,
        avg(total_points) as avg_points_per_season,
        round(sum(wins) * 100.0 / sum(total_races), 2) as win_percentage,
        round(sum(podiums) * 100.0 / sum(total_races), 2) as podium_percentage
    from driver_standings
    group by
        driver_name,
        driver_nationality
),

ranked_drivers as (
    select
        driver_name,
        driver_nationality,
        seasons_competed,
        career_points,
        career_wins,
        career_podiums,
        career_races,
        championships_won,
        avg_points_per_season,
        win_percentage,
        podium_percentage,
        rank() over (order by career_points desc) as rank_by_points,
        rank() over (order by career_wins desc) as rank_by_wins,
        rank() over (order by championships_won desc) as rank_by_championships,
        -- Dominance score (weighted formula)
        (career_wins * 3) + (career_podiums * 2) + (championships_won * 10) as dominance_score,
        {{ add_audit_columns() }}
    from driver_career_stats
)

select * from ranked_drivers
order by dominance_score desc

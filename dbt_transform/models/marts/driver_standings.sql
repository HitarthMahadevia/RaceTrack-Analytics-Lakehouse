-- Mart model: Driver championship standings
-- This replaces transformation/notebooks/2.driver_standings.py
-- Calculates points and rankings for drivers

{{ config(
    materialized='table',
    tags=['marts', 'standings']
) }}

with race_results as (
    select * from {{ ref('race_results') }}
),

driver_points as (
    select
        race_year,
        driver_name,
        driver_nationality,
        team,
        sum(points) as total_points,
        count(*) as total_races,
        count(case when position = 1 then 1 end) as wins,
        count(case when position <= 3 then 1 end) as podiums,
        count(case when position <= 10 then 1 end) as points_finishes
    from race_results
    group by
        race_year,
        driver_name,
        driver_nationality,
        team
),

ranked as (
    select
        race_year,
        driver_name,
        driver_nationality,
        team,
        total_points,
        total_races,
        wins,
        podiums,
        points_finishes,
        rank() over (partition by race_year order by total_points desc, wins desc) as championship_position,
        current_timestamp() as created_date
    from driver_points
)

select * from ranked
order by race_year desc, championship_position

-- Mart model: Complete race results
-- This replaces transformation/notebooks/1.race_results.py
-- Comprehensive race results with all relevant information

{{ config(
    materialized='table',
    tags=['marts', 'race_results']
) }}

with race_circuits as (
    select * from {{ ref('int_race_circuits') }}
),

results as (
    select * from {{ ref('stg_results') }}
),

drivers as (
    select * from {{ ref('stg_drivers') }}
),

constructors as (
    select * from {{ ref('stg_constructors') }}
),

final as (
    select
        race_circuits.race_year,
        race_circuits.race_name,
        race_circuits.race_date,
        race_circuits.circuit_location,
        drivers.full_name as driver_name,
        drivers.driver_number,
        drivers.nationality as driver_nationality,
        constructors.name as team,
        results.grid,
        results.fastest_lap,
        results.race_time,
        results.points,
        results.position,
        results.laps,
        results.fastest_lap_time,
        current_timestamp() as created_date
    from results
    inner join race_circuits
        on results.race_id = race_circuits.race_id
    inner join drivers
        on results.driver_id = drivers.driver_id
    inner join constructors
        on results.constructor_id = constructors.constructor_id
)

select * from final

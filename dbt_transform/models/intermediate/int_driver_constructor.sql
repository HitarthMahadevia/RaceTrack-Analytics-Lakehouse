-- Intermediate model: driver and constructor combinations
-- Maps which drivers drove for which teams

{{ config(
    materialized='view',
    tags=['intermediate', 'drivers']
) }}

with results as (
    select distinct
        driver_id,
        constructor_id,
        race_id
    from {{ ref('stg_results') }}
),

drivers as (
    select * from {{ ref('stg_drivers') }}
),

constructors as (
    select * from {{ ref('stg_constructors') }}
),

joined as (
    select
        drivers.driver_id,
        drivers.full_name as driver_name,
        drivers.driver_number,
        drivers.code as driver_code,
        drivers.nationality as driver_nationality,
        constructors.constructor_id,
        constructors.name as team_name,
        constructors.nationality as team_nationality,
        results.race_id
    from results
    inner join drivers
        on results.driver_id = drivers.driver_id
    inner join constructors
        on results.constructor_id = constructors.constructor_id
)

select * from joined

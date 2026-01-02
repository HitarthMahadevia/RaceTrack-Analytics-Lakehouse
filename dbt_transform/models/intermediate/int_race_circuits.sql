-- Intermediate model: races joined with circuits
-- Combines race and circuit information

{{ config(
    materialized='view',
    tags=['intermediate', 'races']
) }}

with races as (
    select * from {{ ref('stg_races') }}
),

circuits as (
    select * from {{ ref('stg_circuits') }}
),

joined as (
    select
        races.race_id,
        races.race_year,
        races.round,
        races.race_name,
        races.race_date,
        races.race_timestamp,
        circuits.circuit_id,
        circuits.name as circuit_name,
        circuits.location as circuit_location,
        circuits.country as circuit_country,
        circuits.latitude,
        circuits.longitude
    from races
    inner join circuits
        on races.circuit_id = circuits.circuit_id
)

select * from joined

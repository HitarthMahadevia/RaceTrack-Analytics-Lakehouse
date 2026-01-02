-- Staging model for results
-- Cleans and standardizes race results data from processed layer

{{ config(
    materialized='view',
    tags=['staging', 'results']
) }}

with source as (
    select * from hive_metastore.f1_processed.results
),

renamed as (
    select
        result_id,
        race_id,
        driver_id,
        constructor_id,
        number,
        grid,
        position,
        position_text,
        position_order,
        points,
        laps,
        time as race_time,
        milliseconds,
        fastest_lap,
        fastest_lap_time,
        fastest_lap_speed,
        status_id,
        data_source,
        ingestion_date,
        -- Add data quality flag
        case 
            when result_id is null then false
            when race_id is null then false
            when driver_id is null then false
            when constructor_id is null then false
            when points < 0 then false
            else true
        end as is_valid
    from source
)

select * from renamed
where is_valid = true

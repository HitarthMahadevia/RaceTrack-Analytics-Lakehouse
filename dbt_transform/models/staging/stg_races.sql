-- Staging model for races
-- Cleans and standardizes race data from processed layer

{{ config(
    materialized='view',
    tags=['staging', 'races']
) }}

with source as (
    select * from hive_metastore.f1_processed.races
),

renamed as (
    select
        race_id,
        race_year,
        round,
        circuit_id,
        name as race_name,
        date as race_date,
        race_timestamp,
        data_source,
        ingestion_date,
        -- Add data quality flag
        case 
            when race_id is null then false
            when race_year is null then false
            when race_year < 1950 or race_year > 2030 then false
            when circuit_id is null then false
            else true
        end as is_valid
    from source
)

select * from renamed
where is_valid = true

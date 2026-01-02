-- Staging model for circuits
-- Cleans and standardizes circuit data from processed layer

{{ config(
    materialized='view',
    tags=['staging', 'circuits']
) }}

with source as (
    select * from hive_metastore.f1_processed.circuits
),

renamed as (
    select
        circuit_id,
        circuit_ref,
        name,
        location,
        country,
        latitude,
        longitude,
        altitude,
        data_source,
        ingestion_date,
        -- Add data quality flag
        case 
            when circuit_id is null then false
            when name is null then false
            when latitude < -90 or latitude > 90 then false
            when longitude < -180 or longitude > 180 then false
            else true
        end as is_valid
    from source
)

select * from renamed
where is_valid = true

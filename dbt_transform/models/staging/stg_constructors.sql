-- Staging model for constructors
-- Cleans and standardizes constructor/team data from processed layer

{{ config(
    materialized='view',
    tags=['staging', 'constructors']
) }}

with source as (
    select * from hive_metastore.f1_processed.constructors
),

renamed as (
    select
        constructor_id,
        constructor_ref,
        name,
        nationality,
        data_source,
        ingestion_date,
        -- Add data quality flag
        case 
            when constructor_id is null then false
            when name is null then false
            else true
        end as is_valid
    from source
)

select * from renamed
where is_valid = true

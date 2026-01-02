-- Staging model for drivers
-- Cleans and standardizes driver data from processed layer

{{ config(
    materialized='view',
    tags=['staging', 'drivers']
) }}

with source as (
    select * from hive_metastore.f1_processed.drivers
),

renamed as (
    select
        driver_id,
        driver_ref,
        number as driver_number,
        code,
        forename,
        surname,
        concat(forename, ' ', surname) as full_name,
        dob as date_of_birth,
        nationality,
        data_source,
        ingestion_date,
        -- Add data quality flag
        case 
            when driver_id is null then false
            when forename is null then false
            when surname is null then false
            else true
        end as is_valid
    from source
)

select * from renamed
where is_valid = true

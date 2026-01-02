-- Test: Ensure each year has a championship winner
-- Every season should have a position 1 driver

with years_with_winners as (
    select distinct race_year
    from {{ ref('driver_standings') }}
    where championship_position = 1
),

all_years as (
    select distinct race_year
    from {{ ref('driver_standings') }}
)

select
    all_years.race_year
from all_years
left join years_with_winners
    on all_years.race_year = years_with_winners.race_year
where years_with_winners.race_year is null

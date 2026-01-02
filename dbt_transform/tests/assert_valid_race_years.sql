-- Test: Ensure race years are within valid range
-- F1 started in 1950

select
    race_year,
    count(*) as invalid_count
from {{ ref('race_results') }}
where race_year < 1950 or race_year > year(current_date()) + 1
group by race_year

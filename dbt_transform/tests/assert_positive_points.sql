-- Test: Ensure all points values are non-negative
-- Points should never be negative in F1

select
    race_year,
    race_name,
    driver_name,
    points
from {{ ref('race_results') }}
where points < 0

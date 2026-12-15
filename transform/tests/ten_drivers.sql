-- Fails unless the series table has exactly ten drivers.
select count(*) as driver_count
from {{ ref('series') }}
where is_driver
having count(*) <> 10

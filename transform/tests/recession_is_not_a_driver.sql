-- Fails when the recession series is treated as a driver.
select series_id
from {{ ref('series') }}
where series_id = 'USREC'
  and is_driver

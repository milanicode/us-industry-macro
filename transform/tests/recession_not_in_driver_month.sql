-- Fails if the recession label was given a monthly move.
select series_id
from {{ ref('driver_month') }}
where series_id = 'USREC'

-- Fails when the finished monthly table has no rows.
select 1 as empty_panel
from (select count(*) as row_count from {{ ref('monthly_panel') }}) as counts
where row_count = 0

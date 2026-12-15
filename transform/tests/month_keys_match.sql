-- Fails when a panel month is not on the month list.
select panel.month_end_date
from {{ ref('monthly_panel') }} as panel
left join {{ ref('month') }} as month
    on panel.month_end_date = month.month_end_date
where month.month_end_date is null

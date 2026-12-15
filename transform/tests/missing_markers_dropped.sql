-- Fails when a missing-marker row leaked through as a decimal near -1.
select month_end_date, industry_code, total_return, treasury_bill
from {{ ref('industry_return') }}
where total_return <= -0.99
   or treasury_bill <= -0.99

-- Fails when an industry gain uses a code that is not on the industry list.
select industry_return.industry_code
from {{ ref('industry_return') }} as industry_return
left join {{ ref('industry') }} as industry
    on industry_return.industry_code = industry.industry_code
where industry.industry_code is null

-- Fails when excess return is still in percent.
-- A decimal monthly excess return is a small number. Values still in percent
-- would average well above one half.
select avg(abs(excess_return)) as average_absolute_excess_return
from {{ ref('monthly_panel') }}
having avg(abs(excess_return)) > 0.5

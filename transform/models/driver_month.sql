-- Driver-month fact. The prior month has to exist so the move can be calculated.
-- Every daily series, including oil, uses the last published value in the month.
-- Copper and gold stay on the published monthly number, because FRED does not
-- publish a daily series for either one. Unemployment and inflation are monthly too.
-- USREC is not in this fact. It is a label on the month dimension.

with observations as (
    select
        series_id,
        obs_date,
        date_trunc('month', obs_date)::date as month_start,
        value
    from {{ source('raw', 'fred_observation') }}
    where value is not null
),

month_end_level as (
    select
        series.series_id,
        observations.month_start,
        arg_max(observations.value, observations.obs_date) as level
    from observations
    inner join {{ ref('series') }} as series
        on observations.series_id = series.series_id
    where series.is_driver
      and series.level_rule = 'month_end'
    group by series.series_id, observations.month_start
),

published_monthly as (
    select
        series.series_id,
        observations.month_start,
        avg(observations.value) as level
    from observations
    inner join {{ ref('series') }} as series
        on observations.series_id = series.series_id
    where series.is_driver
      and series.level_rule = 'monthly'
    group by series.series_id, observations.month_start
),

levels as (
    select * from month_end_level
    union all
    select * from published_monthly
),

with_prior as (
    select
        series_id,
        month_start,
        level,
        lag(level) over (partition by series_id order by month_start) as prior_level
    from levels
),

moves as (
    select
        with_prior.series_id,
        last_day(with_prior.month_start) as month_end_date,
        with_prior.level,
        case
            when series.move_kind = 'percent'
                then (with_prior.level - with_prior.prior_level) / with_prior.prior_level
            else with_prior.level - with_prior.prior_level
        end as monthly_move
    from with_prior
    inner join {{ ref('series') }} as series
        on with_prior.series_id = series.series_id
    where with_prior.prior_level is not null
      and (
          series.move_kind <> 'percent'
          or with_prior.prior_level <> 0
      )
)

select
    moves.month_end_date,
    series.driver_id,
    series.series_id,
    series.plain_name as driver_name,
    moves.level,
    moves.monthly_move
from moves
inner join {{ ref('series') }} as series
    on moves.series_id = series.series_id
where series.is_driver

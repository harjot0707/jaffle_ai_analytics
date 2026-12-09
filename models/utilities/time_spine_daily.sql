-- models/utilities/time_spine_daily.sql
{{ config(materialized='table') }}
select
  unnest(
    generate_series(date '2018-01-01', date '2018-12-31', interval 1 day)
  )::date as date_day
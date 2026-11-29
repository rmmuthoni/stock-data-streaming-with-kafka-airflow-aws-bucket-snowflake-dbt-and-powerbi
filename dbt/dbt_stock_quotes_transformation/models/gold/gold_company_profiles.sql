{{
  config(
    materialized = 'incremental',
    unique_key = 'symbol',
    incremental_strategy = 'delete+insert'
    )
}}

SELECT 
    record_id,
    company_name,
    country,
    currency,
    exchange_market,
    industry,
    floating_share,
    ipo_date,
    market_capitalization,
    symbol,
    share_outstanding,
    snowflake_ingest_ts AS last_updated
FROM {{ ref('silver_company_profiles') }}
{% if is_incremental() %}
WHERE record_id > (SELECT MAX(record_id) FROM {{ this  }})
{% endif %}
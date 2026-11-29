{{
  config(
    materialized = 'incremental',
    unique_key = 'symbol',
    incremental_strategy = 'delete+insert',
    on_schema_change = 'append_new_columns'
    )
}} 

SELECT 
    record_id,
    symbol,
    m_52_week_high,
    m_52_week_low,
    eps_annual,
    pe_ratio,
    eps_ttm,
    snowflake_ingest_ts AS last_update
FROM {{ ref('silver_company_financials') }} 
{% if is_incremental() %}
WHERE record_id > (SELECT MAX(record_id) FROM {{ this  }})
{% endif %}
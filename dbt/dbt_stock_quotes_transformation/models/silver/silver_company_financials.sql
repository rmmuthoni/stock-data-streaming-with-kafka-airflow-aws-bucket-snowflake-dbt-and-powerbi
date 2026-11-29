{{
  config(
    materialized = 'incremental',
    unique_key = 'record_id',
    incremental_strategy = 'delete+insert'
    )
}}

WITH bronze_company_financials AS (
    SELECT 
        *
    FROM {{ ref('bronze_company_financials') }}
    {% if is_incremental() %}
    WHERE record_id > (SELECT MAX(record_id) FROM {{ this  }})
    {% endif %}
),

extracted_financials AS (
    SELECT 
        record_id,
        src:symbol::STRING AS symbol,
        src['52WeekHigh']::FLOAT AS m_52_week_high,
        src['52WeekLow']::FLOAT AS m_52_week_low,
        src['epsAnnual']::FLOAT AS eps_annual,
        src['peTTM']::FLOAT AS pe_ratio,
        src['epsTTM']::FLOAT AS eps_ttm,
        snowflake_ingest_ts,
        file_name
    FROM bronze_company_financials
    
    QUALIFY ROW_NUMBER() OVER(PARTITION BY symbol ORDER BY record_id DESC) = 1
)

SELECT * FROM extracted_financials
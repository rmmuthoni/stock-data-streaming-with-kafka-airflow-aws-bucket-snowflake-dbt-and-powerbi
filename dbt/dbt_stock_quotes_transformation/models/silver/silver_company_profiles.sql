{{
  config(
    materialized = 'incremental',
    unique_key = 'record_id',
    incremental_strategy = 'delete+insert',
    on_schema_change = 'sync_all_columns'
    )
}} 

WITH bronze_company_profiles AS (
    SELECT 
        src,
        file_name,
        snowflake_ingest_ts,
        record_id
    FROM {{ ref('bronze_company_profiles') }}
    {% if is_incremental() %}
    WHERE record_id > (SELECT MAX(record_id) FROM {{ this }})
    {% endif %}
),

{# EXTRACT COMPANY PROFILES FROM THE JSON #}
extracted_profile_data AS (
    SELECT
        record_id,
        src:name::STRING AS company_name,
        src:country::STRING AS country,
        src:currency::STRING AS currency,
        src:exchange::STRING AS exchange_market,
        src:finnhubIndustry::STRING AS industry,
        src:floatingShare::STRING AS floating_share,
        src:ipo::DATE AS ipo_date,
        src:marketCapitalization::FLOAT AS market_capitalization,
        src:ticker::STRING AS symbol,
        src:shareOutstanding::FLOAT AS share_outstanding,
        snowflake_ingest_ts,
        file_name AS source_file
    FROM bronze_company_profiles

    {# REMOVE DUPLICATES #}
    QUALIFY ROW_NUMBER() OVER(PARTITION BY symbol ORDER BY record_id DESC) = 1
)

SELECT * FROM extracted_profile_data
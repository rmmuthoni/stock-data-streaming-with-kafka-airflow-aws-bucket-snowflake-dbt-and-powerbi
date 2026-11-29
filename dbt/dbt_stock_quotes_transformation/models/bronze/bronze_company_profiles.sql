{{
  config(
    materialized = 'incremental',
    incremental_strategy = 'append',
    on_schema_change = 'append_new_columns'
    )
}}


SELECT 
    * 
FROM {{ source('source', 'raw_company_profiles') }}
{% if is_incremental() %}
WHERE record_id > (SELECT MAX(record_id) FROM {{ this  }})
{% endif %}
{{
  config(
        materialized = 'incremental',
        incremental_strategy='append',
        on_schema_change='append_new_columns'
    )
}}

SELECT 
    * 
FROM {{ source('source', 'raw_company_financials') }}
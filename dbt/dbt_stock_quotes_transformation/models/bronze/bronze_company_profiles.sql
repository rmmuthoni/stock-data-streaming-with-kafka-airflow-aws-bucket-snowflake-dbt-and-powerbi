
SELECT 
    * 
FROM {{ source('source', 'raw_company_profiles') }}
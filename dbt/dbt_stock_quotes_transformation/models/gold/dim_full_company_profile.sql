WITH gold_company_profiles AS (
	SELECT 
		*
	FROM {{ ref('gold_company_profiles') }}
),

gold_company_financials AS (
	SELECT 
		*
	FROM {{ ref('gold_company_financials') }}
),

combined_company_info AS (
	SELECT 
		profiles.symbol,
		company_name,
		country,
		currency,
		industry,
		floating_share,
		ipo_date,
		market_capitalization,
		share_outstanding,
		m_52_week_high,
		m_52_week_low,
		eps_annual,
		pe_ratio,
		eps_ttm,
		CURRENT_DATE() as last_update
	FROM gold_company_profiles AS profiles
	LEFT JOIN gold_company_financials as financials
		ON profiles.symbol = financials.symbol
)

SELECT * FROM combined_company_info


import sys 
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from typing import Any
from airflow.sdk import task 
from airflow.providers.snowflake.hooks.snowflake import SnowflakeHook 
import common_settings as settings
from datetime import datetime
import io
import json


@task
def upload_financials_json_to_snowflake(company_financials: list[dict[str, Any]] | None = None) -> None:
    """Uploads company financials to snowflake staging table"""
    # Incase there are no files
    if not company_financials:
        print(f"No data found in {company_financials} object. It it empty")

    # Create a Snowflake Hook 
    snowflake_hook = SnowflakeHook(snowflake_conn_id="snowflake_default") 
    
    with snowflake_hook.get_conn() as conn:
        with conn.cursor() as cursor:

            # Loop through the JSON and upload to stage 
            for company_financial in company_financials:
                if not company_financial:
                    print(f"Error, {company_financial} must be empty")
                    continue 

                # Convert Dicts into in-memory stream 
                json_stream = io.BytesIO(json.dumps(company_financial).encode("utf-8"))

                # Create the target filename for snowflake
                current_timestamp = datetime.now().isoformat()
                current_symbol = company_financial.get("symbol") 
                file_name = f"{current_symbol}-{current_timestamp}.json"

                # Send to Snowflake
                put_sql = f"PUT file://{str(file_name)} @PROD_STOCK_MARKET.STAGING.STG_RAW_COMPANY_FINANCIALS AUTO_COMPRESS=TRUE"
                cursor.execute(put_sql, file_stream=json_stream)
                print(f"Success: {file_name} was PUT into Snowflake STG_RAW_COMPANY_FINANCIALS. SQL Statement = {put_sql}")
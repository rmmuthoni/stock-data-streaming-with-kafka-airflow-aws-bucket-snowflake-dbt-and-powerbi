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
def upload_profiles_to_snowflake_stage(company_profiles: list[dict[str, Any]] | None = None) -> None:
    """Uploades the downloaded profiles to a snowflake stage""" 
    # Incase list is empty / No data 
    if not company_profiles: 
        print(f"No data found in {company_profiles} object: May be empty") 

    # Create a snowflake hook 
    snowflake_hook = SnowflakeHook(snowflake_conn_id="snowflake_default") 

    try:
        with snowflake_hook.get_conn() as conn:
            with conn.cursor() as cursor:

                # Process each profile and upload to the staging table 
                for company_profile in company_profiles:
                    if not company_profile:
                        print(f"Error, {company_profile} might be empty")
                        continue 

                    # Create an in-memory stream 
                    json_stream = io.BytesIO(json.dumps(company_profile).encode("utf-8"))

                    # Create target filename for the stage 
                    current_timestamp = datetime.now().isoformat() 
                    current_symbol = company_profile.get("ticker") 
                    file_name = f"{current_symbol}-{current_timestamp}.json" 

                    # Send to snowflake 
                    put_sql = f"PUT file://{str(file_name)} @PROD_STOCK_MARKET.STAGING.STG_RAW_COMPANY_PROFILES AUTO_COMPRESS=TRUE"
                    cursor.execute(put_sql, file_stream=json_stream) 
                    print(f"Success: {file_name} was PUT into Snowflake stage. SQL Statement = {put_sql}")
    
    except Exception as e:
        print(f"Error while putting object in snowflake stage. Error = {e}")
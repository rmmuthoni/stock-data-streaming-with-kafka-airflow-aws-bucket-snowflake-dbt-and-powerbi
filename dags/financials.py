from pathlib import Path 
import sys 
from airflow.sdk import dag, task 
from datetime import datetime, timedelta

# HOME Path 
AIRFLOW_HOME = Path("/opt/airflow") 
if str(AIRFLOW_HOME) not in sys.path:
    sys.path.insert(0, str(AIRFLOW_HOME))

from scripts.fetch_company_financials import save_financials_to_s3, download_financials_from_s3
from scripts.get_finhub_company_profiles import save_company_profile_to_s3
from scripts.upload_financials_to_snowflake_stage import upload_financials_json_to_snowflake
from scripts.send_from_stage_to_financials_table import send_from_stage_to_financials_table


@dag(
    dag_id="company_info",
    description="retrives company profiles and information",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False
)
def company_information_pipeline(): 

    # Fetch company financials from API and Save in S3 Bucket
    fetch_and_save_financials = save_financials_to_s3()

    # Download Fincials from S3 and Save in a Snowflake STage
    downloaded_financials = download_financials_from_s3()
    upload_financials_to_snowflake = upload_financials_json_to_snowflake(downloaded_financials)

    # Copy from snowflake Stage to a snowflake table for financials 
    send_to_financials_table = send_from_stage_to_financials_table()

    # DEPENDANCY GRAPH
    fetch_and_save_financials >> downloaded_financials 
    upload_financials_to_snowflake >> send_to_financials_table



company_information_pipeline()
from pathlib import Path 
import sys 
from airflow.sdk import dag, task 
from datetime import datetime, timedelta

# HOME Path 
AIRFLOW_HOME = Path("/opt/airflow") 
if str(AIRFLOW_HOME) not in sys.path:
    sys.path.insert(0, str(AIRFLOW_HOME))

from scripts.fetch_company_financials import save_financials_to_s3
from scripts.get_finhub_company_profiles import save_company_profile_to_s3


@dag(
    dag_id="company_info",
    description="retrives company profiles and information",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False
)
def company_information_pipeline():
    @task 
    def company_financials():
        save_financials_to_s3()

    @task 
    def company_profiles():
        save_company_profile_to_s3()

    @task 
    def download_financials_from_s3():
        pass 

    @task 
    def upload_financials_to_snowflake_staging():
        pass 

    @task 
    def download_profiles_from_s3():
        pass 

    @task 
    def upload_profiles_to_snowflake_staging():
        pass 

    task_financials = company_financials()
    task_company_profiles = company_profiles() 
    task_download_financials = download_financials_from_s3()
    task_upload_financials = upload_financials_to_snowflake_staging()
    task_download_profiles = download_profiles_from_s3()
    task_upload_profiles = upload_profiles_to_snowflake_staging()

    task_financials >> task_company_profiles >> task_download_financials >> task_upload_financials >> task_download_profiles >> task_upload_profiles

company_information_pipeline()
from pathlib import Path 
import sys 
from airflow.sdk import dag 
from datetime import datetime 

# HOME Path 
AIRFLOW_HOME = Path("/opt/airflow") 
if str(AIRFLOW_HOME) not in sys.path:
    sys.path.insert(0, str(AIRFLOW_HOME))

from scripts.get_finhub_company_profiles import save_company_profile_to_s3, download_profiles_from_s3


@dag(
    dag_id="company_profiles",
    description="Retrieves company profiles every day",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False
)
def company_profiles_pipeline():

    # Fetch company profiles from API and save in s3 bucket 
    profiles_to_s3 = save_company_profile_to_s3() 

    # Download and Process profiles form S3 bucket 
    downloaded_profiles = download_profiles_from_s3()




    # GRAPH 
    profiles_to_s3 >> downloaded_profiles

company_profiles_pipeline()
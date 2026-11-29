import json
import os 
from typing import Any
import finnhub
import sys 
from pathlib import Path 
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common_settings as settings
from datetime import datetime
import time 
from airflow.sdk import task 
from typing import Any


# Setup S3 Client 
s3_client = settings.AWS_S3_COMMON_CLIENT
bucket_name = os.getenv("S3_PROFILES_BUCKET_NAME")

# Set up Finnhub Client
finnhub_client = finnhub.Client(api_key=settings.API_KEY)


# Fetch Company Profile Data from Finnhub API 
def fetch_company_profile(symbol: str) -> dict[str, Any] | None:
    """Fetch company profile data from Finnhub API for a given stock symbol."""
    try:
        response = finnhub_client.company_profile2(symbol=symbol)
    except Exception as e:
        print(f"Error fetching data for symbol {symbol}: {e}")
        return None
    else:
        if response:
            return response
        else:
            print(f"No data found for symbol: {symbol}")
            return None

def save_company_profile_to_s3() -> None: 
    """Saves the company profiles to an S3 Bucket"""
    for symbol in settings.SYMBOLS:
        company_profile = fetch_company_profile(symbol=symbol) 

        if company_profile:
            timestamp = datetime.now().isoformat()
            company_profile["timestamp"] = timestamp 

            s3_file_key = f"new/{symbol}-profiles-{timestamp}.json" 

            try:
                s3_client.put_object(
                    Bucket=bucket_name,
                    Key=s3_file_key,
                    Body=json.dumps(company_profile),
                    ContentType='application/json',
                )
                print(f"Success: {symbol} profile put into S3 Bucket. Buckent = {bucket_name}")

            except Exception as e:
                print(f"Error Uploading {symbol} profile to S3: Error = {e}")

        time.sleep(1)


@task 
def download_profiles_from_s3() -> list[dict[str, Any]] | None:
    """Downloads the latest company profiles from a s3 bucket""" 
  
    COMPANY_PROFILES: list[dict[str, Any]] = list()

    try:

        # Get a list of all the objects in the bucket 
        objects = s3_client.list_objects_v2(Prefix="new/", Bucket=bucket_name).get("Contents", {}) 

        # For each object get the JSON profiles for each company 
        # Once exracted, archieve and delete the file 
        for object in objects:
            object_key = object.get("Key") 
            response = s3_client.get_object(Bucket=bucket_name, Key=object_key) 
            company_profile = response.get("Body").read() 

            company_profile = json.loads(company_profile.decode("utf-8")) 

            COMPANY_PROFILES.append(company_profile)
            print(f"Profile downloaded. Data = {company_profile}") 

            # Archieve the Record
            archive_key = f"archive/{Path(object_key).name}" 
            original_key = f"new/{Path(object_key).name}" 
            s3_client.copy_object(
                Bucket=bucket_name,
                CopySource={
                    "Bucket": bucket_name, 
                    "Key": original_key
                },
                Key=archive_key
            )
            print(f"Object {original_key} has been archieved at {archive_key}") 

            # s3_client.delete_object(Bucket=bucket_name, Key=original_key) 
            print(f"Object {original_key} has been deleted")

        return COMPANY_PROFILES
        
    except Exception as e:
        print(f"Error while accessing S3 bucket - {bucket_name}. Error Code = {e}")
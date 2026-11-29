import os 
from typing import Any
from pathlib import Path
from datetime import datetime
import time
import json
import finnhub
import sys 

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import common_settings as settings

# Set up Finnhub Client
finnhub_client = finnhub.Client(api_key=settings.API_KEY)

# Setup S3 Client 
s3_client = settings.AWS_S3_COMMON_CLIENT
bucket_name = settings.S3_FINANCIALS_BUCKET_NAME


# Fetch Company financials from finhup API
def fetch_company_financials(symbol: str) -> dict[str, Any] | None:
    """Fetch company financials from Finnhub API for a given stock symbol."""    
    try:
        response = finnhub_client.company_basic_financials(symbol=symbol, metric='all')
    except Exception as e:
        print(f"Error fetching data for symbol {symbol}: {e}")
        return None
    else:
        if response:
            return response.get("metric", {})
        else:
            print(f"No data found for symbol: {symbol}")
            return None


def save_financials_to_s3() -> None:
    """Save the fetched financials to a JSON file."""
    for symbol in settings.SYMBOLS:
        company_financials = fetch_company_financials(symbol)

        if company_financials:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            company_financials["timestamp"] = timestamp

            s3_file_key = f"new/{symbol}-financials-{timestamp}.json"

            try:
                s3_client.put_object(
                    Bucket=bucket_name,
                    Key=s3_file_key,
                    Body=json.dumps(company_financials),
                    ContentType="application/json"
                )
                print(f"Success: {symbol} financials put into S3 Bucket. Buckent = {bucket_name}")
            except Exception as e:
                print(f"Error Uploading {symbol} financials to S3: Error = {e}")
        
        time.sleep(1)


def download_financials_from_s3() -> list | None:
    """Downloads JSON Data from S3 Buckets"""
    COMPANY_FINANCIALS = []

    try:
        # Get the objects
        objects = s3_client.list_objects_v2(Prefix="new/", Bucket=bucket_name).get("Contents", {})

        # For each object, get the JSON data / Company financials and Append in the List
        # Once extracted, archive the record
        for object in objects:
            object_key = object.get("Key")
            response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
            company_data = response.get("Body").read()

            COMPANY_FINANCIALS.append(company_data)

            archive_key = f"archive/{Path(object_key).name}"
            original_key = f"new/{Path(object_key).name}" 

            # Move to archive folder 
            s3_client.copy_object(
                Bucket=bucket_name,
                CopySource={
                    "Bucket": bucket_name,
                    "Key": original_key
                },
                Key=archive_key
            )
            print(f"Oject {original_key} has been archived at {archive_key}")

            # The Delete Original 
            s3_client.delete_object(Bucket=bucket_name, Key=original_key)
            print(f"Object {original_key} has been deleted")

    except Exception as e:
        print(f"Error while reading from Bucket {e}")
    
    return COMPANY_FINANCIALS



def upload_financials_json_to_snowflake(company_financials: list[dict[str, Any]] | None = None) -> None:
    """Uploads company financials to snowflake staging table"""
    if company_financials:
        

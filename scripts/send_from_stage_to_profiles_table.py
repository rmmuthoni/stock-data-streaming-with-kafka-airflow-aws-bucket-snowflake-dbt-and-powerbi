import sys 
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from airflow.sdk import task, get_current_context
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator
from typing import Any 


@task 
def send_from_stage_to_profiles_table() -> Any:
    """Copies Company profile data from stage to the profiles table""" 

    # Get Task Context 
    context = get_current_context() 

    # Define SQL Query 
    sql_string = """
        COPY INTO PROD_STOCK_MARKET.STAGING.RAW_COMPANY_PROFILES(src, file_name)
            FROM (
                SELECT $1, METADATA$FILENAME 
                FROM @PROD_STOCK_MARKET.STAGING.STG_RAW_COMPANY_PROFILES
            )
        FILE_FORMAT = (FORMAT_NAME = 'PROD_STOCK_MARKET.STAGING.JSON_FORMAT')
        ON_ERROR = 'CONTINUE';

        REMOVE @PROD_STOCK_MARKET.STAGING.STG_RAW_COMPANY_PROFILES;
    """

    operation = SQLExecuteQueryOperator(
        task_id="copy_profiles_from_stage_to_table",
        conn_id="snowflake_default",
        sql=sql_string
    )

    return operation.execute(context=context)
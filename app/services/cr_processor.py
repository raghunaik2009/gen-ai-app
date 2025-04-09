from services.openai_service import AzureOpenClient
import pandas as pd
from config.settings import Settings
from config.constants import StatusCodes
from services.database_service import DatabaseService
from utils.log_config import logger
from utils.custom_exceptions import BackendException
from datetime import datetime
import json

class CRProcessor:
    def __init__(self) -> None:
        self.openai_client = AzureOpenClient()
        self.database_service = DatabaseService()

    def enrich_cr_db_record(self, file_id, llm_response, cr_input_data):
        cr_map_data = {
                        "file_id": file_id,
                        "cr_number": cr_input_data["Number"],
                        "start_date": cr_input_data["Planned Start"],
                        "end_date": cr_input_data["Planned End"],
                        "classification": cr_input_data["Classification"],
                        "change_owner": cr_input_data["Change Owner"],
                        "assignment_group":cr_input_data["Assignment group"],
                        "cr_category": cr_input_data["Category"],
                        "group_approval": cr_input_data["Group Approval State"],
                        "cab_category": "Local" if ".IT" in cr_input_data["Change Management / CAB unit"] else "Global",
                    }
        return {**cr_map_data, **llm_response}

    def bg_initiate_cr_processing(self, df_cr: pd.DataFrame, file_id: str, file1_name: str, file2_name: str, cr_count: int):
        try:
            cr_lists = json.dumps(df_cr["Number"].to_list())
            self.database_service.query_insert_filerecord(record_insert={"file_id":file_id, "file1_name": file1_name, "file2_name": file2_name, "cr_count":cr_count, "cr_lists":cr_lists})
            for index, row in df_cr.iterrows():
                cr_data = row.to_dict()
                cr_llm_response = self.openai_client.generate_report_for_cr(cr_data)
                enriched_cr_record = self.enrich_cr_db_record(file_id, cr_llm_response, cr_data)
                self.database_service.query_insert_record(enriched_cr_record)
            self.database_service.query_update_filerecord(file_id=file_id,record_update={"upload_status": StatusCodes.CR_STATUS_COMPLETED})
        except Exception as e:
            #TODO: Need to check any exception should be raised
            self.database_service.query_update_filerecord(file_id=file_id,record_update={"upload_status": StatusCodes.CR_STATUS_ERROR, "error_message": f"An error occured: {e}"})
            logger.error(f"Exception: {str(e)}")
            raise BackendException(str(e))

if __name__=="__main__":
    from dotenv import load_dotenv
    load_dotenv()
    cr_processor = CRProcessor()
    df = pd.read_excel(r"C:\Users\883235\vscodeworkspace\cr_assistance_backend\tests\data\query_snow_test.xlsx")
    cr_processor.bg_initiate_cr_processing(df, "12345")
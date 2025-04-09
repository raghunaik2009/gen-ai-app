#from pydantic_settings import BaseSettings

class Settings:

    # Messages
    FILE_UPLOAD_SUCCESS: str = "File upload successful. Processing has started."
    FILE_UPLOAD_INVALID_FORMAT: str="Upload failed: Unsupported file format. Please upload a valid excel file"
    FILE_UPLOAD_ERROR: str = "An error occured while uploading the file"

    CR_PROCESSING_ERROR: str = "An error occured while processing the file"

    #Input Excel columns
    EXCEL_INPUT_REQUIRED_COLUMNS = ["Number","Change Management / CAB unit","Category","Planned Start","Planned End","Classification","Change Owner"
,"Assignment group","Short description","Pre Implementation Tests","Justification","Risk Statement","Backout plan", "Affected OEs","Impact Statement",
"Downtime Start","Downtime End","CAB Date"]
    
    edited_fields_highlight = ["description", "probability_of_error", "application_impact_eval", "change_mandatory_eval", "testing_strategy",
                               "risk_of_implementation", "risk_of_not_implementation", "possible_rollback", "affected_oes", "other_info", "internal_notes", "notes"]

    #Output Excel Columns
    EXCEL_OUTPUT_REQUIRED_COLUMNS = []

    #Prompt Types
    DESCRIPTION = "description"
    PROBABILITY_ERROR = "probability_of_error"
    APPLICATION_IMPACT = "application_impact_eval"
    CHANGE_MANDETORY = "change_mandatory_eval"
    TEST_STRATEGY = "testing_strategy"
    RISK_IMPLEMENTATION = "risk_of_implementation"
    RISK_NOT_IMPLEMENTATION = "risk_of_not_implementation"
    POSSIBLE_ROLLBACK = "possible_rollback"
    AFFECTED_OE = "affected_oes"
    OTHER_INFO = "other_info"
    PROPOSED_CATEGORY = "proposed_cr_category"
    
    # LLM config Params
    MODEL_NAME = "gpt-4o-mini"
    TEMPRATURE = 0.0

    #Blob Storage Configs
    BLOB_STORAGE_CONNECTION_STRING = "DefaultEndpointsProtocol=https;AccountName=azitcabassistantstorage;AccountKey=WYHFyIkxh8VyzYjph4tvMHGaxJmkoKkvFdm2KTwBDhzfVfSDPI6X4PBzxoSNpxISCCTSRueo9mnB+ASt3lDeyA==;EndpointSuffix=core.windows.net"
    BLOB_STORAGE_ACCOUNT = "azitcabassistantstorage"
    BLOB_CONTAINER_CAB = "cabreports"
    BLOB_CONTAINER_MOM = "cabmom"
    BLOB_CONTAINER_FURURE_CAB = "futurecab"
    BLOB_CONTAINER_SAMPLE_INPUT = "sampleinput"
    SAMPLE_INPUT_BLOB = "sample_input.xlsx"
    BLOB_STORAGE_ACCOUNT_KEY = "WYHFyIkxh8VyzYjph4tvMHGaxJmkoKkvFdm2KTwBDhzfVfSDPI6X4PBzxoSNpxISCCTSRueo9mnB+ASt3lDeyA=="
    
    
    
    # Database URL 
    #DATABASE_URL = "sqlite:///tests/data/db/change_request_assistant.db"
    DATABASE_URL = "mssql+pyodbc://CloudSAf162b792:Raghu%401988@az-it-sql-server.database.windows.net/az-it-gen-ai-sql-db?driver=ODBC+Driver+18+for+SQL+Server"
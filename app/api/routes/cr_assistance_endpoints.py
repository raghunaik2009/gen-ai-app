from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status, BackgroundTasks, Query, Depends
from fastapi.responses import JSONResponse
from api.schemas.cr_assitance_schemas import FileUploadResponse, CancelReason, AttendeeDetails, CRStatusResponse, PaginatedResultsResponse, UploadedFileStatus, CurrentCABUploadedFiles
from uuid import uuid4
from typing import List
from config.settings import Settings
from config.constants import StatusCodes
from utils.excel_utils import ExcelParser, ExceWriter
from utils.custom_exceptions import BackendException, DatabaseException, NotFoundException
from services.response_wrapper import ResponseWrapper, get_wrapper
from services.cr_processor import CRProcessor
from utils.log_config import logger

# Router for CR assistance
router = APIRouter()

#POST method for File upload
@router.post("/file/upload", response_model=FileUploadResponse)
async def upload_excel_file(background_tasks: BackgroundTasks, file1: UploadFile, file2: UploadFile, file1_name: str = Form(...), file2_name: str = Form(...), user_id: str= Form(...)): 
    if file1.content_type not in ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet","application/vnd.ms-excel"] or file2.content_type not in ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet","application/vnd.ms-excel"] :
            raise HTTPException(status_code=StatusCodes.UNSUPPORTED_FILE, detail="Error: Unsupported file format. Please upload a valid excel file")
    try:
        file_id = str(uuid4())
        file1_content = await file1.read()
        file2_content = await file2.read()
        parser = ExcelParser(Settings.EXCEL_INPUT_REQUIRED_COLUMNS)
        validation_result = parser.validate_input_excel(file1_content, file2_content)
        cr_processor = CRProcessor()
        background_tasks.add_task(cr_processor.bg_initiate_cr_processing, validation_result["df_cr"], file_id, file1_name, file2_name, validation_result["cr_count"])
        return FileUploadResponse(file_id=file_id,status=StatusCodes.STATUS_READY, message=Settings.FILE_UPLOAD_SUCCESS)
    except BackendException as e:
        raise HTTPException(status_code=StatusCodes.EXPECTATION_FAILED, detail=str(e))
    except DatabaseException as e:
        raise HTTPException(status_code=StatusCodes.SERVER_ERROR, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=StatusCodes.SERVER_ERROR, detail=str(e))

# GET method for CR File status
@router.get("/file/status/{file_id}", response_model=UploadedFileStatus) #Done
async def get_file_status(file_id, wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        file_uploaded_status = wrapper.get_uploaded_file_status(file_id)
        return file_uploaded_status
    except Exception as e:
        raise HTTPException(status_code=StatusCodes.SERVER_ERROR, detail=str(e))

# GET method for all Uploaded File status
@router.get("/file/get-all-uploaded-files", response_model=CurrentCABUploadedFiles) #Done
async def get_all_uploaded_files(page: int=Query(1, ge=1), size: int=Query(10,ge=1), wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        uploaded_files = wrapper.get_current_cab_uploaded_files(page, size)
        return uploaded_files
    except Exception as e:
        raise HTTPException(status_code=StatusCodes.SERVER_ERROR, detail=str(e))
    
# GET method for CR processing status
@router.get("/cr/process-status/{file_id}", response_model=CRStatusResponse)
async def get_cr_processing_status(file_id, wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        cr_process_status = wrapper.get_cr_processing_status(file_id)
        return cr_process_status
    except Exception as e:
        raise HTTPException(status_code=StatusCodes.SERVER_ERROR, detail=str(e))

# GET method for paginated results
@router.get("/cr/processed-records/{file_id}", response_model=PaginatedResultsResponse)
async def get_cr_processed_records(file_id: str, page: int=Query(1, ge=1), size: int=Query(10,ge=1), wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        paginated_response = wrapper.get_uploaded_file_processed_records(file_id, page, size)
        return paginated_response
    except Exception as e:
        raise HTTPException(status_code=StatusCodes.SERVER_ERROR, detail=str(e)) 

#PUT method for updating CR
@router.put("/cr/update/{cr_number}")
async def update_cr(cr_number: str, cr_content: dict, wrapper: ResponseWrapper=Depends(get_wrapper)):#Done
    try:
        update_response = wrapper.update_cr_record_details(cr_number, cr_content)
        return update_response
    except Exception as e:
        return HTTPException(status_code=StatusCodes.SERVER_ERROR, detail=str(e))

#PUT method for deleting CR
@router.put("/cr/cancel/{cr_number}")
async def cancel_cr(cr_number: str, cancel_reason:CancelReason, wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
       delete_response = wrapper.delete_cr_record_details(cr_number, cancel_reason.reason)
       return delete_response
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to delete CR {str(e)}")

#Post method for adding Attendees
@router.post("/cab/attendees/add-meeting-attendees")
async def add_meeting_attendees(attendee_details: AttendeeDetails, wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
       update_response = wrapper.add_cab_meeting_attendees(attendee_details)
       return update_response
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to Update Attendee details {str(e)}")

#Post method for adding Attendees
@router.post("/cab/attendees/remove-meeting-attendees")
async def remove_meeting_attendees(attendee_details: AttendeeDetails, wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
       delete_response = wrapper.remove_cab_meeting_attendees(attendee_details)
       return delete_response
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to delete CR {str(e)}")

#Post method for get all attendees list
@router.get("/cab/attendees/get-all-attendees")
async def get_all_meeting_attendees(cab_meeting: str, wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
       meeting_attendees = wrapper.get_all_meeting_attendees(cab_meeting)
       return meeting_attendees
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to get Meeting Attendees {str(e)}")
    
# GET Method for searching current CAB Report
@router.get("/cab/search/current-cab-report")
async def get_current_cab_report(page: int=Query(1, ge=1), size: int=Query(10,ge=1), wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        current_cab_report = wrapper.get_paginated_current_cab_report(page, size)
        return current_cab_report
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed fetch Current CAB report: {str(e)}")

# GET Method for searching current CAB Report
@router.get("/cab/search/future-cab-report")
async def get_future_cab_report(page: int=Query(1, ge=1), size: int=Query(10,ge=1), wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        future_cab_report = wrapper.get_paginated_future_cab_report(page, size)
        return future_cab_report
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed fetch Future CAB report: {str(e)}")

# GET Method for searching current CAB Report
@router.get("/cab/search/previous-reports-date")
async def get_previous_cab_reports_date(start_date: str, end_date: str, page: int=Query(1, ge=1), size: int=Query(10,ge=1), wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        previous_cab_records = wrapper.search_previous_reports_based_date(page, size, start_date, end_date)
        return previous_cab_records
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to download file {str(e)}")

# GET Method for searching current CAB Report
@router.get("/cab/search/previous-reports-cr")
async def get_previous_cab_report_cr(cr_number: str, wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        previous_cab_record = wrapper.search_previous_report_based_cr(cr_number)
        return previous_cab_record
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to find previous record {str(e)}")
    
# GET Method for downloading current CAB Report
@router.get("/cab/download/current-cab-report")
async def download_current_cab_report(wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        cab_report = wrapper.create_download_current_cab_report()
        return cab_report
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to download file {str(e)}")

# GET Method for downloading future CAB Report
@router.get("/cab/download/future-cab-report")
async def download_future_cab_report(wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        cab_report_response = wrapper.create_download_future_cab_report()
        return cab_report_response
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to download file {str(e)}")

# GET Method for downloading meeting minutes
@router.get("/cab/download/cab-meeting-minutes")
async def download_cab_meeting_minutes(wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        mom_report = wrapper.create_download_meeting_minutes()
        return mom_report
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to download file {str(e)}")

# GET Method for downloading sample input file
@router.get("/file/download/sample-input")
async def download_sample_cr_file(wrapper: ResponseWrapper=Depends(get_wrapper)):
    try:
        sample_file = wrapper.download_sample_file()
        return sample_file
    except Exception as e:
        return HTTPException(status_code=500, detail=f"Failed to download file {str(e)}")
 


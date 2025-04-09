from typing import Dict
from api.schemas.cr_assitance_schemas import CRStatusResponse, PrevCABReportsResponse, CurrentCABUploadedFiles, CABReportExcelData, CABMeetingAttendee, MeetingAttendeesResponse, AttendeeDetails, AttendeesUpdateResponse, CABDownloadResponse, SampleFileResponse, PrevCABMoMReports, CABReportResponse, UploadedFileStatus, ChangeRequestUIData, PaginatedResultsResponse, CRUpdateStatusResponse
from services.database_service import DatabaseService
from config.settings import Settings
from utils.log_config import logger
from utils import helper
from utils.custom_exceptions import DatabaseException, NotFoundException, BackendException
from utils.excel_utils import ExceWriter
from datetime import datetime
import json

class ResponseWrapper:
    def __init__(self) -> None:
        self.database_service = DatabaseService()
    
    def update_file_processing_status(self, file_id: str, update_record):
        try:
            file_status = self.database_service.query_update_filerecord(file_id, update_record)
        except Exception as e:
            raise DatabaseException(str(e))

    def get_uploaded_file_status(self, file_id: str)->UploadedFileStatus:
        try:
            file_status = self.database_service.query_search_filerecord(file_id)
            return UploadedFileStatus(file_id=file_status.file_id, upload_status=file_status.upload_status, error_message=file_status.error_message, cr_count=file_status.cr_count, created_at=file_status.created_at,file_name=file_status.file_name)
        except Exception as e:
            raise DatabaseException(str(e))

    def get_current_cab_uploaded_files(self, page, size)->CurrentCABUploadedFiles:
        try:
            current_cab_uploaded_files, total_records = self.database_service.query_list_current_cab_uploaded_files(page, size)
            uploaded_file_ui_data = [helper.map_to_pydantic(record, UploadedFileStatus) for record in current_cab_uploaded_files] 
            return CurrentCABUploadedFiles(page=page, size=len(uploaded_file_ui_data), total_records=total_records, data=uploaded_file_ui_data)
        except Exception as e:
            raise BackendException(str(e))

    def get_paginated_current_cab_report(self, page, page_size):
        '''Current cab report fetching from DB'''
        try:
            cr_records, total_records = self.database_service.query_current_cab_report(page, page_size)
            cr_ui_data = [helper.map_to_pydantic(record, ChangeRequestUIData) for record in cr_records] 
            return CABReportResponse(page=page, size=len(cr_ui_data), total_cr_count=total_records, data=cr_ui_data)
        except Exception as e:
            raise BackendException(str(e))
        
    def get_paginated_future_cab_report(self, page, page_size):
        try:
            cr_records, total_records = self.database_service.query_future_cab_report(page, page_size)
            cr_ui_data = [helper.map_to_pydantic(record, ChangeRequestUIData) for record in cr_records] 
            return CABReportResponse(page=page, size=len(cr_ui_data), total_cr_count=total_records, data=cr_ui_data)
        except Exception as e:
            raise BackendException(str(e))
        
    def get_cr_processing_status(self, file_id: str) -> CRStatusResponse:
        try:
            #file_status = self.get_uploaded_file_status(file_id)
            upload_file_details = self.database_service.query_search_filerecord(file_id)
            total_cr_counts, processed_cr_count = self.database_service.query_cr_processed_counts(file_id, json.loads(upload_file_details.cr_lists))
            return CRStatusResponse(file_id=file_id, status=upload_file_details.upload_status, error_message=upload_file_details.error_message,total_cr_count=total_cr_counts, processed_cr_count=processed_cr_count)
        except Exception as e:
            raise DatabaseException(str(e))
        
    def get_uploaded_file_processed_records(self, file_id, page, page_size):
        try:
            #TODO: Get CRs which is part of current CAB and not being part of Upload file
            upload_file_details = self.database_service.query_search_filerecord(file_id)
            uploadfile_cr_list = json.loads(upload_file_details.cr_lists)
            total_cr_counts, processed_cr_count = self.database_service.query_cr_processed_counts(file_id, uploadfile_cr_list)
            processed_records = self.database_service.query_paginated_cr_records(file_id, page, page_size, uploadfile_cr_list)
            processed_crs_ui_data = [helper.map_to_pydantic(record, ChangeRequestUIData) for record in processed_records] 
            for cr in processed_crs_ui_data:
                cr.not_in_uploadfile = True if cr.cr_number not in uploadfile_cr_list else False
            return PaginatedResultsResponse(file_id=file_id, page=page, size=len(processed_crs_ui_data),
                processed_count=processed_cr_count, data=processed_crs_ui_data)
        except Exception as e:
            logger.error(f"{str(e)}")
            raise DatabaseException(str(e))
    
    def update_cr_record_details(self, cr_number, cr_record):
        try:
            update_status, message = self.database_service.query_update_record(cr_number, cr_record)
            return CRUpdateStatusResponse(status=update_status, message=message, cr_number=cr_number)
        except Exception as e:
            raise DatabaseException(str(e))
    
    def delete_cr_record_details(self, cr_number, reason):
        try:
            delete_status, message = self.database_service.query_delete_record(cr_number, reason)
            return CRUpdateStatusResponse(status=delete_status, message=message, cr_number=cr_number)
        except Exception as e:
            raise DatabaseException(str(e))
    
    def search_previous_reports_based_date(self, page, page_size, start_date_str, end_date_str):
        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            cab_records, total_records = self.database_service.query_previous_reports_based_date(page, page_size, start_date, end_date)
            previous_report_data = [helper.map_to_pydantic(record, PrevCABMoMReports) for record in cab_records]
            return PrevCABReportsResponse(page=page, size=len(previous_report_data),total_records= total_records, data=previous_report_data)
        except Exception as e:
            raise BackendException(str(e))
    
    def search_previous_report_based_cr(self, cr_number):
        try:
            previous_cab = self.database_service.query_previous_report_based_cr(cr_number)
            previous_report_data = [helper.map_to_pydantic(previous_cab, PrevCABMoMReports)]
            return PrevCABReportsResponse(page=1, size=1, total_records=1, data=previous_report_data)
        except Exception as e:
            raise BackendException(str(e))
        
    def create_download_current_cab_report(self):
        # TODO add current CAB URL
        try:
            current_cab_data, total_records = self.database_service.query_current_cab_report(all_records=True)
            cr_report_data = [helper.map_to_pydantic(record, CABReportExcelData) for record in current_cab_data] 
            report_generator = ExceWriter()
            cab_report_url = report_generator.cab_report_generator_excel(cr_report_data)
            status, updated_time = self.database_service.query_update_cab_mom_report({"cab_report":cab_report_url})
            return CABDownloadResponse(created_at=updated_time.strftime("%Y-%m-%dT%H:%M:%S"), download_url=cab_report_url)
        except Exception as e:
            raise BackendException(str(e))
        
    def create_download_meeting_minutes(self):
        #TODO: Get MOM report
        #TODO: Async implementation
        try:
            attendees_app = self.database_service.query_get_all_attendees("Application")
            attendees_infra = self.database_service.query_get_all_attendees("Infrastructure")
            cr_approved_app = self.database_service.get_current_cab_cr_list("Application", "Approved")
            cr_rejected_app = self.database_service.get_current_cab_cr_list("Application", "Rejected")
            cr_approved_infra = self.database_service.get_current_cab_cr_list("Infrastructure", "Approved")
            cr_rejected_infra = self.database_service.get_current_cab_cr_list("Infrastructure", "Rejected")
            report_generator = ExceWriter()
            cab_mom_report_url = report_generator.create_mom_excel_report(attendees_app, attendees_infra, cr_approved_app, cr_approved_infra, cr_rejected_app, cr_rejected_infra)
            update_status, updated_time = self.database_service.query_update_cab_mom_report({"cab_meeting_minute":cab_mom_report_url})
            return CABDownloadResponse(created_at=updated_time.strftime("%Y-%m-%dT%H:%M:%S"), download_url=cab_mom_report_url)
        except Exception as e:
            raise BackendException(str(e))
        
    def create_download_future_cab_report(self):
        try:
            future_cab_data = self.database_service.query_future_cab_report(all_records=True)
            cr_report_data = [helper.map_to_pydantic(record, CABReportExcelData) for record in future_cab_data] 
            excel_writer = ExceWriter()
            future_cab_report = excel_writer.future_cab_report_generator(cr_report_data)
            return CABDownloadResponse(created_at=datetime.now().strftime("%Y-%m-%dT%H:%M:%S"), download_url=future_cab_report)
        except Exception as e:
            raise BackendException(str(e))
    
    def add_cab_meeting_attendees(self, attendee_details: AttendeeDetails):
        try:
            update_status = self.database_service.query_insert_meeting_attendees(attendee_details)
            return AttendeesUpdateResponse(status=update_status, message=f"{attendee_details.attendee_name} added successfully")
        except Exception as e:
            raise BackendException(str(e))
    
    def remove_cab_meeting_attendees(self, attendee_details: AttendeeDetails):
        try:
            delete_status, message = self.database_service.query_delete_meeting_attendees(attendee_details)
            return AttendeesUpdateResponse(status=delete_status, message=message)
        except Exception as e:
            raise BackendException(str(e))
    
    def get_all_meeting_attendees(self, cab_meeting):
        try:
            attendees_list = self.database_service.query_get_all_attendees(cab_meeting)
            cab_meeting_attendees = [CABMeetingAttendee(attendee_name=attendee[0], attendee_department=attendee[1]) for attendee in attendees_list]
            return MeetingAttendeesResponse(attendees_list=cab_meeting_attendees)
        except Exception as e:
            raise BackendException(str(e))
    
    def download_sample_file(self):
        try:
            excel_writer = ExceWriter()
            sample_file = excel_writer.download_sample_excel_file()
            return SampleFileResponse(download_url=sample_file)
        except Exception as e:
            raise BackendException(str(e))
        
def get_wrapper():
    return ResponseWrapper()
        




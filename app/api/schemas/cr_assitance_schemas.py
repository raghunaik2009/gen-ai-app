from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class FileUploadResponse(BaseModel):
    file_id: Optional[str] = None
    status: str
    message: str

class CRStatusResponse(BaseModel):
    file_id: str
    status: str
    error_message: Optional[str] = None
    total_cr_count: int
    processed_cr_count: Optional[int] = 0

class CRUpdateStatusResponse(BaseModel):
    status: str
    message: str
    cr_number: str

class AttendeesUpdateResponse(BaseModel):
    status: str
    message: str

class PrevCABMoMReports(BaseModel):
    generated_at: datetime
    updated_at: datetime
    cab_report: Optional[str] = None
    cab_meeting_minute: Optional[str] = None
    cab_week_start_date: datetime
    cab_week_end_date: datetime

class CABReportExcelData(BaseModel):
    cr_number: str
    start_date: datetime
    end_date: datetime
    classification: str
    change_owner: str
    assignment_group: str
    description: str
    probability_of_error: str
    application_impact_eval: str
    change_mandatory_eval: str
    testing_strategy: str
    risk_of_implementation: str
    risk_of_not_implementation: str
    possible_rollback: str
    affected_oes: str
    other_info: str
    
class ChangeRequestUIData(BaseModel):
    cr_number: str
    start_date: datetime
    end_date: datetime
    #cab_week_start_date: Optional[datetime] = None
    #cab_week_end_date: Optional[datetime] = None
    classification: str
    change_owner: str
    not_in_uploadfile: Optional[bool]=None
    assignment_group: str
    description: str
    #updated_at: datetime
    #included_in_report: bool
    #action_taken: bool
    probability_of_error: str
    application_impact_eval: str
    change_mandatory_eval: str
    testing_strategy: str
    risk_of_implementation: str
    risk_of_not_implementation: str
    possible_rollback: str
    affected_oes: str
    other_info: str
    #is_in_current_cab: str
    edited_fields: str
    cab_action: str
    group_approval: str
    cab_category: str
    cr_category: str
    proposed_cr_category: str
    internal_notes: str
    notes: str

class AttendeeDetails(BaseModel):
    attendee_name : str
    attendee_department : str
    cab_meeting : str

class CancelReason(BaseModel):
    reason: str

class CABMeetingAttendee(BaseModel):
    attendee_name : str
    attendee_department : str

class MeetingAttendeesResponse(BaseModel):
    attendees_list : List[CABMeetingAttendee]

class UploadedFileStatus(BaseModel):
    file_id: str 
    file1_name: str
    file2_name: str
    upload_status: str
    error_message: Optional[str] = None
    cr_count: int
    created_at: datetime

class PaginatedResultsResponse(BaseModel):
    file_id: str
    page: int
    size: int
    processed_count: int
    data: List[ChangeRequestUIData]

class CurrentCABUploadedFiles(BaseModel):
    page: int
    size: int
    total_records: Optional[int] = None
    data: List[UploadedFileStatus]

class CABReportResponse(BaseModel):
    page: int
    size: int
    total_cr_count: Optional[int] = None
    data: List[ChangeRequestUIData]

class PrevCABReportsResponse(BaseModel):
    page: int
    size: int
    total_records: int
    data: List[PrevCABMoMReports]

class SampleFileResponse(BaseModel):
    download_url: str

class CABDownloadResponse(BaseModel):
    created_at: str
    download_url: str
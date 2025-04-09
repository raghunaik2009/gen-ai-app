from sqlalchemy import Column, String, Integer, func, Date, Text, DateTime, Boolean, Enum, JSON, INT, CheckConstraint
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class ChangeRequestSchema(Base):
    __tablename__ = "change_request_data"
    file_id = Column(String(256), nullable=False)
    cr_number = Column(String(25), primary_key=True, unique=True, index=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    classification = Column(String(25), nullable=False) # Major, Minor categories
    change_owner = Column(String,nullable=False)
    assignment_group = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    probability_of_error = Column(Text, nullable=False)
    application_impact_eval = Column(Text, nullable=False)
    change_mandatory_eval = Column(Text, nullable=False)
    testing_strategy = Column(Text, nullable=False)
    risk_of_implementation = Column(Text, nullable=False)
    risk_of_not_implementation = Column(Text, nullable=False)
    possible_rollback = Column(Text, nullable=False)
    affected_oes = Column(Text, nullable=False)
    other_info = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now())
    is_active = Column(Boolean, nullable=False, default=True)
    included_in_report = Column(Boolean, nullable=False, default=False)
    #is_in_current_cab = Column(Enum("Yes", "No"), nullable=False, default="Yes")
    #is_in_future_cab = Column(Enum("Yes","No"), nullable=False, default="No")
    edited_fields = Column(String, nullable=False, default="[]")
    action_taken = Column(Boolean, nullable=False, default=False)
    cab_action = Column(Enum("Pending","Approved","Rejected"), nullable=False, default="Pending")
    group_approval = Column(Enum("Approved", "Not Yet Requested", "Requested"), nullable=False)
    cab_category = Column(Enum("Local","Global"), nullable=False)
    cr_category = Column(Enum("Application", "Infrastructure"), nullable=False)
    proposed_cr_category = Column(Enum("Application", "Infrastructure"), nullable=False)
    internal_notes = Column(Text, nullable=False, default="")
    notes = Column(Text, nullable=False, default="")
    deleted = Column(Boolean, nullable=True, default=False)
    deleted_at = Column(DateTime, nullable=True)
    deleted_reason = Column(Text, nullable=True, default="")
    is_sent = Column(Boolean, nullable=False, default=False)
    cab_week_start_date = Column(Date, nullable=True)
    cab_week_end_date = Column(Date, nullable=True)

    def __repr__(self) -> str:
        return f"ChangeRequestSchema(cr_number={self.cr_number}, file_id={self.file_id})"
    
    __table_args__ = (CheckConstraint("cr_category IN ('Application', 'Infrastructure')", name="check_cr_category"),)
    
class PreviousCABSchema(Base):
    __tablename__ = "previous_reports_data"
    id = Column(Integer, primary_key=True,unique=True, index=True, autoincrement=True)
    generated_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=True, default=func.now())
    cab_report = Column(Text, nullable=True)
    cab_meeting_minute = Column(Text, nullable=True)
    cab_week_start_date = Column(Date, nullable=False)
    cab_week_end_date = Column(Date, nullable=False)

class UploadedFileMetaDataSchema(Base):
    __tablename__ = "uploaded_file_meta_data"
    file_id = Column(String(256), primary_key=True, index=True, unique=True)
    file1_name = Column(String, nullable=False)
    file2_name = Column(String, nullable=False)
    upload_status = Column(Enum("InProgress", "Error", "Completed"), nullable=False, default="InProgress")
    cr_count = Column(INT, nullable=False)
    cr_lists = Column(String, nullable=False, default="[]")
    error_message = Column(Text, nullable=True, default="")
    created_at = Column(DateTime, nullable=False, default=func.now())

class MeetingAttendeesDataSchema(Base):
    __tablename__ = "meeting_attendees_data"
    id = Column(Integer, primary_key=True,unique=True, index=True, autoincrement=True)
    attendee_name = Column(String, nullable=False)
    attendee_department = Column(String, nullable=False)
    cab_meeting = Column(Enum("Application", "Infrastructure"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())


from sqlalchemy import create_engine, func, or_, and_, not_, delete
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timedelta
from config.settings import Settings
from config.constants import StatusCodes
from utils.log_config import logger
from utils.helper import get_future_tuesday, get_previous_wednesday
from utils.custom_exceptions import DatabaseException, NotFoundException
from dependencies.db_schema import Base, ChangeRequestSchema, UploadedFileMetaDataSchema, PreviousCABSchema, MeetingAttendeesDataSchema
from typing import List
import json

# Create the engine
engine = create_engine(Settings.DATABASE_URL, echo=True)

#Create the table onlyone
Base.metadata.create_all(bind=engine)

#session manager
SessionLocal = sessionmaker(autoflush=False, bind=engine)


class DatabaseService:
    def __init__(self) -> None:
        self.db = SessionLocal()

    def __del__(self):
        self.db.close()
    
    def query_default_value_setter(self, existing_record):
        try:
            setattr(existing_record, "deleted", False)
            setattr(existing_record, "deleted_at", None)
            setattr(existing_record, "deleted_reason", "")
            setattr(existing_record, "updated_at", func.now())
            setattr(existing_record, "is_active", True)
            setattr(existing_record, "included_in_report", False)
            #setattr(existing_record, "is_in_current_cab", "Yes")
            #setattr(existing_record, "is_in_future_cab", "No")
            setattr(existing_record, "action_taken", False)
            setattr(existing_record, "cab_action", "Pending")
            setattr(existing_record, "internal_notes", "")
            setattr(existing_record, "notes", "")
            setattr(existing_record, "is_sent", False)
            setattr(existing_record, "cab_week_start_date", None)
            setattr(existing_record, "cab_week_end_date", None)
        except Exception as e:
            self.db.rollback()
            logger.error(f"Setting default value: {e}")
            raise DatabaseException(str(e))

    # inserting the CR CAB report
    def query_insert_record(self, record_insert: dict):
        '''Query for inserting the CR record'''
        try:
            existing_record = self.db.query(ChangeRequestSchema).filter_by(cr_number = record_insert["cr_number"]).first()
            if existing_record:
                for key, value in record_insert.items():
                    if key != "edited_fields":
                        setattr(existing_record, key, value)
                self.query_default_value_setter(existing_record)
            else:
                new_record = ChangeRequestSchema(**record_insert)
                self.db.add(new_record)
            self.db.commit()
        except IntegrityError as e:
            self.db.rollback()
            logger.error(f"Insert change request: {record_insert["cr_number"]} Error: {e}")
        except Exception as e:
            self.db.rollback()
            logger.error(f"Insert change request: {e}")
            raise DatabaseException(str(e))

    def query_search_record(self, cr_number):
        try:
            cr = self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.cr_number == cr_number).first()
            return cr
        except Exception as e:
            logger.error(f"Searching for change request: {e}")
            raise DatabaseException(str(e))
    
    def query_update_record(self, cr_number: str, record_update: dict):
        try:
            cr_data = self.query_search_record(cr_number)
            existing_edited_fields = json.loads(cr_data.edited_fields)
            new_edited_fields = []
            for key, value in record_update.items():
                if key in ["start_date", "end_date"]:
                    value = datetime.strptime(value, "%Y-%m-%dT%H:%M:%S").date()
                setattr(cr_data, key, value)
                #if (key,value) == ("is_in_current_cab","No"):
                    #setattr(cr_data, "is_in_future_cab", "Yes") 
                if (key,value) in [("cab_action","Approved"),("cab_action","Rejected")]:
                    setattr(cr_data, "action_taken", True)  
                if key in Settings.edited_fields_highlight and key not in existing_edited_fields:
                    new_edited_fields.append(key)
            setattr(cr_data, "updated_at", func.now())
            if new_edited_fields:
                updated_fields = existing_edited_fields + new_edited_fields
                cr_data.edited_fields = json.dumps(updated_fields)
            self.db.commit()
            return StatusCodes.DB_OPS_SUCCESS, f"CR {cr_number} updated sucessfully"
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating change request: {e}")
            raise DatabaseException(str(e))
    
    def query_delete_record(self, cr_number, reason):
        try:
            cr_data = self.query_search_record(cr_number)
            setattr(cr_data, "deleted", True)
            setattr(cr_data, "deleted_at", func.now())
            setattr(cr_data, "deleted_reason", reason)
            #self.db.delete(cr_data)
            self.db.commit()
            return StatusCodes.DB_OPS_SUCCESS, f"CR {cr_number} Cancelled sucessfully"
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error Deleting change request: {e}")
            raise DatabaseException(str(e))
    
    def query_cr_processed_counts(self, file_id:str, upload_file_crs):
        try:
            cr_count = self.db.query(func.count()).filter(ChangeRequestSchema.file_id == file_id, ChangeRequestSchema.group_approval != "Not Yet Requested").scalar()
            current_cab_crs = self.get_current_cab_crs_for_processed_counts(upload_file_crs)
            #Exclude the CR not in uploaded files
            crs_not_uploadedfile = [cr for cr in current_cab_crs if cr not in upload_file_crs]
            # Total count and processed count
            return len(upload_file_crs) + len(crs_not_uploadedfile), cr_count + len(crs_not_uploadedfile)
        except Exception as e:
            logger.error(f"Processed CR Count: {e}")
            raise DatabaseException(str(e))

    def query_paginated_cr_records(self, file_id, page, page_size, upload_files_crs) -> List[ChangeRequestSchema]:
        try:
            #TODO Add new logic of combining current CAB Crs and uploaded file
            cab_week_start_date = get_previous_wednesday(datetime.today())
            previous_cab_week_start_date = cab_week_start_date - timedelta(days=7)
            upload_file_query = self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.file_id==file_id, ChangeRequestSchema.group_approval != "Not Yet Requested")
            current_week_query = self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.updated_at>=cab_week_start_date,
                                                                    ChangeRequestSchema.deleted==False, not_(ChangeRequestSchema.cr_number.in_(upload_files_crs)), ChangeRequestSchema.group_approval != "Not Yet Requested")
            previous_week_query = self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.updated_at>=previous_cab_week_start_date, not_(ChangeRequestSchema.cr_number.in_(upload_files_crs)), ChangeRequestSchema.deleted==False,
                                                                           ChangeRequestSchema.updated_at<cab_week_start_date, or_(ChangeRequestSchema.action_taken==False, ChangeRequestSchema.group_approval != "Not Yet Requested", ChangeRequestSchema.included_in_report==False))
            previous_week_crs = previous_week_query.all()
            for cr in previous_week_crs:
                cr.updated_at = func.now()
            if previous_week_crs:
                self.db.commit()
            combined_query = upload_file_query.union(current_week_query).union(previous_week_query)
            offset = (page-1) * page_size
            paginated_crs = combined_query.order_by(ChangeRequestSchema.updated_at.asc()).offset(offset).limit(page_size).all()
            return paginated_crs
        except Exception as e:
            logger.error(f"{str(e)}")
            raise DatabaseException(str(e))
        
    def get_current_cab_cr_list(self, cr_category, cab_action):
        try:
            #return self.db.query(ChangeRequestSchema.cr_number).filter(ChangeRequestSchema.is_in_current_cab==True,
              #                                                  ChangeRequestSchema.is_active==True, ChangeRequestSchema.deleted==False, ChangeRequestSchema.cr_category==cr_category, ChangeRequestSchema.cab_action==cab_action).all()
            cab_week_start_date = get_previous_wednesday(datetime.today())
            return self.db.query(ChangeRequestSchema.cr_number, ChangeRequestSchema.description).filter(ChangeRequestSchema.updated_at>=cab_week_start_date,ChangeRequestSchema.action_taken==True,
                                                                   ChangeRequestSchema.deleted==False, ChangeRequestSchema.group_approval != "Not Yet Requested", ChangeRequestSchema.cr_category==cr_category, ChangeRequestSchema.cab_action==cab_action).all()
        except Exception as e:
            logger.error(f"{str(e)}")
            raise DatabaseException(str(e))
        
    def get_current_cab_crs_for_processed_counts(self, upload_files_crs: list):
        try:
            cab_week_start_date = get_previous_wednesday(datetime.today())
            previous_cab_week_start_date = cab_week_start_date - timedelta(days=7)
            current_week_query = self.db.query(ChangeRequestSchema.cr_number).filter(ChangeRequestSchema.updated_at>=cab_week_start_date,
                                                                        ChangeRequestSchema.deleted==False, not_(ChangeRequestSchema.cr_number.in_(upload_files_crs)), ChangeRequestSchema.group_approval != "Not Yet Requested")
            previous_week_query = self.db.query(ChangeRequestSchema.cr_number).filter(ChangeRequestSchema.updated_at>=previous_cab_week_start_date, ChangeRequestSchema.deleted==False, ChangeRequestSchema.updated_at<cab_week_start_date, not_(ChangeRequestSchema.cr_number.in_(upload_files_crs)),
                                                                                    or_(ChangeRequestSchema.action_taken==False, ChangeRequestSchema.group_approval != "Not Yet Requested", ChangeRequestSchema.included_in_report==False))
            combined_query = current_week_query.union(previous_week_query)
            current_cab_crs = combined_query.all()
            return current_cab_crs
        except Exception as e:
            logger.error(f"{str(e)}")
            raise DatabaseException(str(e))
    
    def query_current_cab_report(self, page: int=1, page_size: int=10, all_records: bool=False):
        try:
            #TODO: date checking should be standardized. compare with date with date and timestamp
            cab_week_start_date = get_previous_wednesday(datetime.today())
            cab_week_end_date  = get_future_tuesday(datetime.today())
            previous_cab_week_start_date = cab_week_start_date - timedelta(days=7)
            if all_records:
                current_week_query = self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.updated_at>=cab_week_start_date,ChangeRequestSchema.action_taken==True,
                                                                    ChangeRequestSchema.deleted==False, ChangeRequestSchema.group_approval != "Not Yet Requested")
            else:
                current_week_query = self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.updated_at>=cab_week_start_date,
                                                                    ChangeRequestSchema.deleted==False, ChangeRequestSchema.group_approval != "Not Yet Requested")
                previous_week_query = self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.updated_at>=previous_cab_week_start_date, ChangeRequestSchema.deleted==False, ChangeRequestSchema.updated_at<cab_week_start_date, or_(ChangeRequestSchema.action_taken==False, ChangeRequestSchema.group_approval != "Not Yet Requested", ChangeRequestSchema.included_in_report==False))
                previous_week_crs = previous_week_query.all()
                for cr in previous_week_crs:
                    cr.updated_at = func.now()
                if previous_week_crs:
                    self.db.commit()
            if all_records:
                combined_query = current_week_query
            else:
                combined_query = current_week_query.union(previous_week_query)
            total_records = combined_query.count()
            if all_records:
                cr_records = combined_query.all()
                for record in cr_records:
                    record.cab_week_start_date = cab_week_start_date
                    record.cab_week_end_date = cab_week_end_date
                    record.included_in_report = True
                self.db.commit()
                return cr_records, total_records
            else:
                offset = (page -1) * page_size
                paginated_crs = combined_query.order_by(ChangeRequestSchema.created_at.asc()).offset(offset).limit(page_size).all()
            return paginated_crs, total_records
        except Exception as e:
            logger.error(f"{str(e)}")
            raise DatabaseException(str(e))
    
    def query_future_cab_report(self, page:int=1, page_size: int=10, all_records: bool=False):
        try:
            if all_records:
                return self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.group_approval == "Not Yet Requested",
                                                                ChangeRequestSchema.deleted==False).all()
            offset = (page -1) * page_size 
            total_records = None
            if page == 1:
                total_records = self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.group_approval == "Not Yet Requested", 
                                                                        ChangeRequestSchema.deleted==False).count()
            cr_records = self.db.query(ChangeRequestSchema).filter(ChangeRequestSchema.group_approval == "Not Yet Requested",
                                                                ChangeRequestSchema.deleted==False).order_by(ChangeRequestSchema.created_at.asc()).offset(offset).limit(page_size).all()
            return cr_records, total_records
        except Exception as e:
            logger.error(f"{str(e)}")
            raise DatabaseException(str(e))
        
    def query_insert_filerecord(self, record_insert):
        try:
            uploaded_file_data = UploadedFileMetaDataSchema(**record_insert)
            self.db.add(uploaded_file_data)
            self.db.commit()
            logger.info(f"file_id {record_insert["file_id"]} added successfully")
        except IntegrityError as e:
            self.db.rollback()
            logger.error(f"file_id {record_insert["file_id"]} already exists")
            raise DatabaseException(str(e))
        except Exception as e:
            self.db.rollback()
            logger.error(f"Insert Uploaded file: {e}")
            raise DatabaseException(str(e))
    
    def query_search_filerecord(self, file_id):
        try:
            uploaded_file_record = self.db.query(UploadedFileMetaDataSchema).filter(UploadedFileMetaDataSchema.file_id == file_id).first()
            return uploaded_file_record
        except Exception as e:
            logger.error(f"Searching for File status: {e}")
            raise DatabaseException(str(e))

    # Listing all the files uploaded in the current CAB
    def query_list_current_cab_uploaded_files(self, page, size):
        try:
            cab_week_start_date = get_previous_wednesday(datetime.today())
            offset = (page -1) * size 
            total_records = None
            #if page == 1:
            total_records = self.db.query(UploadedFileMetaDataSchema).filter(UploadedFileMetaDataSchema.created_at >= cab_week_start_date).count()
            uploaded_file_records = self.db.query(UploadedFileMetaDataSchema).filter(UploadedFileMetaDataSchema.created_at >= cab_week_start_date).order_by(UploadedFileMetaDataSchema.created_at.asc()).offset(offset).limit(size).all()
            return uploaded_file_records, total_records
        except Exception as e:
            logger.error(f"List Uploaded File records: {e}")
            raise DatabaseException(str(e))
        
    def query_update_filerecord(self, file_id, record_update: dict):
        try:
            uploaded_file_record = self.query_search_filerecord(file_id)
            if uploaded_file_record:
                for key, value in record_update.items():
                    setattr(uploaded_file_record, key, value)
                self.db.commit()
                logger.info(f"Uploaded File {file_id} updated successfully")
            else:
                raise DatabaseException(f"File_ID: {file_id} does not exists in Database")
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating File records: {e}")
            raise DatabaseException(str(e))
    
    def query_search_cab_mom_report(self, generated_at):
        try:
            prev_cab_report = self.db.query(PreviousCABSchema).filter(PreviousCABSchema.cab_week_start_date <= generated_at, PreviousCABSchema.cab_week_end_date >= generated_at).order_by(PreviousCABSchema.generated_at.asc()).first()
            return prev_cab_report
        except Exception as e:
            logger.error(f"Search CAB/MoM report: {e}")
            raise DatabaseException(str(e))
        
    def query_insert_cab_mom_report(self, record_insert):
        try:
            cab_data_schema = PreviousCABSchema(**record_insert)
            self.db.add(cab_data_schema)
            self.db.commit()
            return StatusCodes.DB_OPS_SUCCESS
        except Exception as e:
            self.db.rollback()
            logger.error(f"Insert CAB/MoM report: {e}")
            raise DatabaseException(str(e))

    def query_update_cab_mom_report(self, record_update: dict):
        try:
            current_date = datetime.now()
            searched_record = self.query_search_cab_mom_report(current_date.date())
            if not searched_record:
                cab_week_start_date = get_previous_wednesday(datetime.today())
                cab_week_end_date = get_future_tuesday(datetime.today())
                record_update["cab_week_start_date"] = cab_week_start_date
                record_update["cab_week_end_date"] = cab_week_end_date
                update_status = self.query_insert_cab_mom_report(record_update)
            else:
                for key, value in record_update.items():
                    setattr(searched_record, key, value)
                setattr(searched_record, "updated_at", func.now())
                update_status = StatusCodes.DB_OPS_SUCCESS
            self.db.commit()
            return update_status, current_date
        except Exception as e:
            self.db.rollback()
            logger.error(f"Update CAB/MoM report: {e}")
            raise DatabaseException(str(e))
    
    def query_previous_reports_based_date(self, page:int, page_size: int, start_date, end_date):
        try:
            offset = (page -1) * page_size 
            total_records = None
            
            if page == 1:
                total_records = self.db.query(PreviousCABSchema).filter(PreviousCABSchema.cab_week_start_date>=start_date, 
                                                                        PreviousCABSchema.cab_week_end_date<=end_date).count()
            pcab_records = self.db.query(PreviousCABSchema).filter(PreviousCABSchema.cab_week_start_date>=start_date, 
                                                                        PreviousCABSchema.cab_week_end_date<=end_date).order_by(PreviousCABSchema.generated_at.asc()).offset(offset).limit(page_size).all()
            return pcab_records, total_records
        except Exception as e:
            logger.error(f"{str(e)}")
            raise DatabaseException(str(e))

    #TODO May not get CR based on this need to change this
    def query_previous_report_based_cr(self, cr_number):
        try:
            #cr_updateddate = self.db.query(ChangeRequestSchema.updated_at).filter(ChangeRequestSchema.cr_number==cr_number).scalar()
            cr_cab_startdate, cr_cab_enddate = self.db.query(ChangeRequestSchema.cab_week_start_date, ChangeRequestSchema.cab_week_end_date).filter(ChangeRequestSchema.cr_number==cr_number).first()
            if cr_cab_startdate is None:
                raise NotFoundException(f"CR {cr_number} CAB Report not found")
            else:
                #TODO: If CR uploaded but no action taken this may cause issue
                pcab_records = self.db.query(PreviousCABSchema).filter(PreviousCABSchema.cab_week_start_date == cr_cab_startdate,PreviousCABSchema.cab_week_end_date==cr_cab_enddate).first()                                                                                            
                if not pcab_records:
                    raise NotFoundException(f"Previous CAB report not found based on CR CAB date")
                return pcab_records
        except Exception as e:
            logger.error(f"{str(e)}")
            raise DatabaseException(str(e))
        
    def query_insert_meeting_attendees(self, attendee_record):
        try:
            meeting_attendee_data = MeetingAttendeesDataSchema(**attendee_record.dict())
            self.db.add(meeting_attendee_data)
            self.db.commit()
            return StatusCodes.DB_OPS_SUCCESS
        except Exception as e:
            self.db.rollback()
            logger.error(f"Insert change request: {e}")
            raise DatabaseException(str(e))
    
    def query_search_attendee_details(self, attendee_name, attendee_dept, cab_meeting):
        try:
            attendee_data = self.db.query(MeetingAttendeesDataSchema).filter(MeetingAttendeesDataSchema.attendee_name == attendee_name, 
                                                                                    MeetingAttendeesDataSchema.attendee_department == attendee_dept, MeetingAttendeesDataSchema.cab_meeting==cab_meeting).first()
            return attendee_data
        except Exception as e:
            logger.error(f"Searching Attendees details: {e}")
            raise DatabaseException(str(e))
    
    def query_get_all_attendees(self, cab_meeting):
        try:
            attendee_data = self.db.query(MeetingAttendeesDataSchema.attendee_name, MeetingAttendeesDataSchema.attendee_department).filter(MeetingAttendeesDataSchema.cab_meeting == cab_meeting).all()
            return attendee_data
        except Exception as e:
            logger.error(f"Get all Attendees: {str(e)}")
            raise DatabaseException(str(e))

    #Used internally for removing CR
    def query_delete_cr_from_table(self, cr_number):
        cr_data = self.query_search_record(cr_number)
        if cr_data:
            self.db.delete(cr_data)
            self.db.commit()
            logger.info(f"CR {cr_number} removed successfully")
        else:
             logger.warning(f"CR Number {cr_number} not exists in DB")

    def query_delete_test(self):
        #stmt = delete(ChangeRequestSchema).where(ChangeRequestSchema.cr_category.not_in(["Application", "Infrastructure"]))
        stmt = delete(ChangeRequestSchema).where(ChangeRequestSchema.group_approval.not_in(["No", "Yes"]))

        self.db.execute(stmt)
        self.db.commit()
    
    def get_records_not_deleted(self):
        #records_count = self.db.query(func.count()).filter(ChangeRequestSchema).scalar()
        records_count = self.db.query(func.count(ChangeRequestSchema.cr_number)).scalar()
        return records_count

    def query_delete_meeting_attendees(self, attendee_details):
        try:
            attendee_data = self.query_search_attendee_details(attendee_details.attendee_name, attendee_details.attendee_department, attendee_details.cab_meeting)
            if attendee_data:
                self.db.delete(attendee_data)
                self.db.commit()
                return StatusCodes.DB_OPS_SUCCESS, f"Meeting attendee {attendee_details.attendee_name} removed successfully"
            else:
                return StatusCodes.DB_OPS_FAILED, f"Meeting attendee {attendee_details.attendee_name} not Found"
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error Deleting change request: {e}")
            raise DatabaseException(str(e))
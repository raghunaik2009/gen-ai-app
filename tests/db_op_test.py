from app.services.database_service import DatabaseService
from datetime import datetime, timedelta
import json

def main():
    db_manager = DatabaseService()
    cr_schema_data ={
            "file_id": "8749-3723-8239329",
            "cr_number":"CHG0413439",
            "start_date":datetime(2025,2,20,18,0,0).date(),
            "end_date":datetime(2025,2,20,18,0,0).date(),
            "classification": "Minor (3)",
            "change_owner": "Alessandro Michelutti",
            "cab_category": "Local",
            "assignment_group": "A.TEC.IT.CPI.MYCARE.HD3",
            "description": "Rilascio DevOps BFF MyCare per recepire le modifiche introdotte in specifici servizi host su mainframe",
            "probability_of_error": "Bassissima probabilità di impatto sui servizi",
            "application_impact_eval": "La create sarà effettuata senza cambio di programmi. Se anche non dovesse essere effettuata non ci saranno problemi",
            "change_mandatory_eval": "in caso di fail la funzionalità continuerà a non essere dispoibile",
            "testing_strategy": '''1. Has this been tested in non-production environment before deployment in production? yes
                                 2. Was the test successful? yes
                                 3. If non prod testing is not applicable for this activity then advise of similar changes that have been successfully implemented in the past?
                                 4. Any other pre checks if being performed before implementation? 
                                 5. Was a change raised to test on another environment, if so what is change number? no''',
            "risk_of_implementation": '''- the probability of negative impact to services are low
                                        - analyzes and activities already performed on non-production environments''',
            "risk_of_not_implementation": "FASTData - aggiunta indici su MongoDB",
            "possible_rollback": "rollback by remove indexs",
            "affected_oes": "Allianz Technology OE",
            "cr_category": "Application",
            "proposed_cr_category": "Application",
            "other_info": "La modifica non comporta particolari impatti; il batch in caso di problemi viene disattivato"
    }
    #prev_date = datetime.now() -timedelta(days=2)
    #print(prev_date)
    #db_manager.query_insert_record(cr_schema_data)
    #print("Inserted Successfully")
    #db_manager.query_delete_test()
    print("no of records: ",db_manager.get_records_not_deleted())
    #db_manager.query_delete_cr_from_table("CHG0412888")
    #cr = db_manager.query_search_record("CHG0412888")
    #print("CR Data1: ",cr.updated_at)
    #print("CR Data1: ",cr.cr_category, cr.proposed_cr_category)
    #status, msg = db_manager.query_update_record("CHG0408719", {"updated_at": prev_date})
    #status, msg = db_manager.query_update_record("CHG0412096", {"cab_action": "Approved"})
    #print("status ",status, "msg ",msg)
    #cr = db_manager.query_search_record("CHG0412096")
    #print("CR Data1: ",cr.updated_at)
    #print("CR Data1: ",cr.action_taken)
    #print("cr edited fileds ",cr.edited_fields)
    #print("cr edited fileds ",cr.probability_of_error)
    #status, msg = db_manager.query_delete_record("CHG0413437", "removed from SNOW")
    #print("status ",status, "msg ",msg)
    #counts = db_manager.query_cr_processed_counts("8749-3723-8239329")
    #print("counts ",counts)
    #records = db_manager.query_paginated_cr_records("8749-3723-8239329",2)
    #for rec in records:
        #print("CR Number",rec.cr_number)
    #crs = db_manager.get_current_cab_cr_list("Application", "Approved")
    #records, total = db_manager.query_current_cab_report(1, 10)
    #for record in records:
        #print("records: ", record.cr_number, record.deleted)
    #print(crs)
    #cr_lists = json.dumps(["CHG0413437", "CHG0413436"])
    #db_manager.query_insert_filerecord(record_insert={"file_id":"8749-3723-8239329", "file_name": "text_query.xlsx", "cr_count":2, "cr_lists":cr_lists})
    #rec = db_manager.query_search_filerecord("8749-3723-8239329")
    #print("rec: ",rec.file_id, rec.file_name)
    #status, updated_time = db_manager.query_update_cab_mom_report({"cab_report":"https://www.cab.report.com"})
    #print("status",status, "updated_time ",updated_time)
    #report = db_manager.query_search_cab_mom_report(datetime.now())
    #print("report ",report.cab_meeting_minute, report.cab_report, report.cab_week_end_date, report.generated_at)
    #start_date = datetime.strptime("2025-02-18","%Y-%m-%d").date()
    #end_date = datetime.strptime("2025-02-25","%Y-%m-%d").date()
    #print("start_date ",start_date)
    #records, total = db_manager.query_previous_reports_based_date(1, 10, start_date, end_date)
    #print("total ",total, "records ",records)
    #precords = db_manager.query_previous_report_based_cr("CHG0413439")
    #print("precords ",precords)
    #res = db_manager.query_insert_meeting_attendees({"attendee_name":"Raghu Naik", "attendee_department":"AZT", "cab_meeting":"Application"})
    #print("res ",res)
    #result = db_manager.query_search_attendee_details("Raghu Naik", "AZT", "Application")
    #print(result.attendee_name)
    #result = db_manager.query_get_all_attendees("Application")
    #print(result)
    #res = db_manager.query_delete_meeting_attendees("Raghu Naik", "AZT", "Application")
    #print("res ",res)
if __name__=="__main__":
    main()
